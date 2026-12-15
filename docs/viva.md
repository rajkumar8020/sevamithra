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

