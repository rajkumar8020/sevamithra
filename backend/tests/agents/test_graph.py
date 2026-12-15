from pathlib import Path

from app.agents.graph import run_chat_graph
from app.rag.ingest import ingest_schemes


def test_minimal_graph_with_sqlite_checkpointer(tmp_path: Path, monkeypatch) -> None:
    """Full Phase 1 graph persists state in SqliteSaver and answers farmer queries."""
    chroma_dir = tmp_path / "chroma"
    checkpoint_db = tmp_path / "checkpoints.sqlite"
    ingest_schemes(chroma_dir=chroma_dir)

    monkeypatch.setenv("CHROMA_DIR", str(chroma_dir))
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        result = run_chat_graph(
            session_id="test-session-1",
            user_message="I am a farmer and my crop failed",
            checkpoint_db_path=checkpoint_db,
        )
    finally:
        get_settings.cache_clear()

    assert checkpoint_db.exists()
    assert result["category"] == "agriculture"
    assert result["language"] == "en"
    assert len(result["ranked_schemes"]) >= 1
    assert result["ranked_schemes"][0]["id"] == "sample-farmer-crop-loss-relief"
    assert "SAMPLE Farmer Crop Loss Relief Scheme" in result["reply"]
