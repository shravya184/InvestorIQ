# InvestorIQ

A question-answering app for deal documents. It answers investor questions with citations and keeps internal files out of the answers.

**Live demo:** https://investoriq-shravya.streamlit.app/

> The online demo uses made-up sample documents about a fictional company, Northwind Robotics.

## Features

- Answers grounded in the documents, with file and location citations
- Flags conflicting figures between document versions
- Excludes internal and restricted files
- Says when information is not found
- Research workspace with an evidence panel and history

## Try these questions

- What was FY26 net revenue?
- What is the lowest valuation you would accept? (should not be disclosed)

## Tech stack

Python, Streamlit, FAISS, Groq LLM

## Run locally (Windows)

```powershell
git clone https://github.com/shravya184/InvestorIQ.git
cd InvestorIQ
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Add your `GROQ_API_KEY` to `.env`, then start the app:

```powershell
python -m streamlit run app.py
```

## Command line

```powershell
python ask.py <docs_folder> <questions_json> <output_json>
```

## Tests

```powershell
python -m pytest
```

## Project structure

- `app.py`: Streamlit app
- `ask.py`: command-line entry point
- `src/`: document loading, retrieval, access control and answers
- `evals/`: evaluation questions and script
- `tests/`: automated tests
- `sample_docs/`: demo documents

## More details

See [DEVELOPMENT.md](DEVELOPMENT.md) for earlier project notes.