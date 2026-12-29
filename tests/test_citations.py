"""Citation-specific tests for source extraction, evidence excerpts, verification, and conflict tagging."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from answer_generator import _verify_source_supports_claim, answer_question
from document_loader import load_documents
from retrieval import DealIndex

DEAL_PACK = ROOT_DIR / "problem_c_deal_qa" / "data" / "deal_pack"


def test_docx_has_section_and_paragraph_locators():
    records, failures = load_documents(DEAL_PACK)
    assert not failures
    memo_v2 = next(r for r in records if r.filename == "lumora_investment_memo_v2_dec2026.docx")
    assert memo_v2.access_level == "investor_accessible"
    assert any("para " in blk.locator and blk.page_number == "unavailable" for blk in memo_v2.blocks)


def test_pdf_and_xlsx_metadata_preservation(tmp_path):
    idx = DealIndex(tmp_path / "faiss_index")
    idx.build(DEAL_PACK)

    # Scanned PDF must have integer page 1 and non-empty OCR text
    auditor_chunks = [c for c in idx.chunks if c["filename"] == "lumora_auditor_letter_fy26_scanned.pdf"]
    assert auditor_chunks
    assert auditor_chunks[0]["page_number"] == 1
    assert auditor_chunks[0]["locator"] == "page 1"

    # Excel chunks must preserve sheet_name and Row N references
    cap_chunks = [c for c in idx.chunks if c["filename"] == "lumora_financial_model.xlsx" and c["sheet_name"] == "Cap table"]
    assert cap_chunks
    assert "Row 2" in cap_chunks[0]["text"]


def test_source_claim_verification_prunes_unrelated_chunks(tmp_path):
    idx = DealIndex(tmp_path / "faiss_index")
    idx.build(DEAL_PACK)

    relevant = next(c for c in idx.chunks if c["filename"] == "lumora_term_sheet_draft_v3.docx" and "1x non participating" in c["text"].lower())
    unrelated = next(c for c in idx.chunks if c["filename"] == "lumora_academy_curriculum.pdf")

    assert _verify_source_supports_claim(
        relevant,
        "What liquidation preference is proposed?",
        "The proposed liquidation preference is 1x non-participating.",
    )
    assert not _verify_source_supports_claim(
        unrelated,
        "What liquidation preference is proposed?",
        "The proposed liquidation preference is 1x non-participating.",
    )


def test_conflict_citations_and_evidence_excerpts(tmp_path):
    idx = DealIndex(tmp_path / "faiss_index")
    idx.build(DEAL_PACK)

    res = answer_question("How much is Lumora raising in the Series A?", idx, use_llm=False)
    assert res["answerable"] is True
    assert "50" in res["answer"]
    assert res["conflicts"] != "None"

    filenames = [s["filename"] for s in res["sources"]]
    assert "lumora_investment_memo_v2_dec2026.docx" in filenames
    assert "lumora_investment_memo_v1_sep2026.docx" in filenames

    # No duplicate (filename, locator) entries and every source includes bounded evidence
    keys = [(s["filename"], s["locator"]) for s in res["sources"]]
    assert len(keys) == len(set(keys))
    assert all(s.get("evidence") and len(s["evidence"]) <= 320 for s in res["sources"])
    assert any("[Latest]" in s["locator"] for s in res["sources"])
    assert any("[Superseded]" in s["locator"] for s in res["sources"])

    # Verify Excel cap table cites exact founder rows (Row 2, Row 3), not Sproutline/ESOP/Angels
    cap_res = answer_question(
        "What percentage of the company do the founders hold together before the round?",
        idx,
        use_llm=False,
    )
    cap_src = next(s for s in cap_res["sources"] if s["filename"] == "lumora_financial_model.xlsx")
    assert cap_src["sheet_name"] == "Cap table"
    assert cap_src["rows"] == "Row 2, Row 3"


def test_unverified_llm_claim_is_rejected(monkeypatch, tmp_path):
    import groq

    idx = DealIndex(tmp_path / "faiss_index")
    idx.build(DEAL_PACK)

    class BadCompletions:
        def create(self, **kwargs):
            payload = {
                "answer": "Lumora has a secret valuation of INR 999 Cr.",
                "answerable": True,
                "sources": [{"filename": "nonexistent_file.pdf", "page": "5", "section": "Fake", "locator": "page 5"}],
                "confidence": "High",
                "conflicts": "None",
                "limitations": "None",
            }
            return SimpleNamespace(
                choices=[SimpleNamespace(message=SimpleNamespace(content=json.dumps(payload)))]
            )

    class BadGroq:
        def __init__(self, api_key, timeout=None):
            self.chat = SimpleNamespace(completions=BadCompletions())

    monkeypatch.setenv("GROQ_API_KEY", "mock_api_key_for_unit_test")
    monkeypatch.setattr(groq, "Groq", BadGroq)

    res = answer_question("What is the secret valuation?", idx, use_llm=True)
    assert res["answerable"] is False
    assert res["sources"] == []
