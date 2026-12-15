import sqlite3
from pathlib import Path
from typing import Any

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command

from app.agents.nodes.discovery import run_discovery_node
from app.agents.nodes.document import run_document_node
from app.agents.nodes.eligibility import run_eligibility_node
from app.agents.nodes.explanation import run_explanation_node
from app.agents.nodes.intent import run_intent_node
from app.agents.nodes.location import run_location_node
from app.agents.nodes.process import run_process_node
from app.agents.nodes.profile import run_profile_node
from app.agents.nodes.rules import run_rules_node
from app.agents.state import AgentState
from app.core.config import get_settings


def build_chat_graph(checkpointer: SqliteSaver | None = None):
    """Compile the full Phase 3 workflow with [rules, document, process] fan-out."""
    builder = StateGraph(AgentState)
    builder.add_node("intent", run_intent_node)
    builder.add_node("profile", run_profile_node)
    builder.add_node("location", run_location_node)
    builder.add_node("discovery", run_discovery_node)
    builder.add_node("eligibility", run_eligibility_node)
    builder.add_node("rules", run_rules_node)
    builder.add_node("document", run_document_node)
    builder.add_node("process", run_process_node)
    builder.add_node("explanation", run_explanation_node)

    builder.add_edge(START, "intent")
    builder.add_edge("intent", "profile")
    builder.add_edge("profile", "location")
    builder.add_edge("location", "discovery")
    builder.add_edge("discovery", "eligibility")

    # Parallel fan-out from eligibility to rules, document, and process
    builder.add_edge("eligibility", "rules")
    builder.add_edge("eligibility", "document")
    builder.add_edge("eligibility", "process")

    # Fan-in join before explanation
    builder.add_edge(["rules", "document", "process"], "explanation")
    builder.add_edge("explanation", END)

    return builder.compile(checkpointer=checkpointer)


def run_chat_graph(
    session_id: str,
    user_message: str,
    preferred_language: str | None = None,
    profile: dict[str, Any] | None = None,
    interactive_interrupt: bool = False,
    resume_profile: dict[str, Any] | None = None,
    checkpoint_db_path: str | Path | None = None,
) -> dict[str, Any]:
    """Execute or resume the citizen navigation graph with SQLite checkpointing."""
    settings = get_settings()
    db_path = str(
        checkpoint_db_path if checkpoint_db_path is not None else settings.checkpoint_db_path
    )
    if db_path != ":memory:":
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(db_path, check_same_thread=False)
    try:
        checkpointer = SqliteSaver(conn)
        graph = build_chat_graph(checkpointer=checkpointer)
        config = {"configurable": {"thread_id": session_id}}

        if resume_profile is not None:
            result = graph.invoke(Command(resume=resume_profile), config=config)
        else:
            initial_state: AgentState = {
                "session_id": session_id,
                "user_message": user_message,
                "preferred_language": preferred_language,
                "profile": profile or {},
                "interactive_interrupt": interactive_interrupt,
            }
            result = graph.invoke(initial_state, config=config)

        interrupts = result.get("__interrupt__")
        if interrupts:
            first_interrupt = interrupts[0]
            payload = getattr(first_interrupt, "value", first_interrupt)
            return {
                **result,
                "interrupted": True,
                "interrupt_payload": payload,
            }
        return {**result, "interrupted": False}
    finally:
        conn.close()
