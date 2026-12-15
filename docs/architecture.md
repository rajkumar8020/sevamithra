# Architecture — SevaMitra AI

## High-Level Overview
SevaMitra AI uses a decoupled client-server architecture:
- **Frontend (`frontend/`):** React SPA (Vite, JavaScript) with React Router, `react-i18next` (`en`, `te`, `hi`), Axios API client, and plain CSS Modules.
- **Backend (`backend/`):** FastAPI REST API + Pydantic v2 validation + SQLAlchemy 2 persistence (SQLite in dev, PostgreSQL-compatible models for deployment).
- **Agent Orchestration (Phase 1+):** LangGraph workflow (`intent -> profile -> location -> discovery -> eligibility -> [rules, document, process] -> explanation`) with SQLite checkpointer for conversation state and interrupt/resume on missing profile fields.
- **Retrieval (Phase 1+):** Persistent local Chroma vector store using `intfloat/multilingual-e5-base` (`query:` / `passage:` prefixes).
- **Deterministic Eligibility Engine (Phase 2):** Pure Python rule evaluator (`equals`, `not_equals`, `in`, `gte`, `lte`, `between`, `is_true`).
- **PDF Export (Phase 3):** `fpdf2` + `uharfbuzz` + Noto fonts for English, Telugu, and Hindi shaping.

## Phase 0 Baseline
In Phase 0, the backend exposes `GET /health` with `pydantic-settings` configuration and restricted CORS, and the frontend provides the accessible multilingual router shell connected to `GET /health`.
