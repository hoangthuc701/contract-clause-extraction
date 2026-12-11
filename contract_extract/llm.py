"""Chat Completions client (the OpenAI shape most vendors and gateways speak).

Plain httpx, no SDK, so swapping the model is a change to .env.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass

import httpx
from dotenv import load_dotenv

load_dotenv()

RETRY_STATUS = {408, 409, 429, 500, 502, 503, 504, 529}


@dataclass
class Settings:
    base_url: str = "https://api.openai.com/v1"
    api_key: str = ""
    model: str = ""
    price_in: float | None = None  # USD per 1M tokens, if known
    price_out: float | None = None
    timeout_s: float = 300.0
    max_tokens: int = 6000

    @classmethod
    def from_env(cls) -> "Settings":
        def env(name: str, default: str = "") -> str:
            return os.getenv("LLM_" + name, default).strip()

        def price(name: str) -> float | None:
            raw = env(name)
            return float(raw) if raw else None

        return cls(
            base_url=env("BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            api_key=env("API_KEY"),
            model=env("MODEL"),
            price_in=price("PRICE_IN_PER_M"),
            price_out=price("PRICE_OUT_PER_M"),
            timeout_s=float(env("TIMEOUT_S", "300")),
            max_tokens=int(env("MAX_TOKENS", "6000")),
        )

    def cost(self, tokens_in: int, tokens_out: int) -> float | None:
        if self.price_in is None or self.price_out is None:
            return None
        return (tokens_in * self.price_in + tokens_out * self.price_out) / 1_000_000


def complete(s: Settings, messages: list[dict]) -> tuple[str, int, int]:
    """One completion. Returns (text, input tokens, output tokens).

    Retries rate limits, transient server errors, and gateways that report overload as
    HTTP 200 with no choices.
    """
    if not s.api_key or not s.model:
        raise RuntimeError("Set LLM_API_KEY and LLM_MODEL (see .env.example)")
    body = {"model": s.model, "max_tokens": s.max_tokens, "temperature": 0, "messages": messages}
    headers = {"Authorization": f"Bearer {s.api_key}", "content-type": "application/json"}
    last = ""
    for attempt in range(4):
        if attempt:
            time.sleep(2 ** attempt * 3)
        try:
            r = httpx.post(f"{s.base_url}/chat/completions", headers=headers, json=body,
                           timeout=s.timeout_s)
        except (httpx.TimeoutException, httpx.TransportError) as e:
            last = f"{type(e).__name__}"
            continue
        if r.status_code in RETRY_STATUS:
            last = f"HTTP {r.status_code}: {r.text[:200]}"
            continue
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()
        if not data.get("choices"):
            last = f"no choices: {str(data)[:200]}"
            continue
        usage = data.get("usage") or {}
        text = data["choices"][0]["message"].get("content") or ""
        return text, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
    raise RuntimeError(f"gave up after 4 attempts: {last}")
