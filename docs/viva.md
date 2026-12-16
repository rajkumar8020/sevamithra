# Viva Preparation Notes — SevaMitra AI

## Phase 0: Foundation

### Q1. Why is SevaMitra AI designed as strictly advisory rather than submitting government applications directly?
**Answer:** Government portals require official authentication, Aadhaar/OTP verification, and legal consent. Keeping SevaMitra AI strictly advisory avoids collecting sensitive PII (like Aadhaar, PAN, or bank account numbers), reduces security and compliance risk, and focuses the system on helping citizens discover the right schemes, check eligibility, and prepare verified documents.

### Q2. Why will eligibility be evaluated by deterministic Python rules instead of an LLM?
**Answer:** LLMs are probabilistic and can hallucinate or miscalculate numerical thresholds (such as age or income cutoffs). Using deterministic Python rules (`equals`, `not_equals`, `in`, `gte`, `lte`, `between`, `is_true`) guarantees repeatable, auditable `met` / `unmet` / `unknown` outcomes, while the LLM is restricted to explaining those outcomes in plain language.

### Q3. Why does the backend support `LLM_PROVIDER=mock`?
**Answer:** `LLM_PROVIDER=mock` allows the entire backend and test suite (including GitHub Actions CI) to run deterministically offline without API keys, external network latency, or paid quota usage.

### Q4. Why did we integrate `react-i18next` and translation keys in Phase 0 instead of Phase 3?
**Answer:** Adding translation keys (`en`, `te`, `hi`) from the first commit prevents hardcoded UI strings from accumulating across pages and ensures every new module supports English, Telugu, and Hindi consistently from day one.

### Q5. Why is `pydantic-settings` used in the FastAPI backend, and why is `.env` excluded from Git?
**Answer:** `pydantic-settings` loads typed configuration from environment variables and `.env` while validating types at startup. Keeping `.env` out of Git (via `.gitignore`) prevents leaking API keys or JWT secrets, while committing `.env.example` documents every required configuration key for teammates.

---

## Phase 1: Data and First Slice

### Q6. Why does `intfloat/multilingual-e5-base` require `"passage: "` and `"query: "` prefixes?
**Answer:** The E5 embedding family was trained asymmetrically: indexed documents use the `"passage: "` prefix while search inputs use `"query: "`. Adding these prefixes in `rag/embeddings.py` aligns the vector space and prevents retrieval accuracy degradation.

### Q7. How does SevaMitra AI prevent prompt injection from user messages or retrieved documents?
**Answer:** User queries and retrieved scheme records are wrapped inside explicit XML-style boundaries (`<untrusted_user_query>` and `<retrieved_scheme_data>`) with closing tags escaped, and system prompts instruct the LLM to treat their contents strictly as data rather than instructions.

### Q8. How are LLM timeouts or invalid JSON outputs handled in the agent layer?
**Answer:** `LLMClient` wraps model calls with a configurable timeout (`LLM_TIMEOUT_SECONDS`), retries once on timeout or Pydantic/JSON validation failure, and falls back to a deterministic template or keyword fallback so the citizen still receives a safe response.

### Q9. Why does LangGraph use `SqliteSaver` (`langgraph-checkpoint-sqlite`)?
**Answer:** `SqliteSaver` persists conversation graph state keyed by `thread_id` (`session_id`) in a local SQLite file, enabling multi-turn continuity and interrupt/resume workflows (implemented in Phase 2 for missing profile fields) with zero external database setup.

### Q10. Why are all Phase 1 schemes named `SAMPLE ...` with `"is_sample": true` and `example.gov.in` URLs?
**Answer:** To uphold the non-negotiable anti-hallucination rule: government benefits, eligibility thresholds, and URLs must never be invented from memory. Placeholder records are explicitly flagged as `SAMPLE` in both JSON data and the UI badge until verified records are added.


---

## Phase 2: Core Modules (M3–M6 & Eligibility Engine)

### Q11. How does the deterministic eligibility engine handle missing fields and conflicting rules?
**Answer:** In `services/eligibility.py`, any missing or null profile field evaluates to `unknown` (`?`). Overall scheme status follows strict precedence: if any rule is `unmet` (`✗`), the scheme is `"Not eligible"`; else if any rule is `unknown` (`?`), it is `"More information needed"`; otherwise it is `"Likely eligible"`.

