from __future__ import annotations

import json
from datetime import date

import httpx

from app.core.config import get_settings
from app.schemas.ai import ExtractionResult
from app.services.ai.demo_extractor import extract_demo
from app.services.ai.prompts import EXTRACTION_SYSTEM_PROMPT


class AIProvider:
    def extract(self, text: str, language: str | None = None) -> tuple[ExtractionResult, str, str]:
        raise NotImplementedError

    def transcribe(self, audio_bytes: bytes, filename: str, content_type: str) -> tuple[str, str, str]:
        raise NotImplementedError

    def summarize(self, facts: dict, language: str = "en") -> tuple[str, str]:
        raise NotImplementedError


class DemoProvider(AIProvider):
    def extract(self, text: str, language: str | None = None) -> tuple[ExtractionResult, str, str]:
        result = extract_demo(text)
        if language:
            result.language = language if language in {"en", "hi", "mixed"} else result.language
        return result, "demo", "Demo mode: rule-based fallback (no live AI API)"

    def transcribe(self, audio_bytes: bytes, filename: str, content_type: str) -> tuple[str, str, str]:
        _ = audio_bytes, content_type
        return (
            "",
            "demo",
            "Demo mode: speech-to-text API is not configured. Type the message or use a sample instruction. "
            f"Received audio file '{filename}'.",
        )

    def summarize(self, facts: dict, language: str = "en") -> tuple[str, str]:
        sales = facts.get("today_sales_formatted", "₹0.00")
        orders = facts.get("today_orders", 0)
        pending = facts.get("pending_orders", 0)
        low = facts.get("low_stock_count", 0)
        outstanding = facts.get("outstanding_formatted", "₹0.00")
        if language == "hi":
            text = (
                f"आज की बिक्री {sales} है, {orders} ऑर्डर आए, {pending} ऑर्डर लंबित हैं, "
                f"{low} उत्पाद कम स्टॉक में हैं, और ग्राहकों पर कुल {outstanding} बकाया है।"
            )
        else:
            text = (
                f"Today's sales are {sales} across {orders} orders. "
                f"{pending} orders are still pending. {low} product{'s' if low != 1 else ''} {'are' if low != 1 else 'is'} low on stock. "
                f"Customers currently owe {outstanding}."
            )
        return text, "demo"


class OpenAICompatibleProvider(AIProvider):
    def __init__(self) -> None:
        self.settings = get_settings()
        self.fallback = DemoProvider()

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self.settings.openai_api_key}",
            "Content-Type": "application/json",
        }

    def extract(self, text: str, language: str | None = None) -> tuple[ExtractionResult, str, str]:
        payload = {
            "model": self.settings.openai_model,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "today": date.today().isoformat(),
                            "preferred_language": language or "auto",
                            "message": text,
                        }
                    ),
                },
            ],
        }
        try:
            with httpx.Client(timeout=self.settings.ai_timeout_seconds) as client:
                response = client.post(
                    f"{self.settings.openai_base_url.rstrip('/')}/chat/completions",
                    headers=self._headers(),
                    json=payload,
                )
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            result = ExtractionResult.model_validate(data)
            return result, "live", "Live AI provider"
        except Exception:
            result, _, _ = self.fallback.extract(text, language)
            return (
                result,
                "demo",
                "Live AI request failed. Showing labeled demo fallback instead of a live model result.",
            )

    def transcribe(self, audio_bytes: bytes, filename: str, content_type: str) -> tuple[str, str, str]:
        try:
            with httpx.Client(timeout=self.settings.ai_timeout_seconds) as client:
                response = client.post(
                    f"{self.settings.openai_base_url.rstrip('/')}/audio/transcriptions",
                    headers={"Authorization": f"Bearer {self.settings.openai_api_key}"},
                    files={"file": (filename, audio_bytes, content_type)},
                    data={"model": self.settings.whisper_model},
                )
                response.raise_for_status()
                text = response.json().get("text", "").strip()
            if not text:
                raise ValueError("Empty transcription")
            return text, "live", "Live speech-to-text provider"
        except Exception:
            return self.fallback.transcribe(audio_bytes, filename, content_type)

    def summarize(self, facts: dict, language: str = "en") -> tuple[str, str]:
        prompt = (
            "Summarize these shop statistics in 2-3 sentences. "
            "Use only the numbers provided. Do not invent figures.\n"
            f"Language: {language}\nFacts: {json.dumps(facts)}"
        )
        try:
            with httpx.Client(timeout=self.settings.ai_timeout_seconds) as client:
                response = client.post(
                    f"{self.settings.openai_base_url.rstrip('/')}/chat/completions",
                    headers=self._headers(),
                    json={
                        "model": self.settings.openai_model,
                        "temperature": 0.2,
                        "messages": [
                            {"role": "system", "content": "You explain shop numbers. Never invent data."},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                response.raise_for_status()
                text = response.json()["choices"][0]["message"]["content"].strip()
            return text, "live"
        except Exception:
            text, _ = self.fallback.summarize(facts, language)
            return text, "demo"


def get_provider() -> AIProvider:
    settings = get_settings()
    if settings.live_ai_enabled:
        return OpenAICompatibleProvider()
    return DemoProvider()
