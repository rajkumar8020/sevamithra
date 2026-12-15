# Requirements — SevaMitra AI

## Problem Statement
Citizens often know their need (e.g., *"I am a farmer and my crop failed"*) in English, Telugu, or Hindi, but do not know which Telangana state or central government schemes apply, whether they are eligible, what documents or local permissions are required, or how to apply.

## Scope & Target Categories
- **Geography:** Telangana State + Central Government schemes
- **Categories:** Farmers, Students, Women, Senior Citizens (target 30–40 verified schemes in final dataset; `SAMPLE ...` placeholder records until verified records are supplied)
- **Advisory Boundary:** Strictly informational and advisory; never submits applications.

## Modules
- **M1:** Home and natural-language query (search/chat box and category tiles)
- **M2:** Multilingual support (English, Telugu, Hindi)
- **M3:** Profile and location capture (`occupation`, `age`, `gender`, `social_category`, `income_band`, `state`, `district`, `mandal`)
- **M4:** Scheme discovery (ranked results with relevance score and short reason)
- **M5:** Scheme detail and deterministic eligibility checklist (`✓` / `✗` / `?`)
- **M6:** Personalised, de-duplicated, downloadable document checklist
- **M7:** Local rules and permissions (NOCs, registrations, with sources)
- **M8:** Combined Action Plan with multilingual PDF export
- **M9:** Feedback, escalation, and admin console

## Non-Functional & Safety Requirements
- Never fabricate government facts (`is_sample: true` for fictional test data).
- Deterministic Python eligibility rules only.
- Always show `source_url` and `last_verified`.
- Never collect Aadhaar, PAN, bank account, or government ID numbers.
- Consent before saving profile + delete support.
- Mobile-first, keyboard accessible, never signal status by colour alone, all UI strings via translation keys.
- Offline/mock mode (`LLM_PROVIDER=mock`) for local dev and CI without API keys.
