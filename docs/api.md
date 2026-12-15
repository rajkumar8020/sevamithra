# API Reference — SevaMitra AI

Base URL (local dev): `http://127.0.0.1:8000`

## Phase 0 Endpoints

### `GET /health`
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

## Planned Endpoints (Phases 1–3)
- `POST /api/chat`
- `PUT|DELETE /api/profile/{session_id}`
- `GET /api/schemes`
- `GET /api/schemes/{id}`
- `POST /api/schemes/{id}/eligibility`
- `GET /api/schemes/{id}/checklist`
- `POST /api/plans`
- `GET /api/plans/{id}/pdf`
- `POST /api/feedback`
- `POST /api/admin/login`
- `GET|POST|PUT|DELETE /api/admin/schemes` & `/api/admin/permissions`
- `GET|PATCH /api/admin/feedback`
