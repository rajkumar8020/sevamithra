import hashlib
import math
import re
from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import get_settings

# Lightweight multilingual stem/concept hints used strictly by the offline
# MockHashEmbedder and lexical scorer when EMBEDDING_PROVIDER=mock.
MULTILINGUAL_CONCEPT_MAP: tuple[tuple[tuple[str, ...], tuple[str, ...]], ...] = (
    (
        ("రైతు", "किसान", "कृषि", "खेती", "వ్యవసాయ", "krishi", "kisan"),
        ("farmer", "agriculture", "farming"),
    ),
    (
        ("పంట", "फसल", "fasal"),
        ("crop", "cultivation", "fasal"),
    ),
    (
        (
            "నష్ట", "దెబ్బతి", "खराब", "नुकसान", "क्षति", "बर्बाद",
            "loss", "damage", "damaged", "failed",
        ),
        ("loss", "damage", "damaged", "relief", "failed", "bima", "fasal"),
    ),
    (
        (
            "విత్తన", "ఎరువు", "పెట్టుబడి", "बीज", "खाद", "निवेश",
            "seed", "seeds", "soil",
        ),
        ("input", "seasonal", "seeds", "cultivation", "sinchayee", "fertilizer", "soil"),
    ),
    (
        ("ఆదాయ", "చిన్న", "సన్నకారు", "आय", "अनुदान", "छोटे", "samman", "nidhi"),
        ("income", "grant", "small", "marginal", "samman", "nidhi"),
    ),
    (
        ("sinchayee", "irrigation", "నీటిపారుదల", "सिंचाई"),
        ("irrigation", "sinchayee", "water"),
    ),
    (
        ("matsya", "fisheries", "fish", "మత్స్య", "मत्स्य"),
        ("fisheries", "matsya", "aquaculture"),
    ),
    (
        ("bima", "insurance", "బీమా", "बीमा"),
        ("bima", "insurance", "suraksha"),
    ),
    (
        ("విద్యార్థి", "కళాశాల", "చదువు", "छात्र", "कॉलेज", "पढ़ाई", "शिक्षा"),
        ("student", "education", "institution", "scholarship"),
    ),
    (
        (
            "స్కాలర్", "ఉపకార", "ఫీజు", "छात्रवृत्ति", "शुल्क", "फीस",
            "scholarship", "fellowship",
        ),
        ("scholarship", "tuition", "merit", "post", "matric", "fellowship"),
    ),
    (
        (
            "మెరిట్", "డిగ్రీ", "ఇంజనీరింగ్", "योग्यता", "मेधावी", "स्नातक",
            "sector", "inspire", "merit",
        ),
        ("merit", "higher", "undergraduate", "central", "sector", "inspire"),
    ),
    (
        (
            "ఉద్యోగ", "నైపుణ్య", "ఉపాధి", "रोजगार", "कौशल", "नौकरी", "प्रशिक्षण",
            "kaushal", "kaushalya", "vishwakarma",
        ),
        (
            "skill", "training", "employment", "livelihood",
            "kaushal", "internship", "apprenticeship",
        ),
    ),
    (
        ("మహిళ", "స్త్రీ", "महिला", "नारी", "औरत", "mahila", "didi", "woman", "women"),
        ("women", "female", "woman"),
    ),
    (
        (
            "స్వయం", "ఉపాధి", "వ్యాపార", "రుణ", "उद्यम", "स्वयं", "व्यापार", "ऋण",
            "mudra", "svanidhi", "lakhpati",
        ),
        (
            "self", "help", "enterprise", "loan", "subsidy",
            "business", "mudra", "lakhpati", "startup",
        ),
    ),
    (
        (
            "గర్భిణి", "మాతృ", "పోషణ", "ప్రసూతి", "గర్భవతి",
            "गर्भवती", "मातृत्व", "पोषण", "matru", "janani", "poshan",
        ),
        (
            "maternal", "maternity", "nutrition", "pregnant",
            "health", "matru", "janani", "poshan",
        ),
    ),
    (
        (
            "ఆరోగ్య", "ఆసుపత్రి", "వైద్య", "మందు",
            "स्वास्थ्य", "अस्पताल", "चिकित्सा", "दवा",
            "ayushman", "janaushadhi", "swasthya", "nikshay",
        ),
        ("health", "hospital", "medical", "medicine", "ayushman", "treatment"),
    ),
    (
        (
            "ఇల్లు", "గృహ", "నీరు", "విద్యుత్", "పారిశుధ్య",
            "आवास", "घर", "पानी", "बिजली", "सोलर", "स्वच्छ",
            "awas", "swachh", "jal", "bijli", "surya", "saubhagya", "sadak",
        ),
        ("housing", "house", "water", "sanitation", "electricity", "solar", "awas", "road"),
    ),
    (
        (
            "వృద్ధ", "సీనియర్", "పెన్షన్", "పింఛన్", "ముసలి",
            "वरिष्ठ", "वृद्ध", "पेंशन", "बुजुर्ग", "maandhan",
        ),
        ("senior", "citizen", "pension", "old", "age", "social", "security", "elderly"),
    ),
    (
        ("annapurna", "anna", "nfsa", "garib"),
        ("food", "grain", "ration", "security", "senior"),
    ),
    (
        ("తెలంగాణ", "तेलंगाना"),
        ("telangana", "state"),
    ),
    (
        ("కేంద్ర", "केंद्र", "राष्ट्रीय"),
        ("central", "national"),
    ),
)


