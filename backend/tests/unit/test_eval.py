from evals.run_eval import run_evaluation


def test_fifty_query_eval_meets_accuracy_and_latency_targets() -> None:
    """50-query EN/TE/HI suite must hit >=80% top-3 accuracy and <=15s latency."""
    summary = run_evaluation()
    assert summary.total == 50
    assert summary.top3_rate >= 0.80, f"Top-3 rate {summary.top3_rate} < 0.80: {summary.misses}"
    assert summary.max_latency_seconds <= 15.0
