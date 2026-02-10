import time
from app.models.schemas import CacheEntry

_cache: dict[str, CacheEntry] = {}
_query_index: dict[str, str] = {}


def _normalize_query(query: str) -> str:
    return query.strip().lower()


def get_cached(query: str) -> CacheEntry | None:
    key = _normalize_query(query)
    if key in _query_index:
        query_id = _query_index[key]
        if query_id in _cache:
            entry = _cache[query_id]
            entry.hit_count += 1
            return entry
    return None


def store(query_id: str, query: str, answer: str, confidence: float) -> CacheEntry:
    key = _normalize_query(query)
    entry = CacheEntry(
        query_id=query_id,
        query=query,
        answer=answer,
        confidence=confidence,
        hit_count=1,
        created_at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    )
    _cache[query_id] = entry
    _query_index[key] = query_id
    return entry


def update_feedback(query_id: str, score: float) -> bool:
    if query_id in _cache:
        _cache[query_id].feedback_score = score
        return True
    return False


def get_all() -> list[CacheEntry]:
    return sorted(_cache.values(), key=lambda e: e.created_at, reverse=True)


def get_stats() -> dict:
    entries = list(_cache.values())
    total = len(entries)
    if total == 0:
        return {"total_queries": 0, "avg_confidence": 0, "avg_feedback": 0, "cache_hits": 0}

    avg_conf = sum(e.confidence for e in entries) / total
    feedback_entries = [e for e in entries if e.feedback_score is not None]
    avg_feedback = sum(e.feedback_score for e in feedback_entries) / len(feedback_entries) if feedback_entries else 0
    total_hits = sum(e.hit_count for e in entries) - total

    return {
        "total_queries": total,
        "avg_confidence": round(avg_conf, 3),
        "avg_feedback": round(avg_feedback, 3),
        "cache_hits": total_hits,
    }
