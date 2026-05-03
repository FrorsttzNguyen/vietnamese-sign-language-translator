from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json
import mimetypes
import ssl
import time
import urllib.error
import urllib.parse
import urllib.request

import certifi

from backend.app.schemas import VisionBaselineResponse
from backend.app.settings import Settings


VISION_PROMPT = """You are a cautious vision baseline for a Vietnamese sign-language translation MVP.

Analyze the uploaded short sign-language video and return your best Vietnamese sentence.

Rules:
- This is a baseline demo, not the final trained model.
- Return Vietnamese text only in the JSON field `vision_text`.
- If you are unsure, return a short conservative sentence.
- Do not invent details that are not visible.
- Do not explain outside JSON.

Return strict JSON:
{
  "vision_text": "...",
  "confidence": "low|medium|high"
}
"""


@dataclass
class UploadedFileRef:
    name: str
    uri: str
    mime_type: str


class GeminiVisionBaseline:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.context = ssl.create_default_context(cafile=certifi.where())

    def translate_video(self, video_path: Path, sample_id: str | None = None) -> VisionBaselineResponse:
        if not self.settings.vision_llm_enabled:
            return self._fallback(sample_id, "Vision baseline is disabled.")
        if self.settings.vision_llm_provider != "gemini":
            return self._fallback(sample_id, "Only Gemini vision baseline is implemented.")
        if not self.settings.llm_api_key:
            return self._fallback(sample_id, "Missing Gemini API key.")

        try:
            uploaded = self._upload_file(video_path)
            self._wait_until_active(uploaded.name)
            result = self._generate(uploaded)
            return VisionBaselineResponse(
                sample_id=sample_id,
                vision_text=result["vision_text"],
                normalized_text=result["vision_text"],
                confidence=result["confidence"],
                model_name=self.settings.vision_llm_model,
                provider="gemini",
            )
        except Exception as exc:
            return self._fallback(sample_id, self._error_message(exc))

    def _upload_file(self, video_path: Path) -> UploadedFileRef:
        mime_type = mimetypes.guess_type(video_path.name)[0] or "video/mp4"
        size = video_path.stat().st_size
        start_url = f"https://generativelanguage.googleapis.com/upload/v1beta/files?key={self.settings.llm_api_key}"
        metadata = json.dumps({"file": {"display_name": video_path.name}}).encode("utf-8")
        request = urllib.request.Request(
            start_url,
            data=metadata,
            headers={
                "X-Goog-Upload-Protocol": "resumable",
                "X-Goog-Upload-Command": "start",
                "X-Goog-Upload-Header-Content-Length": str(size),
                "X-Goog-Upload-Header-Content-Type": mime_type,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        timeout = self.settings.vision_llm_timeout_ms / 1000
        with urllib.request.urlopen(request, timeout=timeout, context=self.context) as response:
            upload_url = response.headers["X-Goog-Upload-URL"]

        with video_path.open("rb") as file:
            upload_request = urllib.request.Request(
                upload_url,
                data=file.read(),
                headers={
                    "Content-Length": str(size),
                    "X-Goog-Upload-Offset": "0",
                    "X-Goog-Upload-Command": "upload, finalize",
                },
                method="POST",
            )
        with urllib.request.urlopen(upload_request, timeout=timeout, context=self.context) as response:
            body = json.loads(response.read().decode("utf-8"))
        file_ref = body["file"]
        return UploadedFileRef(name=file_ref["name"], uri=file_ref["uri"], mime_type=file_ref.get("mimeType", mime_type))

    def _wait_until_active(self, file_name: str) -> None:
        encoded_name = urllib.parse.quote(file_name, safe="/")
        url = f"https://generativelanguage.googleapis.com/v1beta/{encoded_name}?key={self.settings.llm_api_key}"
        timeout = self.settings.vision_llm_timeout_ms / 1000
        deadline = time.time() + timeout
        while time.time() < deadline:
            request = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(request, timeout=timeout, context=self.context) as response:
                body = json.loads(response.read().decode("utf-8"))
            state = body.get("state")
            if state in {"ACTIVE", "SUCCEEDED"}:
                return
            if state == "FAILED":
                raise RuntimeError("Gemini file processing failed.")
            time.sleep(1)
        raise TimeoutError("Gemini file processing timed out.")

    def _generate(self, uploaded: UploadedFileRef) -> dict:
        model = self.settings.vision_llm_model
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={self.settings.llm_api_key}"
        body = {
            "contents": [
                {
                    "role": "user",
                    "parts": [
                        {"text": VISION_PROMPT},
                        {"fileData": {"mimeType": uploaded.mime_type, "fileUri": uploaded.uri}},
                    ],
                }
            ],
            "generationConfig": {
                "temperature": 0.1,
                "maxOutputTokens": self.settings.vision_llm_max_output_tokens,
                "responseMimeType": "application/json",
            },
        }
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        timeout = self.settings.vision_llm_timeout_ms / 1000
        with urllib.request.urlopen(request, timeout=timeout, context=self.context) as response:
            data = json.loads(response.read().decode("utf-8"))
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        parsed = json.loads(text)
        vision_text = parsed.get("vision_text")
        confidence = parsed.get("confidence", "low")
        if not isinstance(vision_text, str) or not vision_text.strip():
            raise ValueError("missing vision_text")
        if confidence not in {"low", "medium", "high"}:
            confidence = "low"
        return {"vision_text": vision_text.strip(), "confidence": confidence}

    def _fallback(self, sample_id: str | None, error: str) -> VisionBaselineResponse:
        return VisionBaselineResponse(
            sample_id=sample_id,
            vision_text="",
            normalized_text="",
            confidence="low",
            model_name=self.settings.vision_llm_model,
            provider=self.settings.vision_llm_provider,
            fallback=True,
            error=error,
        )

    def _error_message(self, exc: Exception) -> str:
        if isinstance(exc, urllib.error.HTTPError):
            detail = exc.read().decode("utf-8", errors="ignore")
            return f"HTTP {exc.code}: {detail[:300]}"
        if isinstance(exc, urllib.error.URLError):
            return f"URLError: {exc.reason}"
        return f"{exc.__class__.__name__}: {exc}"

