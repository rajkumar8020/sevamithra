# Deployment Guide — SevaMitra AI

## 1. Environment Configuration
Copy `.env.example` to `.env` on the target server and set production values (never commit `.env`):
- `APP_ENV=production`
- `CORS_ORIGINS=https://your-frontend-domain.example`
- `DATABASE_URL=postgresql+psycopg://user:password@host:5432/sevamitra` *(install `psycopg[binary]` when using PostgreSQL; SQLAlchemy 2.0 models are PostgreSQL-compatible)*
- `LLM_PROVIDER=gemini` *(or `openai`)* with `LLM_MODEL` and matching API key (`GOOGLE_API_KEY` or `OPENAI_API_KEY`)
- `EMBEDDING_PROVIDER=huggingface` and `EMBEDDING_MODEL=intfloat/multilingual-e5-base`
- `ADMIN_USERNAME=admin`
- `ADMIN_PASSWORD_HASH=<bcrypt hash>` *(generate with Python `bcrypt` rather than storing plaintext `ADMIN_PASSWORD`)*
- `ADMIN_JWT_SECRET=<32+ char cryptographically random secret>`
- `ADMIN_TOKEN_EXPIRE_MINUTES=60`

## 2. Backend Deployment
1. Install Python `3.11+` and create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.txt
   ```
2. Ingest verified scheme records into Chroma:
   ```bash
   cd backend
   python -m app.rag.ingest
   ```
3. Run FastAPI behind a reverse proxy (Nginx / Caddy with HTTPS TLS) using Uvicorn / Gunicorn:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
   ```

## 3. Frontend Build & Hosting
1. Set `VITE_API_BASE_URL=https://api.your-domain.example` during build.
2. Build static assets:
   ```bash
   cd frontend
   npm ci
   npm run build
   ```
3. Serve `frontend/dist/` via Nginx, Vercel, Cloudflare Pages, or any static web server configured for SPA history fallback (`index.html`).

## 4. Verified Data Curation (Moving from `SAMPLE` to 30–40 Verified Schemes)
1. Replace or add JSON files in `data/schemes/` and `data/permissions/` using official government gazettes/portals.
2. Set `"is_sample": false`, verify `source_url` and `last_verified` (`YYYY-MM-DD`), and test Pydantic validation with `pytest tests/unit/test_schemas.py`.
3. Re-run `python -m app.rag.ingest` (or add/edit directly via the authenticated Admin Console).
