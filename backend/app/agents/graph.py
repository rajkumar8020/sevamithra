import sqlite3
from pathlib import Path

from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph import END, START, StateGraph

from app.agents.nodes.discovery import run_discovery_node
from app.agents.nodes.explanation import run_explanation_node
from app.agents.nodes.intent import run_intent_node
from app.agents.state import AgentState
from app.core.config import get_settings


def build_chat_graph(checkpointer: SqliteSaver | None = None):
    """Compile the Phase 1 minimal workflow: intent -> discovery -> explanation."""
    builder = StateGraph(AgentState)
    builder.add_node("intent", run_intent_node)
    builder.add_node("discovery", run_discovery_node)
    builder.add_node("explanation", run_explanation_node)

    builder.add_edge(START, "intent")
    builder.add_edge("intent", "discovery")
    builder.add_edge("discovery", "explanation")
    builder.add_edge("explanation", END)

    return builder.compile(checkpointer=checkpointer)


def run_chat_graph(
    session_id: str,
    user_message: str,
    preferred_language: str | None = None,
    checkpoint_db_path: str | Path | None = None,
) -> AgentState:
    """Execute the minimal chat graph with SQLite checkpoint persistence."""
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
        initial_state: AgentState = {
            "session_id": session_id,
            "user_message": user_message,
            "preferred_language": preferred_language,
        }
        result: AgentState = graph.invoke(initial_state, config=config)
        return result
    finally:
        conn.close()
