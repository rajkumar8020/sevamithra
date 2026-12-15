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

## Planned Endpoints (Phases 2–3)
- `PUT|DELETE /api/profile/{session_id}`
- `POST /api/schemes/{id}/eligibility`
- `GET /api/schemes/{id}/checklist`
- `POST /api/plans`
- `GET /api/plans/{id}/pdf`
- `POST /api/feedback`
- `POST /api/admin/login`
- `GET|POST|PUT|DELETE /api/admin/schemes` & `/api/admin/permissions`
- `GET|PATCH /api/admin/feedback`
