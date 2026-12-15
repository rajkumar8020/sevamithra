from app.agents.llm import LLMClient
from app.agents.prompts.templates import (
    EXPLANATION_SYSTEM_PROMPT,
    build_explanation_user_prompt,
)
from app.agents.state import AgentState, ExplanationOutput, RankedSchemeItem


def build_fallback_explanation(
    language: str,
    schemes: list[RankedSchemeItem],
) -> str:
    """Deterministic template explanation used when KB has no matches or LLM fails."""
    if not schemes:
        if language == "te":
            return "ప్రస్తుతం మీ అవసరానికి సరిపోయే పథకాలు జ్ఞాన భాండాగారంలో కనుగొనబడలేదు."
        if language == "hi":
            return "वर्तमान ज्ञान आधार में आपकी आवश्यकता से मेल खाने वाली कोई योजना नहीं मिली।"
        return "No matching schemes were found in our knowledge base for your request."

    names = ", ".join(item.name for item in schemes[:3])
    if language == "te":
        return f"సలహా మాత్రమే: సరిపోయే పథకాలు: {names}."
    if language == "hi":
        return f"केवल सलाह: उपयुक्त योजनाएँ: {names}."
    return f"Advisory only: Matching schemes found include {names}."


def run_explanation_node(
    state: AgentState,
    llm_client: LLMClient | None = None,
) -> dict:
    """Generate a plain-language advisory reply in the chosen language."""
    client = llm_client or LLMClient()
    language = state.get("language", "en")
    user_message = state.get("user_message", "")
    schemes = [RankedSchemeItem.model_validate(item) for item in state.get("ranked_schemes", [])]

    fallback_text = build_fallback_explanation(language, schemes)
    if not schemes:
        output = ExplanationOutput(reply=fallback_text)
        return {"reply": output.reply}

    reply = client.generate_text(
        system_prompt=EXPLANATION_SYSTEM_PROMPT,
        user_prompt=build_explanation_user_prompt(user_message, language, schemes),
        fallback_text=fallback_text,
    )
    output = ExplanationOutput(reply=reply)
    return {"reply": output.reply}
