from typing import Any

from app.agents.state import AgentState
from app.schemas.scheme import Scheme
from app.services.eligibility import evaluate_scheme_eligibility
from app.services.scheme_loader import load_scheme_map


def run_eligibility_node(
    state: AgentState,
    scheme_map: dict[str, Scheme] | None = None,
) -> dict[str, Any]:
    """Run deterministic Python eligibility rules on every discovered scheme."""
    schemes_by_id = scheme_map or load_scheme_map()
    profile = dict(state.get("profile") or {})
    ranked = list(state.get("ranked_schemes") or [])

    eligibility_results: dict[str, dict[str, Any]] = {}
    enriched_ranked: list[dict[str, Any]] = []

    for item in ranked:
        scheme_id = item.get("id")
        scheme = schemes_by_id.get(scheme_id) if isinstance(scheme_id, str) else None
        updated_item = dict(item)
        if scheme is not None:
            evaluation = evaluate_scheme_eligibility(scheme, profile)
            eligibility_results[scheme.id] = evaluation.model_dump()
            updated_item["eligibility_status"] = evaluation.overall_status
            updated_item["missing_fields"] = evaluation.missing_fields
        enriched_ranked.append(updated_item)

    return {
        "ranked_schemes": enriched_ranked,
        "eligibility_results": eligibility_results,
    }
