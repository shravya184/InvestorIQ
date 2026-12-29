"""FAISS vector store, persistence, and access-controlled hybrid retrieval."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any

import faiss
import numpy as np

from access_control import filter_permitted_chunks
from document_loader import load_documents
from document_processor import process_documents
from embeddings import DEFAULT_MODEL_NAME, embed_query, embed_texts

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "did", "do", "does", "for",
    "from", "had", "has", "have", "how", "in", "is", "it", "its", "many", "much",
    "of", "on", "or", "the", "this", "that", "to", "was", "were", "what", "when",
    "where", "which", "who", "will", "with", "lumora", "company",
}

SYNONYMS = {
    "cac": ["customer", "acquisition", "cost"],
    "csat": ["customer", "satisfaction", "score"],
    "founders": ["founder", "ananya", "rohit", "cap", "table", "holding"],
    "audit": ["audits", "auditor", "audited"],
    "audits": ["audit", "auditor", "audited"],
    "auditor": ["audit", "audits", "audited"],
    "insurers": ["insurer", "insurance", "cashless"],
    "valuation": ["pre", "money", "valuation"],
    "ticket": ["minimum", "ticket", "size"],
    "liquidation": ["liquidation", "preference", "participating"],
    "pass": ["pass", "through"],
    "dilution": ["anti", "dilution", "weighted", "average"],
    "raise": ["raise", "raising"],
    "raising": ["raise", "raising"],
    "directors": ["director", "directors"],
    "director": ["director", "directors"],
}


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", (text or "").lower())
    return [t for t in tokens if t not in STOPWORDS and len(t) > 1]


def _expand_query_tokens(tokens: list[str]) -> set[str]:
    expanded = set(tokens)
    for tok in tokens:
        if tok in SYNONYMS:
            expanded.update(SYNONYMS[tok])
    return expanded


def _folder_signature(docs_folder: Path) -> str:
    entries = []
    for path in sorted(docs_folder.rglob("*")):
        if path.is_file():
            stat = path.stat()
            entries.append(f"{path.relative_to(docs_folder)}:{stat.st_size}:{int(stat.st_mtime)}")
    payload = f"{docs_folder.resolve()}|" + "|".join(entries)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


class DealIndex:
    """Manages persistent FAISS index and hybrid retrieval over investor-accessible chunks."""

    def __init__(self, index_dir: str | Path, model_name: str = DEFAULT_MODEL_NAME) -> None:
        self.index_dir = Path(index_dir)
        self.model_name = model_name
        self.index: faiss.IndexFlatIP | None = None
        self.chunks: list[dict[str, Any]] = []
        self.inventory: list[dict[str, Any]] = []
        self.failures: list[dict[str, str]] = []
        self.manifest: dict[str, Any] = {}

    @property
    def is_ready(self) -> bool:
        return self.index is not None and len(self.chunks) > 0

    def _paths(self) -> dict[str, Path]:
        return {
            "faiss": self.index_dir / "index.faiss",
            "chunks": self.index_dir / "chunks.json",
            "inventory": self.index_dir / "inventory.json",
            "failures": self.index_dir / "failures.json",
            "manifest": self.index_dir / "manifest.json",
        }

    def can_reuse(self, docs_folder: str | Path) -> bool:
        paths = self._paths()
        if not all(p.exists() for p in paths.values()):
            return False
        try:
            manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
            sig = _folder_signature(Path(docs_folder))
            return (
                manifest.get("signature") == sig
                and manifest.get("model_name") == self.model_name
            )
        except Exception:
            return False

    def load(self) -> bool:
        paths = self._paths()
        if not all(p.exists() for p in paths.values()):
            return False
        self.index = faiss.read_index(str(paths["faiss"]))
        raw_chunks = json.loads(paths["chunks"].read_text(encoding="utf-8"))
        # Defense in depth: ensure no restricted chunk ever loads.
        self.chunks = filter_permitted_chunks(raw_chunks)
        self.inventory = json.loads(paths["inventory"].read_text(encoding="utf-8"))
        self.failures = json.loads(paths["failures"].read_text(encoding="utf-8"))
        self.manifest = json.loads(paths["manifest"].read_text(encoding="utf-8"))
        return True

    def build(self, docs_folder: str | Path, force: bool = False) -> None:
        folder = Path(docs_folder)
        if not force and self.can_reuse(folder) and self.load():
            return

        records, failures = load_documents(folder)
        chunks, inventory = process_documents(records)
        permitted_chunks = filter_permitted_chunks(chunks)

        texts = [
            f"{c['filename']} | {c['locator']} | {c['text']}"
            for c in permitted_chunks
        ]
        vectors = embed_texts(texts, model_name=self.model_name)
        dim = vectors.shape[1] if len(vectors) else 384
        index = faiss.IndexFlatIP(dim)
        if len(vectors):
            index.add(vectors)

        self.index = index
        self.chunks = permitted_chunks
        self.inventory = inventory
        self.failures = failures
        self.manifest = {
            "docs_folder": str(folder.resolve()),
            "signature": _folder_signature(folder),
            "model_name": self.model_name,
            "total_documents": len(inventory),
            "accessible_documents": sum(
                1 for d in inventory if d.get("access_level") == "investor_accessible"
            ),
            "restricted_documents": sum(
                1 for d in inventory if d.get("access_level") == "restricted"
            ),
            "total_chunks": len(permitted_chunks),
        }
        self._save()

    def _save(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        paths = self._paths()
        if self.index is not None:
            faiss.write_index(self.index, str(paths["faiss"]))
        paths["chunks"].write_text(json.dumps(self.chunks, indent=2), encoding="utf-8")
        paths["inventory"].write_text(json.dumps(self.inventory, indent=2), encoding="utf-8")
        paths["failures"].write_text(json.dumps(self.failures, indent=2), encoding="utf-8")
        paths["manifest"].write_text(json.dumps(self.manifest, indent=2), encoding="utf-8")

    def retrieve(self, query: str, top_k: int = 8) -> list[dict[str, Any]]:
        """Retrieve top_k permitted chunks using dense FAISS similarity + lexical boost."""
        if not self.is_ready or self.index is None:
            return []

        q_vec = embed_query(query, model_name=self.model_name)
        candidate_k = min(len(self.chunks), max(top_k * 10, 100))
        scores, indices = self.index.search(q_vec, candidate_k)

        dense_map: dict[int, float] = {}
        for idx, score in zip(indices[0], scores[0]):
            if idx >= 0:
                dense_map[int(idx)] = float(score)

        raw_q_tokens = _tokenize(query)
        q_tokens = _expand_query_tokens(raw_q_tokens)

        scored: list[tuple[float, int, dict[str, Any]]] = []
        for idx, chunk in enumerate(self.chunks):
            if chunk.get("access_level") != "investor_accessible":
                continue

            dense_score = dense_map.get(idx, 0.0)
            chunk_text_low = f"{chunk['filename']} {chunk['section']} {chunk['text']}".lower()
            chunk_tokens = set(_tokenize(chunk_text_low))

            raw_set = set(raw_q_tokens)
            exact_overlap = sum(1 for t in raw_set if t in chunk_tokens)
            syn_overlap = sum(1 for t in (q_tokens - raw_set) if t in chunk_tokens)
            overlap_count = exact_overlap + (0.6 * syn_overlap)
            lexical_score = overlap_count / max(1, len(raw_q_tokens)) if raw_q_tokens else 0.0

            # Bigram / phrase boost for multi-word financial terms
            phrase_boost = 0.0
            q_low = query.lower()
            for phrase in (
                "net revenue", "gross billings", "pre money", "pre-money",
                "minimum ticket", "liquidation preference", "chief medical officer",
                "customer acquisition cost", "hospital partners", "customer satisfaction",
                "pass through", "anti dilution", "board minutes", "term sheet",
                "company secretary", "esop pool", "mumbai launch", "clinical protocol",
            ):
                if phrase in q_low and phrase.replace("-", " ") in chunk_text_low.replace("-", " "):
                    phrase_boost += 0.30

            # Boost when query names a document/version hint matching the filename
            doc_hint_boost = 0.0
            fname_low = chunk["filename"].lower()
            for hint in ("board minutes", "term sheet", "financial model", "memo", "faq", "mis", "v1", "v2", "v3", "superseded"):
                if hint in q_low and hint.replace(" ", "_") in fname_low:
                    doc_hint_boost += 0.25

            # Slight preference for non-superseded docs unless query specifically asks about v1/superseded
            asks_superseded = any(w in q_low for w in ("superseded", "v1", "earlier draft"))
            recency_boost = 0.0 if asks_superseded else (-0.05 if chunk.get("is_superseded") else 0.03)

            combined = (0.60 * dense_score) + (0.40 * min(1.5, lexical_score)) + phrase_boost + doc_hint_boost + recency_boost

            # Keep dense semantic candidates or multi-token exact lexical matches;
            # skip incidental single-keyword hits that have zero dense similarity.
            if idx in dense_map or exact_overlap >= 2:
                enriched = dict(chunk)
                enriched["dense_score"] = round(dense_score, 4)
                enriched["lexical_score"] = round(lexical_score, 4)
                enriched["score"] = round(combined, 4)
                scored.append((combined, idx, enriched))

        scored.sort(key=lambda item: item[0], reverse=True)

        # Diversify across documents (max 2 chunks per filename) so multi-section docs
        # don't crowd out other sources or earlier versions needed for conflict checks.
        selected: list[dict[str, Any]] = []
        per_doc_counts: dict[str, int] = {}
        overflow: list[dict[str, Any]] = []

        for _, _, chunk in scored:
            fname = chunk["filename"]
            count = per_doc_counts.get(fname, 0)
            if count < 2:
                selected.append(chunk)
                per_doc_counts[fname] = count + 1
            else:
                overflow.append(chunk)
            if len(selected) >= top_k:
                break

        if len(selected) < top_k:
            for chunk in overflow:
                selected.append(chunk)
                if len(selected) >= top_k:
                    break

        # Ensure high-scoring superseded/earlier versions are represented for conflict detection.
        if not any(c.get("is_superseded") for c in selected):
            for _, _, chunk in scored[:25]:
                if chunk.get("is_superseded"):
                    if len(selected) >= top_k:
                        selected[-1] = chunk
                    else:
                        selected.append(chunk)
                    break

        return selected
