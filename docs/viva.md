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
