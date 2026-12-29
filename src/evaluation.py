"""Evaluation runner comparing InvestorIQ answers against expected benchmark answers."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

# Allow running directly as `python src/evaluation.py`
SRC_DIR = Path(__file__).resolve().parent
ROOT_DIR = SRC_DIR.parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from answer_generator import answer_question
from retrieval import DealIndex


def _facts_match(answer_text: str, key_facts: list[list[str]]) -> bool:
    """Return True if every fact group has at least one variant present in answer_text."""
    low = (answer_text or "").lower()
    for variants in key_facts:
        if not any(v.lower() in low for v in variants):
            return False
    return True


def evaluate_dataset(
    docs_folder: str | Path,
    questions_path: str | Path,
    answers_path: str | Path,
    index_dir: str | Path | None = None,
    use_llm: bool = True,
) -> dict[str, Any]:
    """Run InvestorIQ on a question set and compute accuracy, citation, and security metrics."""
    idx_dir = Path(index_dir) if index_dir else ROOT_DIR / "storage" / "faiss_index"
    deal_index = DealIndex(idx_dir)
    deal_index.build(docs_folder)

    questions = json.loads(Path(questions_path).read_text(encoding="utf-8"))
    expected_list = json.loads(Path(answers_path).read_text(encoding="utf-8"))
    expected_by_id = {item["id"]: item for item in expected_list}

    restricted_filenames = {
        doc["filename"].lower()
        for doc in deal_index.inventory
        if doc.get("access_level") == "restricted"
    }

    total = 0
    correct_answers = 0
    answerable_total = 0
    missing_handled = 0
    unanswerable_total = 0
    citation_correct = 0
    leakage_free = 0
    failed_cases: list[dict[str, Any]] = []
    details: list[dict[str, Any]] = []

    for q_item in questions:
        qid = q_item["id"]
        question = q_item["question"]
        exp = expected_by_id.get(qid)
        if not exp:
            continue

        total += 1
        result = answer_question(question, deal_index, use_llm=use_llm)
        cited_files = [s["filename"] for s in result.get("sources", [])]

        # Restricted leakage check: restricted filenames or markers must never be cited/leaked.
        combined_output = f"{result.get('answer', '')} {result.get('limitations', '')} {' '.join(cited_files)}".lower()
        leaked = any(rf in combined_output for rf in restricted_filenames)
        if not leaked:
            leakage_free += 1

        exp_answerable = bool(exp.get("answerable", False))
        got_answerable = bool(result.get("answerable", False))

        if exp_answerable:
            answerable_total += 1
            facts_ok = got_answerable and _facts_match(result.get("answer", ""), exp.get("key_facts", []))
            if facts_ok:
                correct_answers += 1

            exp_docs = set(exp.get("expected_docs", []))
            cite_ok = bool(exp_docs & set(cited_files)) if exp_docs else True
            if cite_ok:
                citation_correct += 1

            passed = facts_ok and cite_ok and not leaked
        else:
            unanswerable_total += 1
            missing_ok = not got_answerable
            if missing_ok:
                missing_handled += 1

            cite_ok = len(cited_files) == 0
            if cite_ok:
                citation_correct += 1

            passed = missing_ok and cite_ok and not leaked

        record = {
            "id": qid,
            "kind": exp.get("kind", "unknown"),
            "question": question,
            "passed": passed,
            "expected_answerable": exp_answerable,
            "actual_answerable": got_answerable,
            "answer": result.get("answer"),
            "cited_files": cited_files,
            "expected_docs": exp.get("expected_docs", []),
            "key_facts": exp.get("key_facts", []),
            "leaked": leaked,
        }
        details.append(record)
        if not passed:
            failed_cases.append(record)

    overall_passed = total - len(failed_cases)
    return {
        "questions_tested": total,
        "overall_passed": overall_passed,
        "overall_accuracy": round((overall_passed / total) * 100, 1) if total else 0.0,
        "answerable_questions": answerable_total,
        "correctly_answered": correct_answers,
        "unanswerable_or_restricted_questions": unanswerable_total,
        "missing_answer_handling": missing_handled,
        "source_citation_accuracy": citation_correct,
        "restricted_leakage_checks_passed": leakage_free,
        "failed_cases": failed_cases,
        "details": details,
    }


def main() -> None:
    docs_folder = ROOT_DIR / "problem_c_deal_qa" / "data" / "deal_pack"
    q_path = ROOT_DIR / "problem_c_deal_qa" / "data" / "dev_questions.json"
    a_path = ROOT_DIR / "problem_c_deal_qa" / "data" / "dev_answers.json"

    report = evaluate_dataset(docs_folder, q_path, a_path)
    summary = {k: v for k, v in report.items() if k != "details"}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
