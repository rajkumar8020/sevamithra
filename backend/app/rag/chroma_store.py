import threading
from dataclasses import dataclass
from pathlib import Path

import chromadb

from app.core.config import get_settings
from app.rag.embeddings import BaseEmbedder, extract_multilingual_tokens, get_embedder
from app.schemas.scheme import Scheme

COLLECTION_NAME = "sevamitra_schemes"
_CHROMA_CLIENT_LOCK = threading.Lock()


@dataclass(frozen=True)
class RetrievedScheme:
    """Ranked retrieval hit returned from Chroma + lexical/category scoring."""

    scheme_id: str
    score: float
    reason: str


def build_scheme_passage(scheme: Scheme) -> str:
    """Build plain-text passage representation of a validated Scheme record."""
    eligibility_text = "; ".join(rule.label for rule in scheme.eligibility)
    documents_text = ", ".join(scheme.documents)
    return (
        f"{scheme.name}. Level: {scheme.level}. Category: {scheme.category}. "
        f"Benefit: {scheme.benefit}. Eligibility: {eligibility_text}. "
        f"Documents: {documents_text}."
    )


_STOP_WORDS = frozenset(
    {
        "i",
        "am",
        "a",
        "an",
        "the",
        "is",
        "are",
        "was",
        "were",
        "for",
        "and",
        "or",
        "to",
        "in",
        "of",
        "on",
        "at",
        "by",
        "from",
        "with",
        "about",
        "as",
        "my",
        "me",
        "we",
        "our",
        "you",
        "your",
        "this",
        "that",
        "want",
        "need",
        "needs",
        "looking",
        "find",
        "search",
        "show",
        "give",
        "get",
        "please",
        "help",
        "scheme",
        "schemes",
        "sample",
        "level",
        "benefit",
        "eligibility",
        "documents",
    }
)


def _tokenize(text: str) -> set[str]:
    return set(extract_multilingual_tokens(text)) - _STOP_WORDS


class SchemeVectorStore:
    """Chroma vector store wrapper for scheme ingestion and ranked discovery."""

    def __init__(
        self,
        chroma_dir: str | Path | None = None,
        embedder: BaseEmbedder | None = None,
    ) -> None:
        settings = get_settings()
        target_dir = str(chroma_dir if chroma_dir is not None else settings.chroma_dir)
        self.embedder = embedder or get_embedder()

        if target_dir == ":memory:":
            self.client = chromadb.EphemeralClient()
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        else:
            Path(target_dir).mkdir(parents=True, exist_ok=True)
            with _CHROMA_CLIENT_LOCK:
                self.client = chromadb.PersistentClient(path=target_dir)
                self.collection = self.client.get_or_create_collection(
                    name=COLLECTION_NAME,
                    metadata={"hnsw:space": "cosine"},
                )

    def count(self) -> int:
        """Return number of indexed scheme vectors."""
        return self.collection.count()

    def upsert_schemes(self, schemes: list[Scheme]) -> int:
        """Upsert validated Scheme records into Chroma and prune removed IDs."""
        if not schemes:
            return 0

        ids = [scheme.id for scheme in schemes]
        current_id_set = set(ids)
        existing = self.collection.get(include=[])
        stale_ids = [sid for sid in existing.get("ids", []) if sid not in current_id_set]
        if stale_ids:
            self.collection.delete(ids=stale_ids)

        passages = [build_scheme_passage(scheme) for scheme in schemes]
        embeddings = self.embedder.embed_passages(passages)
        metadatas = [
            {
                "id": scheme.id,
                "name": scheme.name,
                "level": scheme.level,
                "category": scheme.category,
                "is_sample": scheme.is_sample,
                "source_url": str(scheme.source_url),
                "last_verified": scheme.last_verified.isoformat(),
            }
            for scheme in schemes
        ]

        self.collection.upsert(
            ids=ids,
            documents=passages,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(schemes)

    def search(
        self,
        query: str,
        category: str | None = None,
        top_k: int = 5,
    ) -> list[RetrievedScheme]:
        """Search Chroma and combine vector similarity with category & keyword signals."""
        total = self.count()
        if total == 0:
            return []

        query_vec = self.embedder.embed_query(query)
        n_results = min(max(top_k, 1), total)
        raw = self.collection.query(
            query_embeddings=[query_vec],
            n_results=total,
            include=["documents", "metadatas", "distances"],
        )

        ids = raw["ids"][0]
        docs = raw["documents"][0]
        metas = raw["metadatas"][0]
        distances = raw["distances"][0]
        query_tokens = _tokenize(query)
        clean_phrase = " ".join(
            t for t in extract_multilingual_tokens(query) if t not in _STOP_WORDS
        )

        ranked: list[RetrievedScheme] = []
        for scheme_id, doc, meta, dist in zip(ids, docs, metas, distances, strict=True):
            # Chroma cosine distance is in [0, 2]; convert to [0, 1] similarity.
            vector_sim = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
            doc_tokens = _tokenize(doc)
            name_text = str(meta.get("name", ""))
            name_tokens = _tokenize(name_text)

            name_hits = len(query_tokens & name_tokens)
            doc_hits = len(query_tokens & doc_tokens)
            phrase_match = bool(
                clean_phrase and len(clean_phrase) >= 4 and clean_phrase in name_text.lower()
            )

            # Strict accuracy guard: if user entered meaningful keywords and zero match
            # name/doc/phrase (and vector similarity isn't very high), skip unrelated items.
            if (
                query_tokens
                and not phrase_match
                and name_hits == 0
                and doc_hits == 0
                and vector_sim < 0.72
            ):
                continue

            denom = max(len(query_tokens), 1)
            name_coverage = name_hits / denom
            doc_coverage = doc_hits / denom
            phrase_bonus = 0.25 if phrase_match else 0.0
            category_bonus = (
                0.10
                if category
                and meta.get("category") == category
                and (doc_hits > 0 or name_hits > 0 or not query_tokens)
                else 0.0
            )

            combined = round(
                min(
                    1.0,
                    vector_sim * 0.25
                    + name_coverage * 0.45
                    + doc_coverage * 0.25
                    + phrase_bonus
                    + category_bonus,
                ),
                4,
            )

            # Drop results below a clear relevance floor or multi-term queries with zero name match.
            if combined < 0.30 or (
                len(query_tokens) >= 2 and name_hits == 0 and combined < 0.40
            ):
                continue

            reason_parts = []
            if phrase_match:
                reason_parts.append("Direct match to your search")
            if name_hits > 0 or doc_hits > 0:
                matched_terms = sorted(query_tokens & (name_tokens | doc_tokens))[:4]
                reason_parts.append(f"Matched terms: {', '.join(matched_terms)}")
            if category and meta.get("category") == category and reason_parts:
                reason_parts.append(f"Category: {category}")
            if not reason_parts:
                reason_parts.append("Semantic match to your query")

            ranked.append(
                RetrievedScheme(
                    scheme_id=scheme_id,
                    score=combined,
                    reason="; ".join(reason_parts),
                )
            )

        ranked.sort(key=lambda item: item.score, reverse=True)
        return ranked[:n_results]
