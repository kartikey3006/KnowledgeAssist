import time
from app.storage import question_cache
from app.models.schemas import ReasoningStep, CacheEntry

_query_patterns: dict[str, int] = {}
_feedback_log: list[dict] = []


def check_cache(query: str) -> tuple[CacheEntry | None, list[ReasoningStep]]:
    steps = []
    start = time.time()

    cached = question_cache.get_cached(query)
    duration = (time.time() - start) * 1000

    if cached:
        steps.append(ReasoningStep(
            step="Cache Hit",
            detail=f"Found cached answer (hit #{cached.hit_count}) with confidence {cached.confidence:.2f}",
            duration_ms=round(duration, 2),
        ))
    else:
        steps.append(ReasoningStep(
            step="Cache Miss",
            detail="No cached answer found. Proceeding with full retrieval.",
            duration_ms=round(duration, 2),
        ))

    return cached, steps


def learn_from_query(query: str, query_id: str, answer: str, confidence: float) -> list[ReasoningStep]:
    steps = []
    start = time.time()

    words = query.lower().split()
    for word in words:
        if len(word) > 3:
            _query_patterns[word] = _query_patterns.get(word, 0) + 1

    question_cache.store(query_id, query, answer, confidence)

    duration = (time.time() - start) * 1000
    steps.append(ReasoningStep(
        step="Learning",
        detail=f"Stored answer in cache. Tracked {len(words)} query terms. Total cached queries: {len(question_cache.get_all())}",
        duration_ms=round(duration, 2),
    ))

    return steps


def record_feedback(query_id: str, score: float, comment: str | None = None) -> bool:
    success = question_cache.update_feedback(query_id, score)
    if success:
        _feedback_log.append({
            "query_id": query_id,
            "score": score,
            "comment": comment,
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        })
    return success


def get_popular_terms(top_n: int = 10) -> list[tuple[str, int]]:
    sorted_terms = sorted(_query_patterns.items(), key=lambda x: x[1], reverse=True)
    return sorted_terms[:top_n]


def get_learning_stats() -> dict:
    cache_stats = question_cache.get_stats()
    return {
        **cache_stats,
        "tracked_terms": len(_query_patterns),
        "feedback_entries": len(_feedback_log),
        "popular_terms": get_popular_terms(5),
    }
