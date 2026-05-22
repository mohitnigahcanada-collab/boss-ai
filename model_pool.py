"""Multi-provider LLM fallback chain.

generate(prompt, system="") tries: Groq → NVIDIA (4 models) → Gemini.
Rate limits rotate to the next provider/model; all others bubble up.
"""
from __future__ import annotations

import datetime
import os
import subprocess
from pathlib import Path
from typing import Any

LOG_FILE = Path(__file__).resolve().parent / "boss-system" / "logs" / "model_pool.log"
LOG_FILE.parent.mkdir(parents=True, exist_ok=True)


def _log(msg: str) -> None:
    ts = datetime.datetime.now().isoformat(timespec="seconds")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"[{ts}] {msg}\n")


def _secret_tool(service: str) -> str | None:
    try:
        out = subprocess.run(
            ["secret-tool", "lookup", "service", service],
            capture_output=True, text=True, timeout=5,
        ).stdout.strip()
        return out or None
    except Exception:
        return None


def _groq_key() -> str:
    try:
        from secrets_helper import groq_key
        return groq_key()
    except Exception:
        pass
    val = _secret_tool("groq") or os.environ.get("GROQ_API_KEY", "")
    if not val:
        raise RuntimeError("No Groq key found")
    return val


def _nvidia_key() -> str:
    val = _secret_tool("nvidia") or os.environ.get("NVIDIA_API_KEY", "")
    if not val:
        raise RuntimeError("No NVIDIA key found")
    return val


def _gemini_key() -> str:
    try:
        from secrets_helper import gemini_key
        return gemini_key()
    except Exception:
        pass
    val = _secret_tool("gemini-api") or os.environ.get("GEMINI_API_KEY", "")
    if not val:
        raise RuntimeError("No Gemini key found")
    return val


def _is_rate_limit(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(w in msg for w in ("429", "rate limit", "quota", "too many", "exceeded"))


def _openai_call(base_url: str, api_key: str, model: str, messages: list[dict[str, Any]]) -> str:
    from openai import OpenAI
    client = OpenAI(base_url=base_url, api_key=api_key, max_retries=1)
    resp = client.chat.completions.create(model=model, messages=messages, timeout=60)
    return resp.choices[0].message.content or ""


_NVIDIA_MODELS = [
    "qwen/qwen2.5-coder-32b-instruct",
    "meta/llama-3.3-70b-instruct",
    "deepseek-ai/deepseek-r1",
    "nvidia/llama-3.1-nemotron-70b-instruct",
]


def _try_groq(messages: list[dict[str, Any]]) -> str:
    model = "llama-3.3-70b-versatile"
    _log(f"ATTEMPT groq model={model}")
    result = _openai_call("https://api.groq.com/openai/v1", _groq_key(), model, messages)
    _log(f"SUCCESS groq model={model}")
    return result


def _try_nvidia(messages: list[dict[str, Any]]) -> str:
    key = _nvidia_key()
    for model in _NVIDIA_MODELS:
        _log(f"ATTEMPT nvidia model={model}")
        try:
            result = _openai_call("https://integrate.api.nvidia.com/v1", key, model, messages)
            _log(f"SUCCESS nvidia model={model}")
            return result
        except Exception as exc:
            if _is_rate_limit(exc):
                _log(f"RATE_LIMIT nvidia model={model}: {exc}")
                continue
            raise
    raise RuntimeError("All NVIDIA models rate-limited")


def _try_gemini(messages: list[dict[str, Any]]) -> str:
    from langchain_google_genai import ChatGoogleGenerativeAI
    key = _gemini_key()
    os.environ["GEMINI_API_KEY"] = key
    _log("ATTEMPT gemini model=gemini-2.5-flash")
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=key,
        temperature=0,
        max_retries=1,
    )
    prompt = "\n".join(m["content"] for m in messages)
    result = str(llm.invoke(prompt).content)
    _log("SUCCESS gemini model=gemini-2.5-flash")
    return result


def generate(prompt: str, system: str = "") -> str:
    """Return generated text, rotating providers on rate limits."""
    messages: list[dict[str, Any]] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})

    last_exc: Exception | None = None
    for name, fn in [("groq", _try_groq), ("nvidia", _try_nvidia), ("gemini", _try_gemini)]:
        for attempt in range(2):
            try:
                return fn(messages)
            except Exception as exc:
                _log(f"FAILED {name} attempt={attempt + 1}: {exc}")
                last_exc = exc
                if attempt == 1 or not _is_rate_limit(exc):
                    break
                _log(f"RETRY {name} once before fallback")

    raise RuntimeError(f"All providers failed. Last: {last_exc}") from last_exc
