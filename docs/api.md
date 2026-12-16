# API Reference — SevaMitra AI

Base URL (local dev): `http://127.0.0.1:8000`

## `GET /health`
Returns service health and current non-secret runtime metadata.

**Response `200 OK`:**
```json
{
  "status": "ok",
  "service": "SevaMitra AI",
  "version": "0.1.0",
  "environment": "development",
  "llm_provider": "mock"
}
```

---

## `GET /api/schemes`
Lists all validated scheme records. Optional query parameter: `category` (`agriculture`, `education`, `women`, `senior_citizens`).

## `GET /api/schemes/{scheme_id}`
Returns the full validated scheme JSON record or `404 Not Found`.

---

## `POST /api/chat`
Processes a plain-language citizen query via the LangGraph navigator (`intent -> discovery -> explanation`). Rate-limited (`RATE_LIMIT_CHAT`, default `20/minute`).

**Request:**
```json
{
  "session_id": "citizen-001",
  "message": "I am a farmer and my crop failed",
  "language": "en"
}
```

**Response `200 OK`:**
```json
{
  "session_id": "citizen-001",
  "language": "en",
  "category": "agriculture",
  "need": "I am a farmer and my crop failed",
  "advisory_only": true,
  "reply": "Advisory summary: Based on your need, top matching sample schemes include SAMPLE Farmer Crop Loss Relief Scheme...",
  "schemes": [
    {
      "id": "sample-farmer-crop-loss-relief",
      "name": "SAMPLE Farmer Crop Loss Relief Scheme",
      "is_sample": true,
      "level": "state",
      "category": "agriculture",
      "benefit": "Sample advisory benefit: financial relief per affected acre for eligible farmers experiencing verified crop loss.",
      "score": 0.912,
      "reason": "Matches agriculture category; Relevant keywords: crop, farmer",
      "source_url": "https://example.gov.in/sample-farmer-crop-loss-relief",
      "last_verified": "2026-12-01"
    }
  ]
}
```

---

## `PUT|GET|DELETE /api/profile/{session_id}`
Stores, retrieves, or deletes a non-sensitive citizen profile (`occupation`, `age`, `gender`, `social_category`, `income_band`, `state`, `district`, `mandal`, `crop_damaged`, `consent_given`). Saving (`PUT`) requires `consent_given: true` and rejects Aadhaar/PAN/bank ID fields.

## `POST /api/schemes/{scheme_id}/eligibility`
Evaluates deterministic Python eligibility rules (`met`, `unmet`, `unknown`) and overall status (`Likely eligible`, `More information needed`, `Not eligible`).

## `GET /api/schemes/{scheme_id}/checklist` & `GET /api/checklist`
Returns a personalised, de-duplicated document checklist in JSON or downloadable plain text (`?format=txt`).

---

## `POST /api/plans`, `GET /api/plans/{plan_id}`, `GET /api/plans/{plan_id}/pdf`
Generates and persists a unified Action Plan (schemes, deterministic eligibility, de-duplicated documents, applicable local permissions/NOCs, ordered steps) and renders a shaped multilingual PDF (`en`, `te`, `hi`) using `fpdf2` + `uharfbuzz` + Noto fonts.

## `POST /api/feedback`
Submits citizen feedback or escalation requests (rejecting Aadhaar/PAN patterns).

## `POST /api/admin/login`
Authenticates admin credentials against bcrypt hashes and returns an expiring Bearer JWT (rate-limited by `RATE_LIMIT_LOGIN`).

## Protected Admin Endpoints (`Authorization: Bearer <token>`)
- `GET|POST /api/admin/schemes`, `PUT|DELETE /api/admin/schemes/{scheme_id}`
- `GET|POST /api/admin/permissions`, `PUT|DELETE /api/admin/permissions/{permission_id}`
- `GET /api/admin/feedback`, `PATCH /api/admin/feedback/{feedback_id}`


### Admin Setup & Password Reset Endpoints
All responses below include `Cache-Control: no-store`.

- `GET /api/admin/setup-status` → `{"needs_setup": true|false}`
- `POST /api/admin/setup` (`201 Created`, rate-limited)
  Request: `{"username": "firstadmin", "email": "admin@example.gov.in", "password": "...", "setup_key": "..."}`
  Creates the first admin account inside a single transaction (`409` if any admin already exists; `403` if `ADMIN_SETUP_KEY` is missing in production or invalid). Returns `AdminTokenResponse`.
- `POST /api/admin/password/forgot` (`200 OK`, rate-limited `5/hour` per IP, `3/hour` per email)
  Request: `{"email": "admin@example.gov.in"}`
  Validates email format (`422` if invalid). When `RESET_REVEAL_EMAIL_MATCH=true` (dev/demo default): returns `404 {"detail": "Email not matched"}` if no admin matches, or `200 {"message": "A reset link has been sent to your email.", "masked_email": "ad***@example.gov.in"}` (plus `"delivery": "console"` in development when SMTP is unset); returns `502` if SMTP delivery fails. When `RESET_REVEAL_EMAIL_MATCH=false` (recommended for production): returns the generic non-revealing `200` message for both known and unknown emails.
- `GET /api/admin/account` (Bearer JWT required) → `{"username": "...", "email": "..."}`
- `POST /api/admin/account/email` (Bearer JWT required) → verifies `current_password`, normalizes & validates `new_email`, and updates the signed-in admin's saved email.
- `POST /api/admin/password/reset` (`200 OK`, rate-limited `10/hour`)
  Request: `{"token": "...", "new_password": "..."}`
  Enforces password policy (`>=10` chars, letter, digit), verifies SHA-256 hash / 15-min expiry / single-use, updates `password_changed_at` (revoking older JWTs), and returns `{"message": "Your password has been updated. You can now sign in."}`.
