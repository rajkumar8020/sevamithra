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
