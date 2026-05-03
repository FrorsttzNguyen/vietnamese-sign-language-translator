from __future__ import annotations

import json
import ssl
import urllib.error
import urllib.request

import certifi

from backend.app.schemas import NormalizerMetadata
from backend.app.settings import Settings


PROMPT = """You are a Vietnamese sentence normalizer for a sign-language translation app.

Input is raw Vietnamese text predicted by a machine learning model.
Fix spelling, capitalization, punctuation, and grammar.
Make the sentence natural Vietnamese.
Preserve the original meaning.
Do not add new facts.
Do not infer missing details.
If the input is unclear, keep the output short and conservative.

Return strict JSON only:
{
  "normalized_text": "...",
  "changed": true,
  "confidence": "low|medium|high"
}
"""


class SentenceNormalizer:
    def normalize(self, raw_text: str, confidence: float | None = None, gloss_sequence: list[str] | None = None) -> tuple[str, NormalizerMetadata]:
        raise NotImplementedError


class NoOpSentenceNormalizer(SentenceNormalizer):
    def __init__(self, settings: Settings):
        self.settings = settings

    def normalize(self, raw_text: str, confidence: float | None = None, gloss_sequence: list[str] | None = None) -> tuple[str, NormalizerMetadata]:
        return raw_text, NormalizerMetadata(
            enabled=False,
            provider=self.settings.llm_provider,
            model=self.settings.llm_model,
            fallback=True,
        )


class LlmSentenceNormalizer(SentenceNormalizer):
    def __init__(self, settings: Settings):
        self.settings = settings

    def normalize(self, raw_text: str, confidence: float | None = None, gloss_sequence: list[str] | None = None) -> tuple[str, NormalizerMetadata]:
        if not self.settings.llm_enabled or not self.settings.llm_api_key:
            return NoOpSentenceNormalizer(self.settings).normalize(raw_text, confidence, gloss_sequence)

        try:
            if self.settings.llm_provider == "gemini":
                normalized = self._call_gemini(raw_text, confidence, gloss_sequence)
            elif self.settings.llm_provider in {"groq", "openrouter"}:
                normalized = self._call_openai_compatible(raw_text, confidence, gloss_sequence)
            else:
                normalized = raw_text
            return normalized, NormalizerMetadata(
                enabled=True,
                provider=self.settings.llm_provider,
                model=self.settings.llm_model,
            )
        except Exception as exc:
            error = exc.__class__.__name__
            if isinstance(exc, urllib.error.URLError):
                error = f"URLError: {exc.reason}"
            return raw_text, NormalizerMetadata(
                enabled=True,
                provider=self.settings.llm_provider,
                model=self.settings.llm_model,
                fallback=True,
                error=error,
            )

    def _user_payload(self, raw_text: str, confidence: float | None, gloss_sequence: list[str] | None) -> str:
        return json.dumps(
            {
                "raw_text": raw_text,
                "model_confidence": confidence,
                "gloss_sequence": gloss_sequence or [],
            },
            ensure_ascii=False,
        )

    def _call_gemini(self, raw_text: str, confidence: float | None, gloss_sequence: list[str] | None) -> str:
        model = self.settings.llm_model or "gemini-2.5-flash-lite"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.settings.llm_api_key}"
        body = {
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": f"{PROMPT}\n\nInput JSON:\n{self._user_payload(raw_text, confidence, gloss_sequence)}"}],
                }
            ],
            "generationConfig": {
                "temperature": self.settings.llm_temperature,
                "maxOutputTokens": self.settings.llm_max_output_tokens,
                "responseMimeType": "application/json",
            },
        }
        data = self._post_json(url, body, headers={})
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return self._extract_normalized_text(text)

    def _call_openai_compatible(self, raw_text: str, confidence: float | None, gloss_sequence: list[str] | None) -> str:
        if self.settings.llm_provider == "groq":
            base_url = self.settings.llm_base_url or "https://api.groq.com/openai/v1"
            model = self.settings.llm_model or "llama-3.1-8b-instant"
        else:
            base_url = self.settings.llm_base_url or "https://openrouter.ai/api/v1"
            model = self.settings.llm_model

        url = f"{base_url.rstrip('/')}/chat/completions"
        body = {
            "model": model,
            "temperature": self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_output_tokens,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": self._user_payload(raw_text, confidence, gloss_sequence)},
            ],
        }
        data = self._post_json(
            url,
            body,
            headers={
                "Authorization": f"Bearer {self.settings.llm_api_key}",
                "Content-Type": "application/json",
            },
        )
        text = data["choices"][0]["message"]["content"]
        return self._extract_normalized_text(text)

    def _post_json(self, url: str, body: dict, headers: dict[str, str]) -> dict:
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json", **headers},
            method="POST",
        )
        timeout = self.settings.llm_timeout_ms / 1000
        context = ssl.create_default_context(cafile=certifi.where())
        try:
            with urllib.request.urlopen(request, timeout=timeout, context=context) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"LLM HTTP {exc.code}: {detail[:200]}") from exc

    def _extract_normalized_text(self, value: str) -> str:
        parsed = json.loads(value)
        normalized = parsed.get("normalized_text")
        if not isinstance(normalized, str) or not normalized.strip():
            raise ValueError("missing normalized_text")
        return normalized.strip()


def build_normalizer(settings: Settings) -> SentenceNormalizer:
    if settings.llm_enabled:
        return LlmSentenceNormalizer(settings)
    return NoOpSentenceNormalizer(settings)
