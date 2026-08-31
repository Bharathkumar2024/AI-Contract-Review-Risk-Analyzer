from __future__ import annotations

from typing import Any

import requests

from src.config import DEFAULT_LLM_MODEL, LLM_PROVIDER, OLLAMA_BASE_URL, OLLAMA_MODEL, OPENAI_API_KEY


def llm_provider() -> str:
    provider = LLM_PROVIDER
    if provider == "ollama":
        return "ollama"
    if provider == "openai":
        return "openai"
    return "openai" if OPENAI_API_KEY else "none"


def is_llm_available() -> bool:
    provider = llm_provider()
    if provider == "none":
        return False
    if provider == "openai":
        return bool(OPENAI_API_KEY)
    if provider == "ollama":
        base_url = OLLAMA_BASE_URL.rstrip("/")
        try:
            response = requests.get(f"{base_url}/api/tags", timeout=5)
            if response.status_code != 200:
                return False
            models = response.json().get("models", [])
            configured = OLLAMA_MODEL
            return any(item.get("name") == configured for item in models)
        except (requests.RequestException, ValueError):
            return False
    return False


def generate_text(prompt: str, *, model: str | None = None, system_prompt: str | None = None) -> str:
    provider = llm_provider()

    if provider == "none":
        raise RuntimeError("LLM API key is not configured. Add it to .env.")

    if provider == "ollama":
        base_url = OLLAMA_BASE_URL.rstrip("/")
        payload: dict[str, Any] = {
            "model": model or OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
        }
        if system_prompt:
            payload["system"] = system_prompt
        try:
            response = requests.post(f"{base_url}/api/generate", json=payload, timeout=120)
        except requests.RequestException as exc:
            raise RuntimeError("Local AI service is unavailable. Make sure Ollama is running.") from exc
        if response.status_code != 200:
            if "model" in response.text.lower() and "not found" in response.text.lower():
                raise RuntimeError(f"The configured Ollama model '{payload['model']}' is not available.")
            raise RuntimeError(f"Ollama request failed: {response.text}")
        try:
            data = response.json()
        except ValueError as exc:
            raise RuntimeError("Ollama returned an invalid response.") from exc
        text = data.get("response")
        if not text:
            raise RuntimeError("Ollama returned an empty response.")
        return str(text)

    if provider == "openai":
        if not OPENAI_API_KEY:
            raise RuntimeError("LLM API key is not configured. Add it to .env.")
        from openai import OpenAI

        client = OpenAI(api_key=OPENAI_API_KEY)
        response = client.chat.completions.create(
            model=model or DEFAULT_LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt or "Use only the supplied contract context."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    raise RuntimeError("No supported LLM provider is configured.")