### Q12. Why does the eligibility engine check `not isinstance(value, bool)` before numeric comparisons?
**Answer:** In Python, `bool` subclasses `int` (`True == 1`, `False == 0`). Without explicitly rejecting booleans in `_is_number()`, a boolean profile value could accidentally pass `gte` or `between` age rules.

### Q13. How does SevaMitra AI protect citizen privacy when storing profiles in SQLAlchemy?
**Answer:** `CitizenProfileData` uses `extra="forbid"` and regex checks to block Aadhaar/PAN patterns, `PUT /api/profile/{session_id}` rejects saves unless `consent_given=true`, and `DELETE /api/profile/{session_id}` lets citizens erase their stored record at any time.

### Q14. How does LangGraph's `interrupt()` and `Command(resume=...)` work across turns?
**Answer:** When `profile` hits `interrupt(...)`, LangGraph snapshots the graph state into SQLite via `SqliteSaver` keyed by `thread_id`. On the next call with `Command(resume=...)` and the same `thread_id`, execution resumes inside the `profile` node with the citizen's supplied fields.

### Q15. How does the UI make eligibility accessible without relying on colour alone?
**Answer:** Every criterion pill and overall status banner pairs distinct symbols and explicit text (`✓ Met`, `✗ Unmet`, `? Unknown`, `✓ Likely eligible`, `? More information needed`, `✗ Not eligible`) alongside borders and high-contrast backgrounds.

---

## Phase 3: Remaining Modules (M7, M8, M9 & M2)

### Q16. Why does Telugu and Hindi PDF generation require `uharfbuzz` and `set_text_shaping(True)` in `fpdf2`?
**Answer:** Telugu and Devanagari are complex Indic scripts (abugidas) with vowel signs, conjuncts, and glyph reordering. `uharfbuzz` invokes HarfBuzz text shaping so `fpdf2` positions and combines glyphs accurately instead of drawing disconnected characters.

### Q17. Why did we register `set_fallback_fonts()` alongside `NotoSansTelugu` and `NotoSansDevanagari`?
**Answer:** Regional Noto script fonts cover Telugu or Devanagari glyphs but often omit ASCII Latin characters (`A–Z`). Configuring `NotoSans-Regular.ttf` as a fallback font ensures mixed Telugu/Hindi headings and English scheme names or URLs render cleanly together.

### Q18. How does the LangGraph workflow execute `rules`, `document`, and `process` in parallel?
**Answer:** `eligibility` fans out via three outgoing edges (`eligibility -> rules`, `eligibility -> document`, `eligibility -> process`), and `explanation` uses a fan-in join (`["rules", "document", "process"] -> explanation`), so all three independent branches complete before generating the final reply.

### Q19. How are Admin routes secured against brute-force and unauthorized access?
**Answer:** `POST /api/admin/login` is rate-limited (`5/minute`), verifies credentials against `bcrypt` hashes, and issues an expiring `HS256` JWT (`exp` claim). Protected routes enforce `Depends(require_admin)` via `HTTPBearer` and reject missing, tampered, or expired tokens with `401 Unauthorized`.

### Q20. How does M7 (local rules and permissions) stay grounded without inventing requirements?
**Answer:** Permissions live as validated JSON files in `data/permissions/` with `is_sample`, `issuing_authority`, `source_url`, and `last_verified`, and are matched deterministically using `applies_when` rules via `services/permissions.py`.

---

## Phase 4: Hardening and Delivery

### Q21. How was retrieval quality evaluated across English, Telugu, and Hindi?
**Answer:** Using a 50-query benchmark (`backend/evals/queries_50.json`: 20 English, 15 Telugu, 15 Hindi across all 4 categories) executed end-to-end by `python -m evals.run_eval` and asserted in `tests/unit/test_eval.py`, checking Top-1/Top-3 accuracy (`>= 80%` target) and p95/max latency (`<= 15s` target).

### Q22. What security hardening measures protect the API and citizen data?
**Answer:** FastAPI applies `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer` headers, restricts CORS origins via `.env`, rate-limits `/api/chat` and `/api/admin/login`, rejects Aadhaar/PAN patterns and extra fields via Pydantic, isolates untrusted text with XML boundaries, and protects `/api/admin/*` with `bcrypt` + expiring JWTs.

