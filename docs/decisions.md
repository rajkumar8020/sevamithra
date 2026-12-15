# Architectural & Engineering Decisions

## D001 — Repository Root Layout (Phase 0)
- **Decision:** Place project files directly at the workspace root (`c:\Users\Charan\OneDrive\Desktop\sevamithra`) rather than nesting an extra `sevamitra-ai/` directory.
- **Reason:** The workspace folder already represents the project root, avoiding redundant nesting in paths and CI scripts.

## D002 — Python Virtual Environment with Explicit Interpreter (Phase 0)
- **Decision:** Create `backend/.venv` using Python 3.14.3 (`C:\Users\Charan\AppData\Local\Python\pythoncore-3.14-64\python.exe`) and invoke `.venv\Scripts\python.exe` / `.venv\Scripts\pytest.exe` / `.venv\Scripts\ruff.exe` directly.
- **Reason:** On Windows, `WindowsApps\python.exe` precedes the user Python install in `PATH` and fails inside restricted shells; a local `.venv` isolates pinned packages cleanly. (If future AI/PDF wheels lack Python 3.14 support in Phase 1/3, we will document switching `.venv` to Python 3.12.)

## D003 — Frontend Translation Keys from Commit 1 (Phase 0)
- **Decision:** Configure `react-i18next` with `en`, `te`, and `hi` resource files in Phase 0 and keep every visible label behind translation keys (`t(...)`).
- **Reason:** Avoids retrofitting strings in Phase 3 and enforces multilingual parity across all 8 routes from the start.

## D004 — Vite Proxy + Configurable API Base URL (Phase 0)
- **Decision:** Use `VITE_API_BASE_URL` (default `http://127.0.0.1:8000`) in Axios while keeping CORS origins configurable via `.env`.
- **Reason:** Keeps development straightforward on Windows (`localhost:5173` -> `127.0.0.1:8000`) and allows environment-specific origins in deployment.

## D005 — Offline Mock Embedder Alongside E5 HuggingFace Embedder (Phase 1)
- **Decision:** Provide `MockHashEmbedder` (`EMBEDDING_PROVIDER=mock`) alongside `HuggingFaceE5Embedder` (`intfloat/multilingual-e5-base`), both enforcing E5 `passage: ` and `query: ` prefixes and normalized vectors in Chroma.
- **Reason:** Keeps `pytest` and GitHub Actions CI fast and 100% offline without downloading a 1 GB model, while preserving exact Chroma retrieval behavior and supporting `intfloat/multilingual-e5-base` via `.env`.

## D006 — In-Memory Sliding-Window Rate Limiter (Phase 1)
- **Decision:** Implement a lightweight thread-safe `InMemoryRateLimiter` in `app/core/rate_limit.py` for `/api/chat` (and later `/api/admin/login`).
- **Reason:** Avoids external Redis infrastructure for local B.Tech team setups while enforcing configurable per-minute rate limits (`RATE_LIMIT_CHAT=20/minute`).

## D007 — Explicit Consent and Strict Field Allow-List for Citizen Profiles (Phase 2)
- **Decision:** Use Pydantic `extra="forbid"` plus regex validators rejecting Aadhaar/PAN-shaped strings in `CitizenProfileData`, and require `consent_given=true` on `PUT /api/profile/{session_id}` alongside `DELETE /api/profile/{session_id}`.
- **Reason:** Guarantees no sensitive ID numbers are stored even by accident, and enforces explicit consent before writing session profiles to SQLAlchemy.

## D008 — Optional Conversational Interrupt Mode with Inline Detail Check (Phase 2)
- **Decision:** Support LangGraph `interrupt()` / `Command(resume=...)` in `profile` when `interactive_interrupt=True`, while keeping default `POST /api/chat` non-blocking (returning `More information needed` and `missing_fields`) and providing inline field completion on `SchemeDetailPage`.
- **Reason:** Citizens get immediate ranked results on their first query while both LangGraph HITL resume and interactive missing-field resolution work seamlessly.



## D009 — Bundled Noto Sans Fonts with Script Fallback for Multilingual PDFs (Phase 3)
- **Decision:** Bundle open-source `NotoSans-Regular.ttf`, `NotoSansTelugu-Regular.ttf`, and `NotoSansDevanagari-Regular.ttf` in `backend/app/assets/fonts/`, enable `pdf.set_text_shaping(True)` (`uharfbuzz`), and call `pdf.set_fallback_fonts(...)`.
- **Reason:** Ensures Telugu and Hindi conjuncts/matras shape accurately across Windows and Linux CI while keeping mixed English scheme names (`SAMPLE ...`) readable without missing-glyph boxes.

## D010 — Bcrypt + Expiring PyJWT Bearer Auth for Admin Routes (Phase 3)
- **Decision:** Protect `/api/admin/*` endpoints with `bcrypt` password hashing and short-lived `HS256` JWT tokens (`ADMIN_TOKEN_EXPIRE_MINUTES=60`), plus rate-limited `POST /api/admin/login` (`5/minute`).
- **Reason:** Simple, standard stateless auth with zero external identity-server setup, easy for students to explain and configure via `.env`.

## D011 — Multilingual Concept Mapping for Offline Mock Retrieval (Phase 4)
- **Decision:** Add lightweight EN/TE/HI concept stem mapping (`extract_multilingual_tokens`) in `app/rag/embeddings.py` used strictly by `MockHashEmbedder` and lexical scoring when `EMBEDDING_PROVIDER=mock`.
- **Reason:** Ensures offline CI and mock-mode evaluation handle Telugu and Hindi queries cleanly (`100%` Top-3 accuracy across 50 EN/TE/HI queries) without altering production `intfloat/multilingual-e5-base` vector semantics.
