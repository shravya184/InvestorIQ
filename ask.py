"""CLI entrypoint matching the assignment spec:
python ask.py <docs_folder> <questions_json> <output_json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

load_dotenv(ROOT_DIR / ".env")

from answer_generator import answer_question
from retrieval import DealIndex


def run_batch(docs_folder: str | Path, questions_json: str | Path, output_json: str | Path) -> list[dict]:
    """Index docs_folder (reusing cache if unchanged) and answer all questions in questions_json."""
    index_dir = ROOT_DIR / "storage" / "faiss_index"
    deal_index = DealIndex(index_dir)
    deal_index.build(docs_folder)

    questions = json.loads(Path(questions_json).read_text(encoding="utf-8"))
    outputs: list[dict] = []

    for item in questions:
        qid = item["id"]
        question = item["question"]
        result = answer_question(question, deal_index)
        citations = [
            {
                "doc": src["filename"],
                "locator": src.get("locator") or (
                    f"page {src['page']}" if src.get("page") and src["page"] != "unavailable" else src.get("section", "unavailable")
                ),
            }
            for src in result.get("sources", [])
        ]
        outputs.append(
            {
                "id": qid,
                "answer": result["answer"],
                "answerable": bool(result.get("answerable", False)),
                "citations": citations,
            }
        )

    out_path = Path(output_json)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(outputs, indent=2), encoding="utf-8")
    return outputs


def main() -> None:
    if len(sys.argv) != 4:
        print("Usage: python ask.py <docs_folder> <questions_json> <output_json>", file=sys.stderr)
        sys.exit(1)
    run_batch(sys.argv[1], sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
