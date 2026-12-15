import hashlib
import math
import re
from abc import ABC, abstractmethod
from functools import lru_cache

from app.core.config import get_settings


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
        # Strip the E5 prefix only after verifying it was applied so query and
        # passage representations live in the same token-hash space offline.
        body = re.sub(r"^(query|passage):\s*", "", prefixed_text.lower())
        tokens = re.findall(r"[\w\u0900-\u097f\u0c00-\u0c7f]+", body)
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
