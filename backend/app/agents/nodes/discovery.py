from app.agents.state import AgentState, DiscoveryOutput, RankedSchemeItem
from app.rag.chroma_store import SchemeVectorStore
from app.rag.ingest import ensure_ingested
from app.schemas.scheme import Scheme
from app.services.scheme_loader import load_scheme_map


def run_discovery_node(
    state: AgentState,
    store: SchemeVectorStore | None = None,
    scheme_map: dict[str, Scheme] | None = None,
    top_k: int = 5,
) -> dict:
    """Search Chroma for matching schemes and return ranked scheme records."""
    vector_store = store or ensure_ingested()
    schemes_by_id = scheme_map or load_scheme_map()

    query_text = state.get("need") or state.get("user_message", "")
    raw_category = state.get("category")
    category = None if raw_category in (None, "", "general") else raw_category

    hits = vector_store.search(query=query_text, category=category, top_k=top_k)

    ranked_items: list[RankedSchemeItem] = []
    for hit in hits:
        scheme = schemes_by_id.get(hit.scheme_id)
        if scheme is None:
            continue
        ranked_items.append(
            RankedSchemeItem(
                id=scheme.id,
                name=scheme.name,
                name_te=scheme.name_te,
                name_hi=scheme.name_hi,
                is_sample=scheme.is_sample,
                level=scheme.level,
                category=scheme.category,
                benefit=scheme.benefit,
                score=hit.score,
                reason=hit.reason,
                source_url=str(scheme.source_url),
                last_verified=scheme.last_verified.isoformat(),
                deadlines=scheme.deadlines,
            )
        )

    output = DiscoveryOutput(ranked_schemes=ranked_items)
    return {"ranked_schemes": [item.model_dump() for item in output.ranked_schemes]}
