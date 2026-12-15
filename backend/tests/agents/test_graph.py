from pathlib import Path

from app.agents.graph import run_chat_graph
from app.rag.ingest import ingest_schemes


def test_minimal_graph_with_sqlite_checkpointer(tmp_path: Path, monkeypatch) -> None:
    """Full Phase 2 graph persists state in SqliteSaver and answers farmer queries."""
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
            profile={"age": 42, "state": "Telangana"},
            checkpoint_db_path=checkpoint_db,
        )
    finally:
        get_settings.cache_clear()

    assert checkpoint_db.exists()
    assert result["interrupted"] is False
    assert result["category"] == "agriculture"
    assert result["language"] == "en"
    assert len(result["ranked_schemes"]) >= 1
    top = result["ranked_schemes"][0]
    assert top["id"] == "sample-farmer-crop-loss-relief"
    assert top["eligibility_status"] == "Likely eligible"
    assert len(result["document_checklist"]) >= 1
    assert len(result["applicable_permissions"]) >= 1
    assert len(result["process_steps"]) >= 1
    assert "SAMPLE Farmer Crop Loss Relief Scheme" in result["reply"]


def test_graph_interrupt_and_resume_for_missing_profile(
    tmp_path: Path,
    monkeypatch,
) -> None:
    """Graph interrupts when required fields are missing and resumes via Command(resume=...)."""
    chroma_dir = tmp_path / "chroma"
    checkpoint_db = tmp_path / "checkpoints_hitl.sqlite"
    ingest_schemes(chroma_dir=chroma_dir)

    monkeypatch.setenv("CHROMA_DIR", str(chroma_dir))
    from app.core.config import get_settings

    get_settings.cache_clear()
    try:
        paused = run_chat_graph(
            session_id="hitl-session-1",
            user_message="I am a farmer and my crop failed",
            interactive_interrupt=True,
            checkpoint_db_path=checkpoint_db,
        )
        assert paused["interrupted"] is True
        assert "age" in paused["interrupt_payload"]["missing_fields"]
        assert "state" in paused["interrupt_payload"]["missing_fields"]

        resumed = run_chat_graph(
            session_id="hitl-session-1",
            user_message="",
            resume_profile={"age": 38, "state": "Telangana"},
            checkpoint_db_path=checkpoint_db,
        )
    finally:
        get_settings.cache_clear()

    assert resumed["interrupted"] is False
    assert resumed["ranked_schemes"][0]["id"] == "sample-farmer-crop-loss-relief"
    assert resumed["ranked_schemes"][0]["eligibility_status"] == "Likely eligible"
