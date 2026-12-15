# SevaMitra AI

**SevaMitra AI** is a Multi-Agent Intelligent Citizen Service Navigator built as a final-year B.Tech CSE project. Citizens describe their situation in plain language (**English, Telugu, or Hindi**) and receive a personalised, source-backed advisory action plan for Telangana and Central Government welfare schemes across four categories: **Farmers, Students, Women, and Senior Citizens**.

> **Advisory Notice:** SevaMitra AI is strictly advisory and never submits applications on behalf of users. Until verified government scheme records are added by the project team, all scheme records are clearly marked `SAMPLE ...` (`"is_sample": true`) with `example.gov.in` links.

---

## Tech Stack
- **Frontend:** React (Vite, JavaScript), React Router, `react-i18next`, Axios, CSS Modules, Vitest + React Testing Library
- **Backend:** Python, FastAPI, Pydantic v2, SQLAlchemy 2, Pytest, Ruff
- **Agents & RAG (upcoming phases):** LangGraph, LangChain, SQLite checkpointer, Chroma (`intfloat/multilingual-e5-base`), provider-agnostic LLM wrapper (`LLM_PROVIDER=mock` supported with zero API keys)
- **PDF (upcoming phases):** `fpdf2` + `uharfbuzz` + Noto fonts for English, Telugu, and Hindi
- **CI:** GitHub Actions (`.github/workflows/ci.yml`)

---

## Project Structure
```text
.
├── AGENTS.md
├── README.md
├── .env.example
├── .gitignore
├── .github/workflows/ci.yml
├── docs/
│   ├── requirements.md
│   ├── architecture.md
│   ├── api.md
│   ├── decisions.md
│   └── viva.md
├── data/
│   ├── raw/
│   ├── schemes/
│   └── permissions/
├── backend/
│   ├── app/
│   └── tests/
└── frontend/
    └── src/
```

---

## Quick Start (Windows PowerShell)

### 1. Environment Configuration
Copy `.env.example` to `.env` in the repository root (if needed for custom overrides):
```powershell
Copy-Item .env.example .env
```
By default, `LLM_PROVIDER=mock` works without any API keys.

### 2. Run Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```
*(If `python` resolves to the Microsoft Store stub on Windows, use the full Python executable path, e.g. `C:\Users\Charan\AppData\Local\Python\pythoncore-3.14-64\python.exe -m venv .venv`.)*

Verify health endpoint:
- Open `http://127.0.0.1:8000/health`

### 3. Run Frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
- Open `http://localhost:5173`

---

## Running Lint & Tests Locally
Backend (from `backend/`):
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\pytest.exe
```

Frontend (from `frontend/`):
```powershell
npm run lint
npm test
npm run build
```
