"""Configuración centralizada del proyecto.

Reglas de presupuesto: solo recursos gratuitos. El modelo por defecto debe ser
un modelo OpenRouter con sufijo :free. No se incluyen secretos en código.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Settings:
    app_env: str = os.getenv("APP_ENV", "local")
    openrouter_api_key: str = os.getenv("OPENROUTER_API_KEY", "").strip()
    openrouter_base_url: str = os.getenv(
        "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
    ).strip()
    openrouter_model: str = os.getenv(
        "OPENROUTER_MODEL", "meta-llama/llama-3.3-8b-instruct:free"
    ).strip()
    enable_llm: bool = _as_bool(os.getenv("ENABLE_LLM"), True)
    llm_timeout_seconds: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "20"))
    llm_max_retries: int = int(os.getenv("LLM_MAX_RETRIES", "2"))
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.2"))
    trace_dir: str = os.getenv("TRACE_DIR", "traces")

    @property
    def has_api_key(self) -> bool:
        return bool(self.openrouter_api_key)

    @property
    def model_is_free(self) -> bool:
        return self.openrouter_model.endswith(":free")

    @property
    def llm_available(self) -> bool:
        return self.enable_llm and self.has_api_key and self.model_is_free


def get_settings() -> Settings:
    return Settings()


NOT_CALCULABLE = "No calculable con los datos actuales"
PERSONA_DISCLAIMER = (
    "Simulación hipotética de Buyer Persona. No representa investigación real de clientes."
)
PERSONA_NAMES = [
    "Cliente sensible al precio",
    "Cliente profesional / Enterprise",
    "Early Adopter",
]
PRICING_MODELS = ["suscripcion", "pago_por_uso", "freemium"]
MODEL_LABELS = {
    "suscripcion": "Suscripción fija",
    "pago_por_uso": "Pago por uso",
    "freemium": "Freemium",
}
