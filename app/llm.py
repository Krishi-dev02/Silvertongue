"""Thin wrapper around a local Ollama server."""
import os

import httpx

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
MODEL = os.getenv("SILVERTONGUE_MODEL", "llama3.2:3b")


class LLMError(Exception):
    pass


def status() -> dict:
    """Report whether Ollama is reachable and the model is downloaded."""
    try:
        r = httpx.get(f"{OLLAMA_HOST}/api/tags", timeout=3)
        r.raise_for_status()
        names = [m["name"] for m in r.json().get("models", [])]
        ready = MODEL in names or (":" not in MODEL and f"{MODEL}:latest" in names)
        return {"ollama": True, "model": MODEL, "model_ready": ready}
    except Exception:
        return {"ollama": False, "model": MODEL, "model_ready": False}


def chat(messages: list[dict], temperature: float = 0.7) -> str:
    try:
        r = httpx.post(
            f"{OLLAMA_HOST}/api/chat",
            json={
                "model": MODEL,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temperature},
            },
            timeout=120,
        )
        r.raise_for_status()
        return r.json()["message"]["content"]
    except (httpx.HTTPError, KeyError, ValueError) as e:
        raise LLMError(
            f"Could not get a reply from Ollama at {OLLAMA_HOST} (model {MODEL}). "
            f"Is Ollama running and the model pulled? ({e})"
        ) from e
