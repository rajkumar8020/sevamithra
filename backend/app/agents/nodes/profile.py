from typing import Any

from langgraph.types import interrupt

from app.agents.llm import LLMClient
from app.agents.prompts.templates import PROFILE_SYSTEM_PROMPT, build_intent_user_prompt
from app.agents.state import AgentState, ProfileExtractionOutput

REQUIRED_FIELDS_BY_CATEGORY: dict[str, list[str]] = {
    "agriculture": ["occupation", "age", "state"],
    "education": ["occupation", "age", "state", "income_band"],
    "employment": ["age", "state"],
    "women": ["gender", "age", "state"],
    "health": ["age", "state"],
    "housing": ["age", "state"],
    "finance": ["age", "state"],
    "senior_citizens": ["age", "state", "income_band"],
    "general": ["age", "state"],
}


def compute_missing_fields(category: str, profile: dict[str, Any]) -> list[str]:
    """Return only the required fields missing for the citizen's target category."""
    required = REQUIRED_FIELDS_BY_CATEGORY.get(category, REQUIRED_FIELDS_BY_CATEGORY["general"])
    missing: list[str] = []
    for field in required:
        val = profile.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
    return missing


def run_profile_node(
    state: AgentState,
    llm_client: LLMClient | None = None,
) -> dict[str, Any]:
    """Merge extracted profile cues with stored form profile; interrupt if requested."""
    client = llm_client or LLMClient()
    user_message = state.get("user_message", "")
    existing_profile = dict(state.get("profile") or {})

    extracted = client.generate_structured(
        system_prompt=PROFILE_SYSTEM_PROMPT,
        user_prompt=build_intent_user_prompt(user_message),
        schema=ProfileExtractionOutput,
        fallback=ProfileExtractionOutput(),
    )

    merged: dict[str, Any] = {}
    for key, val in extracted.model_dump(exclude_none=True).items():
        merged[key] = val
    for key, val in existing_profile.items():
        if val is not None and not (isinstance(val, str) and not val.strip()):
            merged[key] = val

    category = state.get("category", "general")
    missing = compute_missing_fields(category, merged)

    if state.get("interactive_interrupt") and missing:
        resume_payload = interrupt(
            {
                "missing_fields": missing,
                "question": f"Please provide: {', '.join(missing)}",
            }
        )
        if isinstance(resume_payload, dict):
            for key, val in resume_payload.items():
                if val is not None and not (isinstance(val, str) and not val.strip()):
                    merged[key] = val
            missing = compute_missing_fields(category, merged)

    return {
        "profile": merged,
        "missing_fields": missing,
    }
