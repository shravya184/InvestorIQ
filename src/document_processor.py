"""Chunking, metadata preservation, and prompt-injection sanitization."""
from __future__ import annotations

import re
from typing import Any

from access_control import sanitize_document_text
from document_loader import DocumentRecord, ExtractedBlock


def _split_text_with_overlap(text: str, max_chars: int = 750, overlap_chars: int = 150) -> list[str]:
    """Split text cleanly along line boundaries with overlap."""
    cleaned = (text or "").strip()
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    lines = [line.strip() for line in cleaned.splitlines() if line.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0

    for line in lines:
        # Handle single unusually long lines by character slicing
        if len(line) > max_chars:
            if current:
                chunks.append("\n".join(current))
                current = []
                current_len = 0
            step = max(1, max_chars - overlap_chars)
            for start in range(0, len(line), step):
                part = line[start : start + max_chars].strip()
                if part:
                    chunks.append(part)
            continue

        added_len = len(line) + (1 if current else 0)
        if current and current_len + added_len > max_chars:
            chunks.append("\n".join(current))
            # Keep trailing lines that fit within overlap_chars
            overlap_buf: list[str] = []
            overlap_len = 0
            for prev_line in reversed(current):
                if overlap_len + len(prev_line) + 1 <= overlap_chars:
                    overlap_buf.insert(0, prev_line)
                    overlap_len += len(prev_line) + 1
                else:
                    break
            current = overlap_buf
            current_len = sum(len(x) for x in current) + max(0, len(current) - 1)

        current.append(line)
        current_len += len(line) + (1 if len(current) > 1 else 0)

    if current:
        chunks.append("\n".join(current))
    return chunks


def _chunk_paragraphs(block: ExtractedBlock, piece: str) -> list[dict[str, Any]]:
    """Filter block paragraph metadata to paragraphs present in this chunk piece."""
    if not block.paragraphs:
        return []
    matched: list[dict[str, Any]] = []
    for p in block.paragraphs:
        ptxt = p.get("text", "")
        if not ptxt:
            continue
        first_line = ptxt.splitlines()[0].strip()
        if first_line and first_line in piece:
            matched.append(p)
    return matched


def _refine_chunk_locator(block: ExtractedBlock, piece: str, chunk_paras: list[dict[str, Any]]) -> str:
    """Refine locator to exact Row or paragraph range when a block is split into chunks."""
    if block.file_type in {"xlsx", "csv"}:
        row_nums = [int(m) for m in re.findall(r"^Row\s+(\d+)\s*:", piece, re.M | re.I)]
        if row_nums:
            row_span = (
                f"Row {row_nums[0]}"
                if row_nums[0] == row_nums[-1]
                else f"Rows {row_nums[0]}–{row_nums[-1]}"
            )
            base = f"{block.sheet_name} sheet" if block.file_type == "xlsx" else "CSV table"
            return f"{base} ({row_span})"
    if block.file_type == "docx" and chunk_paras:
        p_nums = [int(p["para"]) for p in chunk_paras]
        para_span = f"para {p_nums[0]}" if p_nums[0] == p_nums[-1] else f"para {p_nums[0]}–{p_nums[-1]}"
        clean_sec = re.sub(r"\s*\(para\s+[\d–]+\)$", "", block.section).strip()
        return f"section: {clean_sec}, {para_span}"
    return block.locator


def _build_chunk_dict(
    chunk_idx: int,
    record: DocumentRecord,
    block: ExtractedBlock,
    text: str,
    injection_flagged: bool,
) -> dict[str, Any]:
    chunk_paras = _chunk_paragraphs(block, text)
    return {
        "chunk_id": f"c{chunk_idx:04d}",
        "filename": record.filename,
        "file_type": record.file_type,
        "page_number": block.page_number,
        "sheet_name": block.sheet_name,
        "section": block.section,
        "locator": _refine_chunk_locator(block, text, chunk_paras),
        "paragraphs": chunk_paras,
        "document_date": record.document_date,
        "version_number": record.version_number,
        "is_superseded": record.is_superseded,
        "access_level": record.access_level,
        "injection_flagged": injection_flagged,
        "text": text,
    }


def process_documents(
    records: list[DocumentRecord],
    max_chars: int = 750,
    overlap_chars: int = 150,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Convert loaded DocumentRecords into sanitized investor-accessible chunks and inventory."""
    chunks: list[dict[str, Any]] = []
    inventory: list[dict[str, Any]] = []

    for record in records:
        inventory.append(
            {
                "filename": record.filename,
                "file_type": record.file_type,
                "access_level": record.access_level,
                "document_date": record.document_date,
                "version_number": record.version_number,
                "is_superseded": record.is_superseded,
                "ocr_used": record.ocr_used,
                "block_count": len(record.blocks) if record.access_level == "investor_accessible" else 0,
                "error": record.error,
            }
        )

        # Never chunk or index restricted or failed documents.
        if record.access_level != "investor_accessible" or record.error:
            continue

        for block in record.blocks:
            sanitized_text, flagged = sanitize_document_text(block.text)
            for piece in _split_text_with_overlap(
                sanitized_text, max_chars=max_chars, overlap_chars=overlap_chars
            ):
                chunks.append(_build_chunk_dict(len(chunks), record, block, piece, flagged))

    return chunks, inventory