def extract_multilingual_tokens(text: str) -> list[str]:
    """Tokenize text and append canonical English concepts for TE/HI stems."""
    lowered = text.lower()
    tokens = re.findall(r"[\w\u0900-\u097f\u0c00-\u0c7f]+", lowered)
    token_set = set(tokens)
    expanded = list(tokens)
    for triggers, english_terms in MULTILINGUAL_CONCEPT_MAP:
        if any(
            (trigger in token_set) if trigger.isascii() else (trigger in lowered)
            for trigger in triggers
        ):
            expanded.extend(english_terms)
    return expanded


def format_passage(text: str) -> str:
    """Apply the E5 passage prefix if not already present."""
    stripped = text.strip()
    if stripped.startswith("passage: "):
        return stripped
    return f"passage: {stripped}"


def format_query(text: str) -> str:
    """Apply the E5 query prefix if not already present."""
    stripped = text.strip()
    if stripped.startswith("query: "):
        return stripped
    return f"query: {stripped}"


class BaseEmbedder(ABC):
    """Abstract embedder that enforces E5 passage/query prefixes."""

    @abstractmethod
    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        """Embed a batch of scheme passage texts."""

    @abstractmethod
    def embed_query(self, text: str) -> list[float]:
        """Embed a single citizen query."""


class MockHashEmbedder(BaseEmbedder):
    """Deterministic offline L2-normalized embedder for mock/CI runs."""

    def __init__(self, dim: int = 128) -> None:
        self.dim = dim

    def _encode_single(self, prefixed_text: str) -> list[float]:
        body = re.sub(r"^(query|passage):\s*", "", prefixed_text.lower())
        tokens = extract_multilingual_tokens(body)
        vec = [0.0] * self.dim
        for token in tokens:
            digest = hashlib.sha256(token.encode("utf-8")).digest()
            idx = int.from_bytes(digest[:2], "big") % self.dim
            sign = 1.0 if digest[2] % 2 == 0 else -1.0
            vec[idx] += sign

        norm = math.sqrt(sum(x * x for x in vec))
        if norm == 0.0:
            vec[0] = 1.0
            return vec
        return [x / norm for x in vec]

    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        return [self._encode_single(format_passage(text)) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._encode_single(format_query(text))


class HuggingFaceE5Embedder(BaseEmbedder):
    """SentenceTransformers wrapper for intfloat/multilingual-e5-base."""

    def __init__(self, model_name: str = "intfloat/multilingual-e5-base") -> None:
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        prefixed = [format_passage(text) for text in texts]
        vectors = self.model.encode(prefixed, normalize_embeddings=True)
        return [vec.tolist() for vec in vectors]

    def embed_query(self, text: str) -> list[float]:
        prefixed = [format_query(text)]
        vectors = self.model.encode(prefixed, normalize_embeddings=True)
        return vectors[0].tolist()


@lru_cache
def get_embedder(
    provider: str | None = None,
    model_name: str | None = None,
) -> BaseEmbedder:
    """Return configured embedder (defaults to offline mock when configured)."""
    settings = get_settings()
    selected_provider = (provider or settings.embedding_provider).lower()
    selected_model = model_name or settings.embedding_model

    if selected_provider == "huggingface":
        return HuggingFaceE5Embedder(model_name=selected_model)
    return MockHashEmbedder()
