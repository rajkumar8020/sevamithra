import json
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from app.agents.graph import run_chat_graph
from app.core.config import get_settings
from app.rag.ingest import ingest_schemes

EVAL_FILE = Path(__file__).resolve().parent / "queries_50.json"


@dataclass
class EvalSummary:
    """Aggregated accuracy and latency metrics for the 50-query evaluation."""

    total: int
    top1_hits: int
    top3_hits: int
    top1_rate: float
    top3_rate: float
    avg_latency_seconds: float
    max_latency_seconds: float
    misses: list[dict]


def run_evaluation(eval_path: Path = EVAL_FILE) -> EvalSummary:
    """Run all queries in eval_path through the full LangGraph pipeline."""
    cases = json.loads(eval_path.read_text(encoding="utf-8"))

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmpdir:
        tmp = Path(tmpdir)
        chroma_dir = tmp / "chroma"
        checkpoint_db = tmp / "checkpoints.sqlite"
        ingest_schemes(chroma_dir=chroma_dir)

        settings = get_settings()
        old_chroma = settings.chroma_dir
        settings.chroma_dir = str(chroma_dir)

        top1_hits = 0
        top3_hits = 0
        latencies: list[float] = []
        misses: list[dict] = []

        try:
            for case in cases:
                started = time.perf_counter()
                result = run_chat_graph(
                    session_id=f"eval-{case['id']}",
                    user_message=case["query"],
                    preferred_language=case["language"],
                    checkpoint_db_path=checkpoint_db,
                )
                elapsed = time.perf_counter() - started
                latencies.append(elapsed)

                returned_ids = [
                    item["id"] for item in result.get("ranked_schemes", [])
                ]
                expected = set(case["expected_scheme_ids"])

                if returned_ids and returned_ids[0] in expected:
                    top1_hits += 1
                if any(sid in expected for sid in returned_ids[:3]):
                    top3_hits += 1
                else:
                    misses.append(
                        {
                            "id": case["id"],
                            "language": case["language"],
                            "query": case["query"],
                            "expected": list(expected),
                            "got_top3": returned_ids[:3],
                        }
                    )
        finally:
            settings.chroma_dir = old_chroma

    total = len(cases)
    return EvalSummary(
        total=total,
        top1_hits=top1_hits,
        top3_hits=top3_hits,
        top1_rate=round(top1_hits / total, 4) if total else 0.0,
        top3_rate=round(top3_hits / total, 4) if total else 0.0,
        avg_latency_seconds=round(sum(latencies) / total, 4) if total else 0.0,
        max_latency_seconds=round(max(latencies), 4) if latencies else 0.0,
        misses=misses,
    )


if __name__ == "__main__":
    summary = run_evaluation()
    print(f"Total queries: {summary.total}")
    print(f"Top-1 accuracy: {summary.top1_hits}/{summary.total} ({summary.top1_rate:.1%})")
    print(f"Top-3 accuracy: {summary.top3_hits}/{summary.total} ({summary.top3_rate:.1%})")
    print(
        f"Latency: avg={summary.avg_latency_seconds:.3f}s, "
        f"max={summary.max_latency_seconds:.3f}s"
    )
    if summary.misses:
        print("Misses:", json.dumps(summary.misses, ensure_ascii=False, indent=2))
