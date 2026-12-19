import json
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FuturesTimeoutError
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from app.core.config import get_settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


def wrap_untrusted_data(tag: str, text: str) -> str:
    """Wrap untrusted user or document text in explicit XML-like data boundaries."""
    cleaned = text.replace(f"</{tag}>", f"</{tag}_escaped>")
    return f"<{tag}>\n{cleaned}\n</{tag}>"


class LLMClient:
    """Provider-agnostic LLM wrapper with mock support, timeout, retry, and fallback."""

    def __init__(
        self,
        provider: str | None = None,
        model: str | None = None,
        timeout_seconds: int | None = None,
    ) -> None:
        settings = get_settings()
        self.provider = (provider or settings.llm_provider).lower()
        self.model = model or settings.llm_model
        self.timeout_seconds = timeout_seconds or settings.llm_timeout_seconds

    def _invoke_with_timeout(self, system_prompt: str, user_prompt: str) -> str:
        """Invoke the configured provider enforcing timeout_seconds."""
        if self.provider == "mock":
            return self._mock_complete(system_prompt, user_prompt)

        def _call() -> str:
            if self.provider == "openai":
                from langchain_core.messages import HumanMessage, SystemMessage
                from langchain_openai import ChatOpenAI

                llm = ChatOpenAI(model=self.model, temperature=0)
                response = llm.invoke(
                    [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
                )
                return str(response.content)
            if self.provider == "gemini":
                from langchain_core.messages import HumanMessage, SystemMessage
                from langchain_google_genai import ChatGoogleGenerativeAI

                llm = ChatGoogleGenerativeAI(model=self.model, temperature=0)
                response = llm.invoke(
                    [SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)]
                )
                return str(response.content)
            raise ValueError(f"Unsupported LLM_PROVIDER: {self.provider}")

        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(_call)
            try:
                return future.result(timeout=self.timeout_seconds)
            except FuturesTimeoutError as exc:
                raise TimeoutError(
                    f"LLM call timed out after {self.timeout_seconds}s"
                ) from exc

    def _mock_complete(self, system_prompt: str, user_prompt: str) -> str:
        """Deterministic offline mock responder for tests and local dev."""
        if "EXTRACT_INTENT_JSON" in system_prompt:
            match = re.search(
                r"<untrusted_user_query>\s*(.*?)\s*</untrusted_user_query>",
                user_prompt,
                re.DOTALL,
            )
            query = (match.group(1) if match else user_prompt).strip()
            lowered = query.lower()

            language = "en"
            if re.search(r"[\u0c00-\u0c7f]", query):
                language = "te"
            elif re.search(r"[\u0900-\u097f]", query):
                language = "hi"

            category = "general"
            if any(
                term in lowered
                for term in (
                    "farmer", "crop", "farm", "agriculture", "seed",
                    "kisan", "fasal", "irrigation", "livestock", "fisheries",
                    "రైతు", "పంట", "వ్యవసాయ", "విత్తన",
                    "किसान", "फसल", "कृषि", "खेती", "बीज",
                )
            ):
                category = "agriculture"
            elif any(
                term in lowered
                for term in (
                    "student", "scholarship", "college", "study",
                    "merit", "tuition", "fellowship", "matric",
                    "విద్యార్థి", "స్కాలర్", "కళాశాల", "ఉపకార",
                    "छात्र", "छात्रवृत्ति", "कॉलेज", "शिक्षा",
                )
            ):
                category = "education"
            elif any(
                term in lowered
                for term in (
                    "skill", "employment", "job", "apprenticeship", "internship",
                    "career", "vishwakarma", "mgnrega", "kaushal", "livelihood",
                    "ఉద్యోగ", "నైపుణ్య", "ఉపాధి",
                    "रोजगार", "कौशल", "नौकरी", "प्रशिक्षण",
                )
            ):
                category = "employment"
            elif any(
                term in lowered
                for term in (
                    "woman", "women", "maternity", "pregnant", "shg",
                    "girl", "ujjwala", "sukanya", "anganwadi", "lakhpati",
                    "మహిళ", "స్త్రీ", "గర్భిణి", "మాతృ",
                    "महिला", "गर्भवती", "मातृत्व",
                )
            ):
                category = "women"
            elif any(
                term in lowered
                for term in (
                    "health", "hospital", "medical", "ayushman", "medicine",
                    "dialysis", "telemedicine", "janani", "poshan", "nutrition",
                    "ఆరోగ్య", "ఆసుపత్రి", "వైద్య", "పోషణ",
                    "स्वास्थ्य", "अस्पताल", "चिकित्सा", "पोषण",
                )
            ):
                category = "health"
            elif any(
                term in lowered
                for term in (
                    "housing", "awas", "sanitation", "swachh", "jal jeevan",
                    "drinking water", "solar", "electricity", "bijli",
                    "saubhagya", "sadak",
                    "ఇల్లు", "గృహ", "నీరు", "విద్యుత్",
                    "आवास", "घर", "पानी", "बिजली", "सोलर", "स्वच्छ",
                )
            ):
                category = "housing"
            elif any(
                term in lowered
                for term in (
                    "loan", "mudra", "startup", "stand-up", "enterprise",
                    "business", "jan dhan", "svanidhi", "suraksha bima",
                    "jeevan jyoti",
                    "వ్యాపార", "రుణ", "బ్యాంక్",
                    "व्यापार", "ऋण", "बैंक", "उद्यम",
                )
            ):
                category = "finance"
            elif any(
                term in lowered
                for term in (
                    "senior", "pension", "elderly", "old age", "widow",
                    "disability", "annapurna", "ration", "food security",
                    "వృద్ధ", "సీనియర్", "పెన్షన్", "పింఛన్",
                    "वरिष्ठ", "वृद्ध", "पेंशन", "बुजुर्ग",
                )
            ):
                category = "senior_citizens"

            return json.dumps(
                {
                    "need": query[:200] or "scheme discovery",
                    "category": category,
                    "language": language,
                }
            )

        if "EXTRACT_PROFILE_JSON" in system_prompt:
            match = re.search(
                r"<untrusted_user_query>\s*(.*?)\s*</untrusted_user_query>",
                user_prompt,
                re.DOTALL,
            )
            query = (match.group(1) if match else user_prompt).strip()
            lowered = query.lower()
            extracted: dict[str, Any] = {}

            if any(w in lowered for w in ("farmer", "crop", "farm", "రైతు", "किसान")):
                extracted["occupation"] = "farmer"
            elif any(w in lowered for w in ("student", "scholarship", "college", "విద్యార్థి", "छात्र")):
                extracted["occupation"] = "student"

            crop_terms = ("crop failed", "crop loss", "crop damage", "పంట నష్టం", "फसल खराब")
            if any(w in lowered for w in crop_terms):
                extracted["crop_damaged"] = True

            if any(w in lowered for w in ("woman", "women", "female", "pregnant", "మహిళ", "महिला")):
                extracted["gender"] = "female"

            if "telangana" in lowered or "తెలంగాణ" in query or "तेलंगाना" in query:
                extracted["state"] = "Telangana"

            age_match = re.search(r"\b(\d{2})\s*(?:years?|yrs?)\b", lowered)
            if age_match:
                extracted["age"] = int(age_match.group(1))

            return json.dumps(extracted)

        # Explanation mock response: echo grounded top scheme names from untrusted data block.
        lang_match = re.search(r"TARGET_LANGUAGE:\s*(en|te|hi)", user_prompt)
        lang = lang_match.group(1) if lang_match else "en"
        names = re.findall(r"NAME:\s*(.+)", user_prompt)
        if not names:
            if lang == "te":
                return "ప్రస్తుతం మీ అవసరానికి సరిపోయే నమూనా పథకాలు డేటాబేస్‌లో కనుగొనబడలేదు."
            if lang == "hi":
                return "वर्तमान ज्ञान आधार में आपकी आवश्यकता के लिए कोई उपयुक्त नमूना योजना नहीं मिली।"
            return "No matching sample schemes were found in the knowledge base for your query."

        joined = ", ".join(names[:3])
        if lang == "te":
            return (
                f"సలహా మాత్రమే: మీ వివరాల ఆధారంగా సరిపోయే నమూనా పథకాలు: {joined}. "
                "దయచేసి ప్రతి పథకం యొక్క మూల లింక్ మరియు అర్హత వివరాలను పరిశీలించండి."
            )
        if lang == "hi":
            return (
                f"केवल सलाह: आपकी आवश्यकता के आधार पर उपयुक्त नमूना योजनाएँ: {joined}. "
                "कृपया प्रत्येक योजना के स्रोत लिंक और पात्रता विवरण की जाँच करें।"
            )
        return (
            f"Advisory summary: Based on your need, top matching sample schemes include {joined}. "
            "Please review each scheme's source link and verification date below."
        )

    def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        schema: type[T],
        fallback: T,
    ) -> T:
        """Call the LLM and parse JSON into schema, retrying once then falling back."""
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                raw_text = self._invoke_with_timeout(system_prompt, user_prompt)
                cleaned = raw_text.strip()
                if cleaned.startswith("```"):
                    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", cleaned, flags=re.DOTALL)
                data: Any = json.loads(cleaned)
                return schema.model_validate(data)
            except (TimeoutError, json.JSONDecodeError, ValidationError, ValueError) as exc:
                last_error = exc
                logger.warning("Structured LLM attempt %d failed: %s", attempt + 1, exc)

        logger.warning(
            "Falling back to deterministic structured output after error: %s",
            last_error,
        )
        return fallback

    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        fallback_text: str,
    ) -> str:
        """Call the LLM for plain text, retrying once on failure then returning fallback."""
        last_error: Exception | None = None
        for attempt in range(2):
            try:
                raw_text = self._invoke_with_timeout(system_prompt, user_prompt).strip()
                if raw_text:
                    return raw_text
                raise ValueError("Empty LLM response")
            except (TimeoutError, ValueError, RuntimeError) as exc:
                last_error = exc
                logger.warning("Text LLM attempt %d failed: %s", attempt + 1, exc)

        logger.warning("Falling back to template text after error: %s", last_error)
        return fallback_text
