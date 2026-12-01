"""Cliente LLM gratuito con fallback.

- Usa OpenRouter solo con modelos :free.
- Timeout, reintentos limitados, manejo de errores.
- Si no hay API o falla, devuelve None para activar fallback local.
"""

from __future__ import annotations

import time
from typing import Any

import requests

from .config import get_settings


class LLMClient:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def status(self) -> dict[str, Any]:
        s = self.settings
        return {
            "enabled": s.enable_llm,
            "has_api_key": s.has_api_key,
            "model": s.openrouter_model,
            "model_is_free": s.model_is_free,
            "available": s.llm_available,
            "base_url": s.openrouter_base_url,
        }

    def chat(self, system_prompt: str, user_prompt: str) -> str | None:
        s = self.settings
        if not s.llm_available:
            return None

        url = f"{s.openrouter_base_url.rstrip('/')}/chat/completions"
        headers = {
            "Authorization": f"Bearer {s.openrouter_api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost",
            "X-Title": "Pricing War-Gamer",
        }
        payload = {
            "model": s.openrouter_model,
            "temperature": s.llm_temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }

        last_error: Exception | None = None
        attempts = max(1, s.llm_max_retries + 1)
        for attempt in range(attempts):
            try:
                resp = requests.post(url, headers=headers, json=payload, timeout=s.llm_timeout_seconds)
                if resp.status_code == 429:
                    time.sleep(min(2 * (attempt + 1), 5))
                    last_error = RuntimeError("Rate limit de API gratuita.")
                    continue
                resp.raise_for_status()
                data = resp.json()
                choices = data.get("choices", [])
                if not choices:
                    return None
                message = choices[0].get("message", {})
                content = message.get("content", "")
                if isinstance(content, list):
                    # some providers return structured content
                    content = "\n".join(
                        part.get("text", "") for part in content if isinstance(part, dict)
                    )
                content = str(content).strip()
                return content or None
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                if attempt < attempts - 1:
                    time.sleep(1 + attempt)
        # Fallback: caller will use local mode
        _ = last_error
        return None
