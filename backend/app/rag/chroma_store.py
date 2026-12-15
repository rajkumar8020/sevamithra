import re
from dataclasses import dataclass
from pathlib import Path

import chromadb

from app.core.config import get_settings
from app.rag.embeddings import BaseEmbedder, get_embedder
from app.schemas.scheme import Scheme

COLLECTION_NAME = "sevamitra_schemes"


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


def _tokenize(text: str) -> set[str]:
    return set(re.findall(r"[\w\u0900-\u097f\u0c00-\u0c7f]+", text.lower()))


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
        else:
            Path(target_dir).mkdir(parents=True, exist_ok=True)
            self.client = chromadb.PersistentClient(path=target_dir)

        self.collection = self.client.get_or_create_collection(
            name=COLLECTION_NAME,
            metadata={"hnsw:space": "cosine"},
        )

    def count(self) -> int:
        """Return number of indexed scheme vectors."""
        return self.collection.count()

    def upsert_schemes(self, schemes: list[Scheme]) -> int:
        """Upsert validated Scheme records into Chroma."""
        if not schemes:
            return 0

        ids = [scheme.id for scheme in schemes]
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

        ranked: list[RetrievedScheme] = []
        for scheme_id, doc, meta, dist in zip(ids, docs, metas, distances, strict=True):
            # Chroma cosine distance is in [0, 2]; convert to [0, 1] similarity.
            vector_sim = max(0.0, min(1.0, 1.0 - (dist / 2.0)))
            doc_tokens = _tokenize(doc)
            overlap = len(query_tokens & doc_tokens)
            lexical_bonus = min(0.25, overlap * 0.05)
            category_bonus = 0.25 if category and meta.get("category") == category else 0.0

            combined = round(min(1.0, vector_sim * 0.6 + lexical_bonus + category_bonus), 4)
            reason_parts = []
            if category and meta.get("category") == category:
                reason_parts.append(f"Matches {category} category")
            if overlap > 0:
                matched_terms = sorted(query_tokens & doc_tokens)[:3]
                reason_parts.append(f"Relevant keywords: {', '.join(matched_terms)}")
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
