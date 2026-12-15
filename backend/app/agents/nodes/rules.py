from typing import Any

from app.agents.state import AgentState
from app.schemas.scheme import Scheme
from app.services.permissions import find_applicable_permissions
from app.services.scheme_loader import load_scheme_map


def run_rules_node(
    state: AgentState,
    scheme_map: dict[str, Scheme] | None = None,
) -> dict[str, Any]:
    """Lookup applicable NOCs, registrations, and local permissions with sources."""
    schemes_by_id = scheme_map or load_scheme_map()
    profile = dict(state.get("profile") or {})
    ranked = state.get("ranked_schemes") or []

    matched_schemes = [
        schemes_by_id[item["id"]]
        for item in ranked
        if isinstance(item.get("id"), str) and item["id"] in schemes_by_id
    ]
    applicable = find_applicable_permissions(matched_schemes, profile=profile)
    return {
        "applicable_permissions": [perm.model_dump() for perm in applicable],
    }
