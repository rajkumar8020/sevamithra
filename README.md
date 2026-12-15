# SevaMitra AI

**SevaMitra AI** is a Multi-Agent Intelligent Citizen Service Navigator built as a final-year B.Tech CSE project. Citizens describe their situation in plain language (**English, Telugu, or Hindi**) and receive a personalised, source-backed advisory action plan for Telangana and Central Government welfare schemes across four target categories: **Farmers, Students, Women, and Senior Citizens**.

> **Advisory Notice:** SevaMitra AI is strictly advisory and never submits applications on behalf of users. Until verified government scheme records are supplied by the team, all bundled data records are clearly marked `SAMPLE ...` (`"is_sample": true`) with `https://example.gov.in/...` URLs and a **Sample data** badge in the UI.

---

## Features & Tech Stack
- **Frontend:** React 19 (Vite, JavaScript), React Router, `react-i18next` (`en`, `te`, `hi`), Axios, CSS Modules, Vitest + React Testing Library
- **Backend:** Python 3.11+, FastAPI, Pydantic v2, SQLAlchemy 2 (SQLite dev / PostgreSQL-compatible), Ruff, Pytest
- **Multi-Agent Orchestration:** LangGraph (`intent -> profile -> location -> discovery -> eligibility -> [rules, document, process] -> explanation`) with `SqliteSaver` checkpoints and `interrupt()`/`Command(resume=...)`
- **Retrieval:** Local persistent Chroma vector store (`intfloat/multilingual-e5-base` with `passage:` / `query:` prefixes, plus `EMBEDDING_PROVIDER=mock` for offline/CI runs)
- **Deterministic Eligibility:** Pure Python evaluator (`equals`, `not_equals`, `in`, `gte`, `lte`, `between`, `is_true`)
- **Multilingual PDF:** `fpdf2` + `uharfbuzz` + bundled Google Noto fonts (`NotoSans`, `NotoSansTelugu`, `NotoSansDevanagari`)
- **Security & Admin:** `bcrypt` password hashing, expiring `HS256` JWT (`PyJWT`), CORS & security headers, rate limiting, and strict PII protection (no Aadhaar/PAN/bank numbers)

---

## Project Structure
```text
.
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── .github/workflows/ci.yml
├── docs/                architecture.md, api.md, decisions.md, deployment.md,
│                        requirements.md, user-manual.md, viva.md
├── data/                raw/, schemes/ (SAMPLE JSONs), permissions/ (SAMPLE JSONs)
├── backend/
│   ├── app/             main.py, core/, api/, models/, schemas/, services/, rag/, db/, agents/
│   ├── evals/           queries_50.json, run_eval.py
│   └── tests/           unit/, api/, agents/
└── frontend/
    └── src/             api/, components/, pages/, context/, hooks/, i18n/, styles/, utils/
```

---

## Clean Setup & Run (Windows PowerShell)

### 1. Configure Environment
Copy `.env.example` to `.env` in the repository root:
```powershell
Copy-Item .env.example .env
```
By default, `LLM_PROVIDER=mock` and `EMBEDDING_PROVIDER=mock` run completely offline with no API key.

### 2. Backend Setup, Seed & Start (from `backend/`)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.db.seed
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```
*(If `python` resolves to the Windows Store stub, use your installed Python executable path, e.g. `C:\Users\Charan\AppData\Local\Python\pythoncore-3.14-64\python.exe -m venv .venv`.)*

Verify backend health: `http://127.0.0.1:8000/health`

### 3. Frontend Setup & Start (from `frontend/`)
In a second terminal:
```powershell
cd frontend
npm ci
npm run dev
```
Open `http://localhost:5173`.

---

## Lint, Tests & 50-Query Evaluation

### Backend (from `backend/`)
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\pytest.exe -v
.\.venv\Scripts\python.exe -m evals.run_eval
```

### Frontend (from `frontend/`)
```powershell
npm run lint
npm test
npm run build
```

---

## Documentation
- [Architecture & Diagram](docs/architecture.md)
- [API Reference](docs/api.md)
- [User Manual](docs/user-manual.md)
- [Deployment Guide](docs/deployment.md)
- [Engineering Decisions](docs/decisions.md)
- [Viva Q&A Notes](docs/viva.md)
