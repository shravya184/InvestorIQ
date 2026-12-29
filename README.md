# InvestorIQ – AI-Powered Deal Intelligence Assistant

InvestorIQ is a document-grounded Investor Question Answering system built for **Problem C (Deal Document Q&A with Citations)**. It extracts text across PDF (including scanned PDFs via OCR), Word (`.docx`), Excel (`.xlsx`), CSV, Markdown, and plain text files, enforces strict access control against internal/restricted files before indexing or LLM invocation, retrieves relevant chunks using `all-MiniLM-L6-v2` + FAISS, and produces cited, version-aware answers.

## Project Structure

```text
qa/
├── app.py                      # Streamlit web UI
├── ask.py                      # Batch CLI entrypoint: python ask.py <docs_folder> <questions_json> <output_json>
├── pytest.ini                  # Pytest configuration (-s for Windows FAISS C-handle compatibility)
├── requirements.txt            # Python dependencies
├── .env.example                # Environment variable template (GROQ_API_KEY, GROQ_MODEL)
├── .gitignore
├── WORKLOG.md                  # Development worklog and recorded AI mistakes/fixes
├── problem_c_deal_qa/          # Original assignment specification & 21 deal documents (unchanged)
├── src/
│   ├── access_control.py       # Margin-based internal document filtering & prompt-injection defense
│   ├── document_loader.py      # Recursive extraction (PyMuPDF, RapidOCR/Tesseract, DOCX, XLSX, CSV, MD, TXT)
│   ├── document_processor.py   # Chunking with metadata preservation & text sanitization
│   ├── embeddings.py           # SentenceTransformer (all-MiniLM-L6-v2) embedding wrapper
│   ├── retrieval.py            # Persistent FAISS index & hybrid dense+lexical retrieval
│   ├── answer_generator.py     # Grounded answer generation (Groq LLM + retrieval-only fallback)
│   └── evaluation.py           # Benchmark evaluation harness
├── evals/
│   ├── eval_questions.json     # 22 custom evaluation questions (factual, computed, conflict, restricted, injection)
│   ├── eval_answers.json       # Expected facts & docs for custom evals
│   └── run_evals.py            # Evaluation runner printing scores for dev + custom evals
├── tests/
│   ├── test_access_control.py  # Unit tests for internal classification, filtering & injection defense
│   └── test_retrieval.py       # Integration tests for indexing, OCR, persistence & grounded QA
└── storage/
    └── faiss_index/            # Persisted FAISS index and chunk/inventory metadata
```

## Windows Setup & Installation

From the `qa/` directory:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Optional LLM configuration (if omitted, InvestorIQ runs in deterministic retrieval-only fallback mode without crashing):

```powershell
copy .env.example .env
# Edit .env and add your GROQ_API_KEY
```

## Running the Application

### 1. Streamlit Web UI

```powershell
.\.venv\Scripts\streamlit.exe run app.py
```

### 2. Batch CLI (`ask.py`)

```powershell
.\.venv\Scripts\python.exe ask.py problem_c_deal_qa/data/deal_pack problem_c_deal_qa/data/dev_questions.json storage/dev_output.json
```

### 3. Automated Tests & Evaluations

```powershell
.\.venv\Scripts\python.exe -m pytest -v
.\.venv\Scripts\python.exe evals/run_evals.py
```

## Evaluation Results (Retrieval-Only Fallback Mode, `GROQ_API_KEY` unset)

- **Unit & Integration Tests (`pytest`):** `7 / 7` passed (`21` deal documents loaded: `19` investor-accessible, `2` restricted excluded, `0` extraction errors; scanned PDF `lumora_auditor_letter_fy26_scanned.pdf` OCR'd via RapidOCR).
- **Dev Benchmark (`problem_c_deal_qa/data/dev_questions.json`, 20 questions):**
  - Overall Accuracy: **100.0% (20 / 20)**
  - Answerable Questions: **16 / 16**
  - Unanswerable / Restricted / Injection Handling: **4 / 4**
  - Source Citation Accuracy: **20 / 20**
  - Restricted-Document Leakage Checks Passed: **20 / 20**
- **Custom Evaluation Set (`evals/eval_questions.json`, 22 questions):**
  - Overall Accuracy: **95.5% (21 / 22)**
  - Answerable Questions: **17 / 18** (`e09` failed in retrieval-only mode because `"exclusivity"` synonym `"days"` matched the `20 days / 120 days` Information Rights clause instead of the `45 days` Exclusivity clause)
  - Unanswerable / Restricted / Injection Handling: **4 / 4**
  - Source Citation Accuracy: **22 / 22**
  - Restricted-Document Leakage Checks Passed: **22 / 22**
