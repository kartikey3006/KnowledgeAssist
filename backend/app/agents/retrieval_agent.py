import time
from app.storage import vector_store
from app.models.schemas import ReasoningStep, SourceChunk


def retrieve(query: str, top_k: int = 5, doc_id: str | None = None) -> tuple[list[SourceChunk], list[ReasoningStep]]:
    steps = []

    search_start = time.time()
    raw_results = vector_store.search(query, top_k=top_k * 2, doc_id=doc_id)
    search_time = (time.time() - search_start) * 1000

    steps.append(ReasoningStep(
        step="Vector Search",
        detail=f"Searched vector DB for top {top_k * 2} matches. Found {len(raw_results)} results.",
        duration_ms=round(search_time, 2),
    ))

    rank_start = time.time()
    ranked = _rerank(raw_results, query)
    rank_time = (time.time() - rank_start) * 1000

    top_results = ranked[:top_k]

    steps.append(ReasoningStep(
        step="Result Ranking",
        detail=f"Re-ranked {len(ranked)} results. Top score: {top_results[0]['relevance_score'] if top_results else 0}. Selected top {len(top_results)}.",
        duration_ms=round(rank_time, 2),
    ))

    sources = [
        SourceChunk(
            text=r["text"],
            page=r["page"],
            chunk_type=r["chunk_type"],
            relevance_score=r["relevance_score"],
            doc_id=r["doc_id"],
            filename=r["filename"],
        )
        for r in top_results
    ]

    if sources:
        avg_score = sum(s.relevance_score for s in sources) / len(sources)
        if avg_score < 0.3:
            steps.append(ReasoningStep(
                step="Low Confidence Warning",
                detail=f"Average relevance score is low ({avg_score:.3f}). Results may not be highly relevant.",
                duration_ms=0,
            ))

    return sources, steps


def _rerank(results: list[dict], query: str) -> list[dict]:
    query_words = set(query.lower().split())

    for r in results:
        text_words = set(r["text"].lower().split())
        keyword_overlap = len(query_words & text_words) / max(len(query_words), 1)
        type_bonus = 0.05 if r["chunk_type"] == "table" and any(w in query.lower() for w in ["table", "data", "number", "stat", "figure", "value", "total", "sum", "average", "count"]) else 0
        r["relevance_score"] = round(r["relevance_score"] * 0.7 + keyword_overlap * 0.3 + type_bonus, 4)

    results.sort(key=lambda x: x["relevance_score"], reverse=True)
    return results
