from typing import Any

from app.agents.state import AgentState

KNOWN_STATES = {
    "telangana": "Telangana",
    "ts": "Telangana",
}


def normalize_location(profile: dict[str, Any]) -> dict[str, str | None]:
    """Normalize state, district, and mandal fields deterministically."""
    raw_state = profile.get("state")
    state: str | None = None
    if isinstance(raw_state, str) and raw_state.strip():
        cleaned_state = raw_state.strip()
        state = KNOWN_STATES.get(cleaned_state.lower(), cleaned_state.title())

    raw_district = profile.get("district")
    district = (
        raw_district.strip().title()
        if isinstance(raw_district, str) and raw_district.strip()
        else None
    )

    raw_mandal = profile.get("mandal")
    mandal = (
        raw_mandal.strip().title()
        if isinstance(raw_mandal, str) and raw_mandal.strip()
        else None
    )

    return {
        "state": state,
        "district": district,
        "mandal": mandal,
    }


def run_location_node(state: AgentState) -> dict[str, Any]:
    """Normalize location attributes and sync them back into profile state."""
    profile = dict(state.get("profile") or {})
    location = normalize_location(profile)
    for key, val in location.items():
        if val is not None:
            profile[key] = val

    return {
        "location": location,
        "profile": profile,
    }