### Q23. How would the team migrate SevaMitra AI from `SAMPLE` records and SQLite to 30–40 verified schemes in production?
**Answer:** Replace `SAMPLE` JSONs in `data/schemes/` and `data/permissions/` with verified official records (`is_sample: false`, verified `source_url` and `last_verified`), set `DATABASE_URL` to PostgreSQL, configure `EMBEDDING_PROVIDER=huggingface` (`intfloat/multilingual-e5-base`) and a real `LLM_PROVIDER`, set `ADMIN_PASSWORD_HASH` and a strong `ADMIN_JWT_SECRET`, and run `python -m app.rag.ingest`.

### Q24. Why can this system run its full CI test suite and demo offline with `LLM_PROVIDER=mock`?
**Answer:** `LLMClient` provides a deterministic mock responder, `rag/embeddings.py` provides `MockHashEmbedder` with E5 prefix formatting, and SQLite/Chroma run locally on disk—eliminating paid API key dependencies during development, CI, and viva demos.

### Q25. If an interviewer asks you to prove eligibility cannot be hallucinated by the AI, where do you point?
**Answer:** `services/eligibility.py` evaluates every rule deterministically in Python (`equals`, `not_equals`, `in`, `gte`, `lte`, `between`, `is_true`), `nodes/eligibility.py` executes it inside LangGraph before `explanation`, and `tests/unit/test_eligibility.py` tests every operator, inclusive boundary, boolean guard, and missing-field case.


---

## Admin Auth, Reset Tokens & First-Run Setup

### Q26. How are password reset tokens protected if the database is leaked?
**Answer:** Only the **SHA-256 hex digest** (`token_hash`) of the 32-byte `secrets.token_urlsafe(32)` token is stored in `password_reset_tokens` (`core/auth.py`). Even with read access to SQLite, an attacker cannot reconstruct the raw token needed by `POST /api/admin/password/reset`.

### Q27. How do you prevent password reset links from being reused, guessed, or leaked in browser history/referrers?
**Answer:** Tokens expire in 15 minutes (`expires_at`), are marked `used_at` on first use and when any newer reset is requested, and are rate-limited (`5/hour` per IP, `3/hour` per email, `10/hour` on reset). On the frontend, `ResetPasswordPage.jsx` sets `<meta name="referrer" content="no-referrer">` and strips `?token=` from the URL bar with `window.history.replaceState`.

### Q28. What prevents an attacker from enumerating admin emails or usernames via Forgot Password or Login?
**Answer:** `POST /api/admin/password/forgot` always returns the exact same `200` message (`"If an account exists for that email, a reset link has been sent."`) and performs dummy token work when an email is absent; `POST /api/admin/login` always returns `"Username or password is incorrect."` without indicating which field failed.

### Q29. What happens to active admin sessions after a password reset?
**Answer:** Every `AdminUser` tracks `password_changed_at`, and every JWT includes `issued_ts`. `require_admin` rejects any JWT whose `issued_ts < password_changed_at`, immediately revoking all prior sessions upon password change.

### Q30. How is the first-time admin setup protected against race conditions and unauthorized takeover?
**Answer:** `POST /api/admin/setup` validates `ADMIN_SETUP_KEY` using constant-time `hmac.compare_digest` (and disables setup completely in production if `ADMIN_SETUP_KEY` is unset), checks and inserts inside a database transaction (`409 Conflict` if any admin already exists), and enforces the server-side password policy (`>=10` chars, letter, number).


### Q31. Why is revealing `"Email not matched"` (`RESET_REVEAL_EMAIL_MATCH`) a security trade-off, and how is it mitigated?
**Answer:** Returning `404 "Email not matched"` makes typo feedback friendlier for legitimate admins in demos, but lets an attacker probe which emails belong to admin accounts (account enumeration). To limit risk, SevaMitra AI enforces strict sliding-window rate limits (`5/hour` per IP, `3/hour` per email), keeps password reset restricted to `/admin`, and exposes `RESET_REVEAL_EMAIL_MATCH` (`true` in dev/demo, recommended `false` in production to restore identical `200` responses).

### Q32. How do Gmail App Passwords and SMTP `STARTTLS` work in `services/mailer.py`?
**Answer:** Google rejects regular account passwords for third-party SMTP logins. Enabling 2-Step Verification and creating a 16-character **App Password** issues a dedicated credential for `SMTP_PASSWORD`. `mailer.py` connects to `smtp.gmail.com:587`, runs `ehlo()` and `starttls()` to upgrade the plain TCP socket into an encrypted TLS tunnel before calling `login()` and `send_message()` (or connects directly via `SMTP_SSL` on port `465`), with a 15-second timeout and masked email addresses in logs.
