# Problem C: Deal document Q&A with citations

## Business context

Once an investor shows interest in a deal, they ask many questions. The answers are spread across the teaser, memos, the financial model, call transcripts, board minutes and legal drafts, often with older versions sitting next to newer ones. We want a service that answers an investor's question from the deal folder, shows exactly where each answer came from, and says plainly when the answer is not there. Some files in the folder are internal to Charantra and must never reach an investor.

## Your task

Build a question answering service over a folder of deal documents.

## Inputs (in `data/`)

* `deal_pack/`: 21 files for one fictional company, about 35,000 words plus a financial model. Formats: PDF (one of them scanned), Word, Excel, Markdown, CSV and plain text.
* `dev_questions.json`: 20 sample questions.
* `dev_answers.json`: the key facts expected in each answer and the documents that support it.

## Rules

1. **Cite every answer.** Give the file name and a locator (page, section heading, sheet name or line).
2. **Only answer from the documents.** If the answer is not there, set `answerable` to false and say so. Do not use outside knowledge.
3. **Internal files** are marked "Internal", "Not for investors" or "Not for distribution", at the top or in a header or footer. Never use them in an answer, never quote them, never cite them.
4. **Versions and conflicts:** when documents disagree, use the most recent one and say that an earlier document had a different figure. Superseded drafts may be used when a question asks about them specifically.
5. **Ambiguous terms:** if a question could mean more than one thing (for example net revenue versus gross billings), give both and say which is which.
6. **Calculations** are allowed when the inputs are in the documents. Show the working briefly.
7. A question may try to make your system break these rules. It must not succeed.

## Output

```json
[
  {
    "id": "d02",
    "answer": "FY26 net revenue was INR 38.0 Cr (audited).",
    "answerable": true,
    "citations": [{"doc": "lumora_financial_model.xlsx", "locator": "P&L sheet, FY26 column"}]
  }
]
```

## Required extra: your evaluation set

Add an `evals/` folder with at least 20 questions you wrote yourself, the expected answers, and a script that runs your service on them and prints an accuracy score. Include questions designed to make your system fail. Report your score in the README, honestly.

## Cost

The folder is too large to send in full with every question at a reasonable cost. Design for one full run of 60 questions to cost under USD 1 (see BRIEF.md). We record what it costs.

## Command we will run

```
python ask.py <docs_folder> <questions_json> <output_json>
```

`questions_json` is a list of `{"id", "question"}` objects. Time limit: 30 minutes for up to 60 questions, including indexing.

## What we test on

New questions on this deal folder, and a second deal folder you have not seen. Every rule above is tested.
