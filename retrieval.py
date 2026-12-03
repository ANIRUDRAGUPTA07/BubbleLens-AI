from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

_LOCAL_DATA_DIR = Path(__file__).resolve().parent / "data"
_REPO_DATA_DIR = Path(__file__).resolve().parent.parent / "src" / "data"
DATA_DIR = _LOCAL_DATA_DIR if _LOCAL_DATA_DIR.exists() else _REPO_DATA_DIR

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "can", "do", "does",
    "for", "from", "how", "in", "is", "it", "of", "on", "or", "that", "the",
    "their", "this", "to", "was", "what", "when", "where", "which", "who",
    "why", "will", "with",
}


def simple_stem(token: str) -> str:
    w = re.sub(r"[^a-z0-9]", "", token.lower())
    if len(w) <= 3:
        return w
    if w.endswith("ies") and len(w) > 4:
        return f"{w[:-3]}y"
    if w.endswith("ing") and len(w) > 5:
        return w[:-3]
    if w.endswith("ed") and len(w) > 4:
        return w[:-2]
    if w.endswith("ment") and len(w) > 6:
        return w[:-4]
    if w.endswith("tion") and len(w) > 6:
        return f"{w[:-4]}t"
    if w.endswith("es") and len(w) > 4:
        return w[:-2]
    if w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        return w[:-1]
    return w


def tokenize_and_stem(text: str) -> list[str]:
    tokens = re.split(r"[^a-z0-9]+", text.lower())
    return [simple_stem(t) for t in tokens if len(t) > 1 and t not in STOPWORDS]


def load_json_dataset(filename: str) -> Any:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def search_sources_bm25(
    query: str, sources: list[dict[str, Any]], top_k: int = 3
) -> list[dict[str, Any]]:
    query_terms = list(dict.fromkeys(tokenize_and_stem(query)))
    if not query_terms or not sources:
        return [{"source": s, "score": 0.0, "matchedTerms": []} for s in sources[:top_k]]

    docs_tokens: list[list[str]] = []
    doc_freq: dict[str, int] = {}

    for src in sources:
        full_text = " ".join(
            [
                str(src.get("title", "")),
                str(src.get("category", "")),
                str(src.get("publisher", "")),
                *[str(p) for p in src.get("summaryPassages", [])],
            ]
        )
        tokens = tokenize_and_stem(full_text)
        docs_tokens.append(tokens)
        for term in set(tokens):
            doc_freq[term] = doc_freq.get(term, 0) + 1

    n_docs = len(sources)
    avg_len = sum(len(t) for t in docs_tokens) / max(1, n_docs)
    k1 = 1.4
    b = 0.75

    scored: list[dict[str, Any]] = []
    for src, tokens in zip(sources, docs_tokens):
        tf: dict[str, int] = {}
        for t in tokens:
            tf[t] = tf.get(t, 0) + 1

        raw_score = 0.0
        matched: list[str] = []
        for q_term in query_terms:
            freq = tf.get(q_term, 0)
            if freq == 0:
                continue
            matched.append(q_term)
            df = doc_freq.get(q_term, 0)
            idf = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
            norm_tf = (freq * (k1 + 1)) / (
                freq + k1 * (1 - b + b * (len(tokens) / avg_len))
            )
            raw_score += idf * norm_tf

        coverage = len(matched) / len(query_terms)
        normalized = round(raw_score * (0.45 + 0.55 * coverage), 4)
        scored.append({"source": src, "score": normalized, "matchedTerms": matched})

    scored.sort(key=lambda item: item["score"], reverse=True)
    return scored[:top_k]
