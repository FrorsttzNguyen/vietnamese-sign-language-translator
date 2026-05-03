# AGENTS.md

## Project

Vietnamese Sign Language Translator is a long-term project for translating Vietnamese Sign Language (VSL) videos into readable Vietnamese sentences.

The target product pipeline is:

```text
VSL video -> trained VSL checkpoint model -> raw text or gloss sequence -> sentence normalizer -> final Vietnamese sentence
```

The current experimental branch may use a Vision LLM baseline. Treat that as a temporary comparison/demo path, not the final recognition model.

## Repository Rules

- Do not commit `.env`, API keys, credentials, private paths, raw/private videos, dataset spreadsheets, or model checkpoints.
- Do not add private dataset labels directly into source code.
- Keep sample videos and local manifests ignored unless they are explicitly synthetic/public-safe.
- Keep model and LLM providers behind replaceable interfaces.
- The app must work with external LLM calls disabled.
- Prefer small, reviewable changes.

## Structure

Expected high-level structure:

```text
backend/     FastAPI API and orchestration
frontend/    React/Vite client
ml/          future inference scripts/services/config placeholders
data/        ignored local/private data placeholders
docs/        public architecture/API notes
```

## Backend

- Use FastAPI and Pydantic schemas for API boundaries.
- Keep routing, services, settings, and provider clients separated.
- Validate uploads by size/type before expensive processing.
- Use timeouts and fallback behavior around external API calls.
- Never log API keys, private video paths, or raw secrets.

Useful commands:

```bash
python3 -m compileall backend
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8080
```

## Frontend

- Use React + Vite + TypeScript.
- Keep the UI clear about which mode is running:
  - Vision LLM baseline
  - mock/local sample path
  - future checkpoint inference path
- Show loading, error, empty, and result states.
- Do not imply the Vision LLM baseline is the final trained model.

Useful commands:

```bash
cd frontend
npm run build
npm run dev
```

## Future Checkpoint Integration

When the trained model is ready, add it as a separate inference boundary first:

```text
backend -> inference script/service -> JSON result
```

Expected future inference output:

```json
{
  "raw_text": "...",
  "gloss_sequence": [],
  "confidence": 0.0,
  "model_name": "vsl_checkpoint_v1",
  "latency_ms": 0
}
```

Do not mix checkpoint inference code with LLM provider code.

## Done Means

- Relevant build/check commands pass.
- Public docs stay truthful and do not leak private data.
- `.env.example` is updated when config changes.
- No private data, videos, checkpoints, or secrets are staged.

