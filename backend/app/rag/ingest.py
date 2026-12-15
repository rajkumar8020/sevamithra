import logging
from pathlib import Path

from app.rag.chroma_store import SchemeVectorStore
from app.services.scheme_loader import DEFAULT_SCHEMES_DIR, load_schemes

logger = logging.getLogger(__name__)


def ingest_schemes(
    schemes_dir: Path = DEFAULT_SCHEMES_DIR,
    chroma_dir: str | Path | None = None,
) -> int:
    """Load validated schemes from disk and upsert them into Chroma."""
    schemes = load_schemes(schemes_dir)
    store = SchemeVectorStore(chroma_dir=chroma_dir)
    count = store.upsert_schemes(schemes)
    logger.info("Ingested %d schemes into Chroma", count)
    return count


def ensure_ingested(
    schemes_dir: Path = DEFAULT_SCHEMES_DIR,
    chroma_dir: str | Path | None = None,
) -> SchemeVectorStore:
    """Return a SchemeVectorStore guaranteed to have indexed schemes if empty."""
    store = SchemeVectorStore(chroma_dir=chroma_dir)
    if store.count() == 0:
        schemes = load_schemes(schemes_dir)
        store.upsert_schemes(schemes)
    return store


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    total = ingest_schemes()
    print(f"Ingested {total} scheme(s) into Chroma.")
