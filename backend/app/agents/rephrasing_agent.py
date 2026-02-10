import re
import time
from app.models.schemas import ReasoningStep


FILLER_WORDS = {
    "um", "uh", "like", "just", "basically", "actually", "literally",
    "stuff", "thing", "things", "whatever", "idk", "dunno", "kinda",
    "sorta", "gonna", "wanna", "gotta", "ya", "yea", "yeah", "nah",
    "hmm", "huh", "ok", "okay", "so", "well", "right", "lol", "lmao",
    "tbh", "imo", "imho", "btw", "pls", "plz",
}

SLANG_MAP = {
    "wut": "what",
    "wat": "what",
    "whats": "what is",
    "wheres": "where is",
    "whos": "who is",
    "hows": "how is",
    "cant": "cannot",
    "dont": "do not",
    "doesnt": "does not",
    "isnt": "is not",
    "arent": "are not",
    "wasnt": "was not",
    "werent": "were not",
    "wont": "will not",
    "didnt": "did not",
    "hasnt": "has not",
    "havent": "have not",
    "u": "you",
    "ur": "your",
    "r": "are",
    "b": "be",
    "n": "and",
    "w": "with",
    "ppl": "people",
    "bc": "because",
    "cuz": "because",
    "tho": "though",
    "thru": "through",
    "abt": "about",
    "info": "information",
    "docs": "documents",
    "doc": "document",
}


def _is_slipshod(query: str) -> tuple[bool, list[str]]:
    reasons = []
    words = query.lower().split()

    if len(words) < 3:
        reasons.append("Query is very short")

    filler_count = sum(1 for w in words if w.strip("?!.,") in FILLER_WORDS)
    if filler_count > len(words) * 0.3:
        reasons.append(f"Contains many filler words ({filler_count}/{len(words)})")

    slang_found = [w for w in words if w.strip("?!.,") in SLANG_MAP]
    if slang_found:
        reasons.append(f"Contains informal language: {', '.join(slang_found)}")

    if not any(query.strip().endswith(c) for c in ["?", ".", "!"]):
        if len(words) > 2:
            reasons.append("Missing punctuation")

    repeated = set()
    for i in range(len(words) - 1):
        if words[i] == words[i + 1]:
            repeated.add(words[i])
    if repeated:
        reasons.append(f"Repeated words: {', '.join(repeated)}")

    has_question_word = (
        words[0].strip("?!.,") in ["what", "where", "when", "who", "why", "how", "which", "is", "are", "do", "does", "can", "could", "would", "should", "tell", "explain", "describe", "list", "show"]
    ) if words else False

    if not has_question_word and len(words) > 2 and "?" not in query:
        reasons.append("Unclear question intent")

    return len(reasons) > 0, reasons


def _clean_and_rephrase(query: str) -> str:
    words = query.split()
    cleaned = []
    prev = None
    for w in words:
        lower = w.lower().strip("?!.,")
        if lower in FILLER_WORDS:
            continue
        if lower == prev:
            continue
        replacement = SLANG_MAP.get(lower)
        if replacement:
            cleaned.append(replacement)
        else:
            cleaned.append(w)
        prev = lower

    result = " ".join(cleaned).strip()

    if not result:
        return query

    result = result[0].upper() + result[1:]

    if not any(result.endswith(c) for c in ["?", ".", "!"]):
        has_q = any(result.lower().startswith(qw) for qw in [
            "what", "where", "when", "who", "why", "how", "which",
            "is", "are", "do", "does", "can", "could", "would", "should",
        ])
        if has_q:
            result += "?"
        else:
            result += "."

    result = re.sub(r'\s+', ' ', result)
    return result


def rephrase_query(query: str) -> tuple[str, list[ReasoningStep]]:
    steps = []
    start = time.time()

    is_slipshod, reasons = _is_slipshod(query)

    analysis_time = (time.time() - start) * 1000
    steps.append(ReasoningStep(
        step="Query Analysis",
        detail=f"Analyzed query quality. {'Issues found: ' + '; '.join(reasons) if reasons else 'Query is well-formed.'}",
        duration_ms=round(analysis_time, 2),
    ))

    if not is_slipshod:
        return query, steps

    rephrase_start = time.time()
    rephrased = _clean_and_rephrase(query)
    rephrase_time = (time.time() - rephrase_start) * 1000

    steps.append(ReasoningStep(
        step="Query Rephrasing",
        detail=f"Rephrased from \"{query}\" to \"{rephrased}\"",
        duration_ms=round(rephrase_time, 2),
    ))

    return rephrased, steps
