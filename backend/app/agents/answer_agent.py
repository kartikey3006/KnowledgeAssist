import os
import time
from openai import OpenAI
from app.models.schemas import ReasoningStep, SourceChunk

_client: OpenAI | None = None


def _get_client() -> OpenAI | None:
    global _client
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key:
        return None
    if _client is None:
        _client = OpenAI(api_key=api_key)
    return _client


def _build_context(sources: list[SourceChunk]) -> str:
    parts = []
    for i, s in enumerate(sources, 1):
        label = f"[Source {i} - {s.filename}, Page {s.page}, {s.chunk_type}]"
        parts.append(f"{label}\n{s.text}")
    return "\n\n".join(parts)


def _extractive_answer(query: str, sources: list[SourceChunk]) -> tuple[str, float]:
    if not sources:
        return "No relevant information found in the uploaded documents.", 0.0

    query_words = set(query.lower().split())
    best_score = 0.0
    best_sentences: list[str] = []

    for source in sources:
        sentences = [s.strip() for s in source.text.replace("\n", ". ").split(".") if s.strip()]
        for sentence in sentences:
            sent_words = set(sentence.lower().split())
            overlap = len(query_words & sent_words)
            score = overlap / max(len(query_words), 1)
            if score > 0.2 and sentence not in best_sentences:
                best_sentences.append((sentence, score + source.relevance_score))

    if not best_sentences:
        top_source = sources[0]
        text = top_source.text[:500]
        return f"Based on the documents (Page {top_source.page} of {top_source.filename}):\n\n{text}", top_source.relevance_score * 0.6

    best_sentences.sort(key=lambda x: x[1], reverse=True)
    top = best_sentences[:5]
    answer_parts = [s[0] for s in top]
    avg_score = sum(s[1] for s in top) / len(top)
    confidence = min(avg_score / 2, 0.85)

    source_refs = set()
    for s in sources[:3]:
        source_refs.add(f"{s.filename} (Page {s.page})")

    answer = ". ".join(answer_parts)
    if not answer.endswith("."):
        answer += "."
    answer += f"\n\n**Sources**: {', '.join(source_refs)}"

    return answer, confidence


def generate_answer(query: str, sources: list[SourceChunk]) -> tuple[str, float, list[ReasoningStep]]:
    steps = []

    client = _get_client()

    if client is None:
        start = time.time()
        answer, confidence = _extractive_answer(query, sources)
        duration = (time.time() - start) * 1000
        steps.append(ReasoningStep(
            step="Extractive Answer Generation",
            detail=f"Generated answer using extractive method (no LLM API key configured). Confidence: {confidence:.2f}",
            duration_ms=round(duration, 2),
        ))
        return answer, confidence, steps

    start = time.time()
    context = _build_context(sources)

    system_prompt = """You are a precise knowledge assistant. Answer the user's question based ONLY on the provided context.
Rules:
- Only use information from the provided sources
- If the context doesn't contain the answer, say so clearly
- Cite source numbers [Source N] when referencing information
- Be concise and accurate
- For tables, present data clearly
- Rate your confidence from 0.0 to 1.0 at the end in format: [CONFIDENCE: X.X]"""

    user_prompt = f"""Context:
{context}

Question: {query}

Provide a clear, accurate answer with source citations. End with [CONFIDENCE: X.X]"""

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.1,
            max_tokens=1000,
        )

        answer_text = response.choices[0].message.content or ""
        duration = (time.time() - start) * 1000

        confidence = 0.5
        if "[CONFIDENCE:" in answer_text:
            try:
                conf_str = answer_text.split("[CONFIDENCE:")[1].split("]")[0].strip()
                confidence = float(conf_str)
                answer_text = answer_text.split("[CONFIDENCE:")[0].strip()
            except (ValueError, IndexError):
                pass

        confidence = max(0.0, min(1.0, confidence))

        steps.append(ReasoningStep(
            step="LLM Answer Generation",
            detail=f"Generated answer using GPT-4o-mini with {len(sources)} source chunks. Confidence: {confidence:.2f}",
            duration_ms=round(duration, 2),
        ))

        return answer_text, confidence, steps

    except Exception as e:
        fallback_start = time.time()
        answer, confidence = _extractive_answer(query, sources)
        duration = (time.time() - fallback_start) * 1000

        steps.append(ReasoningStep(
            step="LLM Error - Fallback to Extractive",
            detail=f"LLM call failed ({str(e)[:100]}). Using extractive method. Confidence: {confidence:.2f}",
            duration_ms=round(duration, 2),
        ))

        return answer, confidence, steps
