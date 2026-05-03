# Deployment Plan

## Local MVP

Run everything locally:

```text
frontend dev server -> backend -> python inference script -> optional LLM API
```

Use this first because it is easiest to debug.

## Production-Like Local

Use Docker Compose after the MVP works:

```text
frontend container
backend container
ml_service container
```

The ML service can load the model once at startup instead of loading it per request.

## Cloud Demo

Recommended demo deployment:

- Frontend: Vercel, Netlify, or static hosting.
- Backend: Render, Fly.io, Railway, or a small VPS.
- ML service: GPU machine only if the model needs it; otherwise CPU container for demo.
- Checkpoints: private server volume, object storage, or private Hugging Face repo.

## API Resource Plan

LLM usage is optional and only receives text.

Provider abstraction should support:

- `none`: no-op local normalizer.
- `gemini`: stable small-model option.
- `groq`: fast hosted model option.
- `openrouter`: flexible fallback provider.

Do not hard-code one provider into business logic. Keep provider-specific request code inside the LLM client layer.

## Environment Strategy

- `.env.example` is committed.
- `.env` is local only.
- Real API keys must never be committed.
- Checkpoint paths should be configurable.

