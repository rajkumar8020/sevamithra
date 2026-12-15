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
    if any(word in lowered for word in ("farmer", "crop", "farm", "agriculture")):
        category = "agriculture"
    elif any(word in lowered for word in ("student", "scholarship", "college")):
        category = "education"
    elif any(word in lowered for word in ("woman", "women", "maternity")):
        category = "women"
    elif any(word in lowered for word in ("senior", "pension", "elderly")):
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
