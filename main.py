from __future__ import annotations

import os
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from llm_client import get_llm_config, query_llm
from retrieval import load_json_dataset, search_sources_bm25

load_dotenv()

RETRIEVAL_MIN_SCORE = 0.22
NOT_ESTABLISHED_MESSAGE = "The available sources do not establish this claim."

app = FastAPI(
    title="BubbleLens AI Backend",
    version="0.2.0",
    description="Phase 2 API for server-side LLM synthesis, news intelligence, and filings.",
)

cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173,https://bubblelens-ai.embarko.app",
    ).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["*"],
    allow_origin_regex=r"https://.*\.embarko\.app",
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str
    content: str


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)
    history: list[ChatMessage] = Field(default_factory=list)
    simulatorSummary: str = ""


@app.get("/health")
def health() -> dict[str, Any]:
    cfg = get_llm_config()
    return {
        "status": "ok",
        "llmConfigured": bool(cfg["api_key"]),
        "provider": cfg["provider"],
        "model": cfg["model"],
    }


@app.post("/api/ask")
async def api_ask(req: AskRequest) -> dict[str, Any]:
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    sources: list[dict[str, Any]] = load_json_dataset("researchSources.json")
    ranked = search_sources_bm25(question, sources, top_k=3)
    top_score = ranked[0]["score"] if ranked else 0.0
    relevant = [
        r
        for idx, r in enumerate(ranked)
        if (idx == 0 and r["score"] >= RETRIEVAL_MIN_SCORE and r["matchedTerms"])
        or (idx > 0 and r["score"] >= RETRIEVAL_MIN_SCORE and r["matchedTerms"])
    ]
    citations = [r["source"] for r in relevant]

    cfg = get_llm_config()
    if cfg["api_key"]:
        try:
            llm_out = await query_llm(
                question=question,
                history=[m.model_dump() for m in req.history],
                retrieved_sources=relevant if relevant else ranked[:2],
                simulator_summary=req.simulatorSummary,
            )
            return {
                "established": True,
                "mode": "llm",
                "provider": cfg["provider"],
                "model": cfg["model"],
                "shortAnswer": llm_out["shortAnswer"],
                "factsFromSources": llm_out["factsFromSources"],
                "interpretation": llm_out["interpretation"],
                "hypotheticalAssumptions": llm_out["hypotheticalAssumptions"]
                or req.simulatorSummary
                or "Baseline mode active (zero scenario shocks applied).",
                "citations": citations,
                "closestSources": ranked,
                "topScore": top_score,
            }
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Upstream LLM provider request failed: {exc}",
            ) from exc

    # Local BM25 fallback when LLM_API_KEY is not set on server
    if not relevant:
        return {
            "established": False,
            "mode": "local_fallback",
            "provider": cfg["provider"],
            "model": cfg["model"],
            "shortAnswer": (
                f"{NOT_ESTABLISHED_MESSAGE} (Server running without LLM_API_KEY — add "
                "LLM_API_KEY in backend/.env to enable general ChatGPT-style answers.)"
            ),
            "factsFromSources": [],
            "interpretation": (
                "No passages in the local research corpus matched this query above threshold, "
                "and no server-side LLM_API_KEY is configured yet for open-domain Q&A."
            ),
            "hypotheticalAssumptions": req.simulatorSummary
            or "No hypothetical simulator stress-test adjustments are currently active.",
            "citations": [],
            "closestSources": ranked,
            "topScore": top_score,
        }

    lead = relevant[0]["source"]["summaryPassages"][0]
    facts = [
        f"{passage} [{r['source']['title']}]"
        for r in relevant
        for passage in r["source"].get("summaryPassages", [])[:2]
    ]
    return {
        "established": True,
        "mode": "local_fallback",
        "provider": cfg["provider"],
        "model": cfg["model"],
        "shortAnswer": lead,
        "factsFromSources": facts,
        "interpretation": (
            "Returned via backend BM25 retrieval (LLM_API_KEY not set in backend/.env). "
            "Configure LLM_API_KEY for full conversational synthesis."
        ),
        "hypotheticalAssumptions": req.simulatorSummary
        or "Baseline mode active (zero scenario shocks applied).",
        "citations": citations,
        "closestSources": ranked,
        "topScore": top_score,
    }


@app.get("/api/news")
def api_news(
    q: str = Query(default="", description="Search term"),
    publisher: str = Query(default="all"),
    status: str = Query(default="all"),
) -> dict[str, Any]:
    items: list[dict[str, Any]] = load_json_dataset("news.json")
    term = q.strip().lower()
    filtered = []
    for item in items:
        if publisher != "all" and item.get("publisher") != publisher:
            continue
        if status != "all" and item.get("dataStatus") != status:
            continue
        if term:
            haystack = " ".join(
                [
                    str(item.get("headline", "")),
                    str(item.get("evidence", "")),
                    str(item.get("aiSummary", "")),
                    *[str(c) for c in item.get("keyClaims", [])],
                ]
            ).lower()
            if term not in haystack:
                continue
        filtered.append(item)

    return {"count": len(filtered), "items": filtered}


@app.get("/api/filings")
def api_filings(company: str = Query(default="")) -> dict[str, Any]:
    companies: list[dict[str, Any]] = load_json_dataset("companies.json")
    term = company.strip().lower()
    if term:
        companies = [
            c
            for c in companies
            if term in str(c.get("name", "")).lower()
            or term in str(c.get("ticker", "")).lower()
            or term == str(c.get("id", "")).lower()
        ]
    return {
        "count": len(companies),
        "companies": companies,
        "verificationChecklist": "data/VERIFY.md",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))

