"""Run evaluation against both dev_questions.json and custom evals/eval_questions.json."""
from __future__ import annotations

import json
import sys
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVALS_DIR.parent
SRC_DIR = ROOT_DIR / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from evaluation import evaluate_dataset


def main() -> None:
    docs_folder = ROOT_DIR / "problem_c_deal_qa" / "data" / "deal_pack"

    dev_report = evaluate_dataset(
        docs_folder=docs_folder,
        questions_path=ROOT_DIR / "problem_c_deal_qa" / "data" / "dev_questions.json",
        answers_path=ROOT_DIR / "problem_c_deal_qa" / "data" / "dev_answers.json",
    )

    custom_report = evaluate_dataset(
        docs_folder=docs_folder,
        questions_path=EVALS_DIR / "eval_questions.json",
        answers_path=EVALS_DIR / "eval_answers.json",
    )

    print("=== DEV BENCHMARK (20 questions) ===")
    print(json.dumps({k: v for k, v in dev_report.items() if k != "details"}, indent=2))

    print("\n=== CUSTOM EVALS (22 questions) ===")
    print(json.dumps({k: v for k, v in custom_report.items() if k != "details"}, indent=2))


if __name__ == "__main__":
    main()
