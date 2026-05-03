# API Contract

## POST /api/translate-video

Translates one sign-language video into Vietnamese text.

Request:

```http
POST /api/translate-video
Content-Type: multipart/form-data
```

Form fields:

```text
file: video file
```

Success response:

```json
{
  "raw_text": "toi muon hoc lap trinh",
  "normalized_text": "Tôi muốn học lập trình.",
  "confidence": 0.74,
  "model_name": "gloss_free_v1",
  "latency_ms": 1800,
  "normalizer": {
    "enabled": false,
    "provider": "none",
    "model": ""
  }
}
```

Error response:

```json
{
  "error": {
    "code": "INVALID_VIDEO",
    "message": "Uploaded file must be a supported video type."
  }
}
```

## POST /api/normalize-text

Normalizes raw model text without video. Useful for Phase 1 development.

Request:

```json
{
  "raw_text": "toi muon hoc lap trinh",
  "confidence": 0.74,
  "model_name": "gloss_free_v1"
}
```

Response:

```json
{
  "raw_text": "toi muon hoc lap trinh",
  "normalized_text": "Tôi muốn học lập trình.",
  "changed": true,
  "normalizer_confidence": "high"
}
```

