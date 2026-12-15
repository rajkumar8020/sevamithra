from typing import Any

from app.agents.state import AgentState
from app.schemas.scheme import Scheme
from app.services.documents import build_document_checklist
from app.services.scheme_loader import load_scheme_map


def run_document_node(
    state: AgentState,
    scheme_map: dict[str, Scheme] | None = None,
) -> dict[str, Any]:
    """Compute a de-duplicated, personalised document checklist for matched schemes."""
    schemes_by_id = scheme_map or load_scheme_map()
    profile = dict(state.get("profile") or {})
    ranked = state.get("ranked_schemes") or []

    matched_schemes: list[Scheme] = []
    for item in ranked:
        scheme_id = item.get("id")
        if isinstance(scheme_id, str) and scheme_id in schemes_by_id:
            matched_schemes.append(schemes_by_id[scheme_id])

    checklist = build_document_checklist(matched_schemes, profile=profile)
    return {
        "document_checklist": [doc.model_dump() for doc in checklist.items],
    }
