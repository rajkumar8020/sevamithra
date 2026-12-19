from pathlib import Path

from app.rag.embeddings import MockHashEmbedder, format_passage, format_query
from app.rag.ingest import ensure_ingested, ingest_schemes


def test_e5_prefix_helpers() -> None:
    """E5 prefixes must be applied idempotently for passages and queries."""
    assert format_passage("Farmer support") == "passage: Farmer support"
    assert format_passage("passage: Farmer support") == "passage: Farmer support"
    assert format_query("crop failed") == "query: crop failed"
    assert format_query("query: crop failed") == "query: crop failed"


def test_mock_embedder_produces_normalized_vectors() -> None:
    """MockHashEmbedder returns unit-length deterministic vectors."""
    embedder = MockHashEmbedder(dim=64)
    vec1 = embedder.embed_query("farmer crop loss")
    vec2 = embedder.embed_query("farmer crop loss")
    assert len(vec1) == 64
    assert vec1 == vec2
    norm_sq = sum(x * x for x in vec1)
    assert abs(norm_sq - 1.0) < 1e-6


def test_ingest_and_retrieve_farmer_crop_loss(tmp_path: Path) -> None:
    """Ingesting the 100 schemes ranks Fasal Bima for a farmer crop failure query."""
    chroma_path = tmp_path / "chroma"
    ingested_count = ingest_schemes(chroma_dir=chroma_path)
    assert ingested_count == 100

    # Re-running ingestion should be idempotent.
    store = ensure_ingested(chroma_dir=chroma_path)
    assert store.count() == 100

    hits = store.search(
        query="I am a farmer and my crop failed",
        category="agriculture",
        top_k=3,
    )
    assert len(hits) == 3
    assert hits[0].scheme_id == "pradhan-mantri-fasal-bima-yojana"
    assert hits[0].score > 0.5


def test_search_specific_scheme_and_empty_when_not_found(tmp_path: Path) -> None:
    """Exact scheme query ranks #1; unknown query returns no fallback schemes."""
    chroma_path = tmp_path / "chroma_strict"
    ingest_schemes(chroma_dir=chroma_path)
    store = ensure_ingested(chroma_dir=chroma_path)

    soil_hits = store.search(query="Soil Health Card Scheme", top_k=5)
    assert len(soil_hits) >= 1
    assert soil_hits[0].scheme_id == "soil-health-card-scheme"

    none_hits = store.search(query="quantum spaceship fuel license", top_k=5)
    assert none_hits == []
