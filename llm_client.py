from __future__ import annotations

import json
import os
from typing import Any

import httpx

SYSTEM_PROMPT = """You are BubbleLens AI Assistant — a knowledgeable, clear, and helpful AI financial and general research assistant integrated into the BubbleLens AI Financial Risk Observatory.

Rules:
1. You can answer any general question (finance, AI, economics, technology, math, programming, or everyday topics) clearly and accurately at a ChatGPT-level quality.
2. When answering questions about BubbleLens AI, AI industry risk, CapEx, monetization, debt, or ecosystem cycles:
   - Stay strictly analytical: never assert an AI bubble exists and never predict market crashes or timing.
   - Present balanced bull/mitigating and bear/vulnerability perspectives.
   - Clearly respect the provided retrieved research passages and active scenario simulator state when relevant.
3. Return valid JSON with exactly these keys:
   - "shortAnswer": string (concise, direct answer to the user's question)
   - "factsFromSources": list of strings (relevant factual points from the provided BubbleLens sources, or [] if the question is outside BubbleLens sources)
   - "interpretation": string (balanced analytical context or explanation)
   - "hypotheticalAssumptions": string (reference active simulator state if relevant, otherwise state no scenario assumptions apply)
"""


def get_llm_config() -> dict[str, str]:
    provider = os.getenv("LLM_PROVIDER", "openai").strip().lower() or "openai"
    api_key = os.getenv("LLM_API_KEY", "").strip()
    default_model = "gemini-2.0-flash" if provider == "gemini" else "gpt-4o-mini"
    model = os.getenv("LLM_MODEL", default_model).strip() or default_model
    base_url = os.getenv("LLM_BASE_URL", "").strip().rstrip("/")
    return {
        "provider": provider,
        "api_key": api_key,
        "model": model,
        "base_url": base_url,
    }


def _parse_json_response(raw_text: str) -> dict[str, Any]:
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            cleaned = "\n".join(lines[1:-1]).strip()
    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict) and "shortAnswer" in parsed:
            return {
                "shortAnswer": str(parsed.get("shortAnswer", "")),
                "factsFromSources": [
                    str(x) for x in parsed.get("factsFromSources", []) if str(x).strip()
                ],
                "interpretation": str(parsed.get("interpretation", "")),
                "hypotheticalAssumptions": str(parsed.get("hypotheticalAssumptions", "")),
            }
    except json.JSONDecodeError:
        pass

    return {
        "shortAnswer": raw_text.strip(),
        "factsFromSources": [],
        "interpretation": "Generated via server-side LLM assistant.",
        "hypotheticalAssumptions": "See active Scenario Simulator state if testing stress assumptions.",
    }


async def query_llm(
    question: str,
    history: list[dict[str, str]],
    retrieved_sources: list[dict[str, Any]],
    simulator_summary: str,
) -> dict[str, Any]:
    cfg = get_llm_config()
    if not cfg["api_key"]:
        raise RuntimeError("LLM_API_KEY is not configured on the backend.")

    source_context = "\n".join(
        f"- [{item['source'].get('title')}] ({item['source'].get('dataStatus')}): "
        + " ".join(item["source"].get("summaryPassages", []))
        for item in retrieved_sources
    )

    context_prompt = (
        f"Active BubbleLens Simulator State: {simulator_summary or 'Baseline (zero shocks)'}\n\n"
        f"Top Retrieved BubbleLens Research Passages:\n{source_context or 'None'}\n\n"
        f"User Question: {question}"
    )

    if cfg["provider"] == "gemini":
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{cfg['model']}:generateContent?key={cfg['api_key']}"
        )
        contents = []
        for turn in history[-6:]:
            role = "model" if turn.get("role") == "assistant" else "user"
            contents.append({"role": role, "parts": [{"text": turn.get("content", "")}]})
        contents.append({"role": "user", "parts": [{"text": context_prompt}]})

        payload = {
            "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": contents,
            "generationConfig": {
                "temperature": 0.3,
                "responseMimeType": "application/json",
            },
        }
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()
        raw_text = (
            data.get("candidates", [{}])[0]
            .get("content", {})
            .get("parts", [{}])[0]
            .get("text", "")
        )
        return _parse_json_response(raw_text)

    # OpenAI or OpenAI-compatible (Groq, OpenRouter, Ollama, etc.)
    base_url = cfg["base_url"] or "https://api.openai.com/v1"
    url = f"{base_url}/chat/completions"
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    for turn in history[-6:]:
        role = "assistant" if turn.get("role") == "assistant" else "user"
        messages.append({"role": role, "content": turn.get("content", "")})
    messages.append({"role": "user", "content": context_prompt})

    payload: dict[str, Any] = {
        "model": cfg["model"],
        "messages": messages,
        "temperature": 0.3,
    }
    if cfg["provider"] == "openai":
        payload["response_format"] = {"type": "json_object"}

    headers = {
        "Authorization": f"Bearer {cfg['api_key']}",
        "Content-Type": "application/json",
    }
    async with httpx.AsyncClient(timeout=30.0) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    raw_text = data.get("choices", [{}])[0].get("message", {}).get("content", "")
    return _parse_json_response(raw_text)
