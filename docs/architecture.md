# Architecture

## MVP Architecture

```text
Frontend
  -> Backend API
    -> Local ML inference process
    -> Optional LLM normalizer
    -> JSON response
```

## Components

- `frontend`: video upload and result display.
- `backend`: API, validation, orchestration, error handling.
- `ml/inference`: local model inference entrypoint.
- `prompts`: LLM prompt templates.
- `docs`: API, deployment, and system-design notes.

## Current Decision

Use the existing gloss-free model path first:

```text
video -> raw Vietnamese text
```

Continuous gloss recognition is planned later and must not block the first working product.

## Failure Handling

- If ML inference fails, return a structured inference error.
- If LLM normalization fails, return raw model text with `normalizer.enabled=true` and fallback metadata.
- If LLM is disabled, return raw text as normalized text or conservative no-op output.

