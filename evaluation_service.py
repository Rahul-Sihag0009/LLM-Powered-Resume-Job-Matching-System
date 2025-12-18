from math import log2
from typing import Iterable, List, Tuple

from app.utils.mlflow_utils import log_metrics, start_run


def precision_at_k(relevance: Iterable[int], k: int) -> float:
    rel = list(relevance)[:k]
    if not rel:
        return 0.0
    return sum(1 for r in rel if r > 0) / len(rel)


def dcg_at_k(relevance: Iterable[int], k: int) -> float:
    rel = list(relevance)[:k]
    return sum((2**r - 1) / log2(i + 2) for i, r in enumerate(rel))


def ndcg_at_k(relevance: Iterable[int], k: int) -> float:
    rel = list(relevance)[:k]
    ideal = sorted(rel, reverse=True)
    ideal_dcg = dcg_at_k(ideal, k)
    if ideal_dcg == 0:
        return 0.0
    return dcg_at_k(rel, k) / ideal_dcg


def evaluate_ranking(
    relevance_labels: List[List[int]], k: int = 10
) -> Tuple[float, float]:
    """
    Evaluate a set of ranked lists with Precision@K and NDCG@K.

    `relevance_labels` is a list over queries, where each element is a list
    of relevance labels (e.g., 0/1 or graded) ordered by the system ranking.
    """
    if not relevance_labels:
        return 0.0, 0.0

    p_vals = [precision_at_k(r, k) for r in relevance_labels]
    ndcg_vals = [ndcg_at_k(r, k) for r in relevance_labels]

    p_mean = sum(p_vals) / len(p_vals)
    ndcg_mean = sum(ndcg_vals) / len(ndcg_vals)

    with start_run(run_name="offline_evaluation") as run:  # type: ignore
        log_metrics({"precision_at_k": p_mean, "ndcg_at_k": ndcg_mean})

    return p_mean, ndcg_mean


