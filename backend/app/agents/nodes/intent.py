from app.agents.llm import LLMClient
from app.agents.prompts.templates import INTENT_SYSTEM_PROMPT, build_intent_user_prompt
from app.agents.state import AgentState, IntentOutput, SupportedLanguage


def fallback_intent(user_message: str, preferred_language: str | None = None) -> IntentOutput:
    """Deterministic fallback intent when the LLM times out or returns invalid JSON."""
    lang: SupportedLanguage = (
        preferred_language if preferred_language in ("en", "te", "hi") else "en"
    )
    lowered = user_message.lower()
    category = "general"
    if any(
        w in lowered
        for w in (
            "farmer", "crop", "farm", "agriculture",
            "kisan", "fasal", "irrigation", "livestock", "fisheries",
        )
    ):
        category = "agriculture"
    elif any(
        w in lowered
        for w in ("student", "scholarship", "college", "fellowship", "matric")
    ):
        category = "education"
    elif any(
        w in lowered
        for w in (
            "skill", "employment", "job", "apprenticeship", "internship",
            "career", "vishwakarma", "mgnrega", "kaushal", "livelihood",
        )
    ):
        category = "employment"
    elif any(
        w in lowered
        for w in (
            "woman", "women", "maternity", "pregnant", "girl",
            "ujjwala", "sukanya", "anganwadi", "lakhpati",
        )
    ):
        category = "women"
    elif any(
        w in lowered
        for w in (
            "health", "hospital", "medical", "ayushman", "medicine",
            "dialysis", "telemedicine", "janani", "nutrition", "poshan",
        )
    ):
        category = "health"
    elif any(
        w in lowered
        for w in (
            "housing", "awas", "sanitation", "swachh", "water", "jal jeevan",
            "solar", "electricity", "bijli", "saubhagya", "road", "sadak",
            "amrut", "smart city",
        )
    ):
        category = "housing"
    elif any(
        w in lowered
        for w in (
            "loan", "mudra", "startup", "stand-up", "enterprise", "business",
            "bank", "jan dhan", "insurance", "bima", "svanidhi",
        )
    ):
        category = "finance"
    elif any(
        w in lowered
        for w in (
            "senior", "pension", "elderly", "old age", "widow",
            "disability", "annapurna", "ration", "anna",
        )
    ):
        category = "senior_citizens"
    return IntentOutput(
        need=user_message.strip()[:200] or "scheme discovery",
        category=category,
        language=lang,
    )


def run_intent_node(state: AgentState, llm_client: LLMClient | None = None) -> dict:
    """Extract citizen need, target category, and language from the query."""
    client = llm_client or LLMClient()
    user_message = state.get("user_message", "")
    preferred = state.get("preferred_language")

    fallback = fallback_intent(user_message, preferred_language=preferred)
    parsed = client.generate_structured(
        system_prompt=INTENT_SYSTEM_PROMPT,
        user_prompt=build_intent_user_prompt(user_message),
        schema=IntentOutput,
        fallback=fallback,
    )

    chosen_language = (
        preferred if preferred in ("en", "te", "hi") else parsed.language
    )
    return {
        "need": parsed.need,
        "category": parsed.category,
        "language": chosen_language,
    }
