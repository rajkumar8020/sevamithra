# Architecture — SevaMitra AI

## System Architecture Diagram

```mermaid
flowchart LR
  User["Citizen / Admin Browser (EN / TE / HI)"] --> UI["React SPA (Vite + react-i18next + CSS Modules)"]
  UI --> API["FastAPI REST API + Security Headers + Rate Limiting"]

  subgraph Backend["Backend Services (backend/app/)"]
    API --> Auth["Admin Auth (bcrypt + PyJWT)"]
    API --> DB["SQLAlchemy 2 (SQLite Dev / PostgreSQL Prod)"]
    API --> Elig["Deterministic Eligibility Engine (Python Rules)"]
    API --> Docs["Document & Permission Matchers"]
    API --> PDF["Multilingual PDF Exporter (fpdf2 + uharfbuzz + Noto)"]
    API --> Graph["LangGraph Orchestrator (SqliteSaver Checkpointer)"]
  end

  Graph --> Intent["intent (LLM + fallback)"]
  Intent --> Profile["profile (interrupt/resume)"]
  Profile --> Location["location (state/district/mandal)"]
  Location --> Discovery["discovery (Chroma + E5 prefixes)"]
  Discovery --> EligNode["eligibility (deterministic rules)"]
  EligNode --> Rules["rules (permissions)"]
  EligNode --> DocNode["document (dedup checklist)"]
  EligNode --> Process["process (grounded steps)"]
  Rules --> Explain["explanation (plain language)"]
  DocNode --> Explain
  Process --> Explain

  Discovery --> Chroma["Chroma Persistent Vector Store"]
  Intent --> LLM["LLMClient (mock / OpenAI / Gemini)"]
  Profile --> LLM
  Process --> LLM
  Explain --> LLM
```

## Component Responsibilities
- **Frontend (`frontend/src/`):** Mobile-first React SPA using `react-i18next` translation keys across all 8 pages (`Home`, `Onboarding`, `Results`, `SchemeDetail`, `Checklist`, `ActionPlan`, `Feedback`, `Admin`) and symbol + text accessibility (`✓`, `✗`, `?`) so eligibility is never conveyed by colour alone.
- **API & Security (`backend/app/api/`, `core/`):** Pydantic v2 input validation, restricted CORS, security response headers (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`), sliding-window rate limits on `/api/chat` and `/api/admin/login`, `bcrypt` + expiring `HS256` JWT for `/api/admin/*`, and strict PII rejection (no Aadhaar, PAN, or bank numbers).
- **LangGraph Workflow (`backend/app/agents/`):** Executes `intent -> profile -> location -> discovery -> eligibility -> [rules, document, process in parallel] -> explanation` with `SqliteSaver` checkpoints (`thread_id=session_id`), `interrupt()` / `Command(resume=...)` HITL support, prompt-injection delimiter wrapping, 1-retry timeout handling, and deterministic fallbacks.
- **RAG Retrieval (`backend/app/rag/`):** Local persistent Chroma vector store using `intfloat/multilingual-e5-base` (`passage: ` and `query: ` prefixes) in production or deterministic offline `MockHashEmbedder` (`EMBEDDING_PROVIDER=mock`) for zero-key testing and CI.
- **Deterministic Rules & PDF (`backend/app/services/`):** Pure Python rule engine (`equals`, `not_equals`, `in`, `gte`, `lte`, `between`, `is_true`) and `fpdf2` + `uharfbuzz` PDF renderer with bundled Google Noto fonts (`NotoSans`, `NotoSansTelugu`, `NotoSansDevanagari`).
