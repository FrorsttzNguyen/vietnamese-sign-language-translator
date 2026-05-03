# Vietnamese Sign Language Translator

Vietnamese Sign Language Translator is a long-term project for exploring how video-based sign language translation can support communication accessibility in Vietnamese. The goal is to build a practical system that can receive a Vietnamese Sign Language (VSL) video and return a readable Vietnamese sentence.

This repository is currently an early engineering workbench. It focuses on product flow, API design, frontend interaction, and safe integration boundaries before the final trained model is connected.

## Motivation

Vietnamese Sign Language translation is still an underdeveloped area compared with spoken-language NLP. A useful product should not only run a model, but also provide a clear user flow:

```text
upload video -> run inference -> inspect raw output -> normalize sentence -> show final result
```

This project is intended to grow into a portfolio-quality system for VSL translation, with clean backend/frontend architecture and a future model inference pipeline.

## Current Branch: Vision Baseline MVP

The current implementation is a **Vision LLM baseline**. It is meant for testing, experimentation, and UI/product development.

Current flow:

```text
video -> Gemini vision model -> Vietnamese text
```

This is not the final recognition model. The Vision LLM is used as a temporary baseline so the application can be tested end-to-end while the real VSL checkpoint model is still being prepared.

Use this branch to:

- test video upload UX
- test API orchestration
- inspect Vision LLM behavior on short VSL videos
- compare future checkpoint results against a general vision baseline
- develop the frontend and backend before final inference is ready

## Planned Final Direction

The intended production/research pipeline is:

```text
VSL video
  -> trained VSL checkpoint model
  -> raw Vietnamese text or continuous gloss sequence
  -> sentence normalizer
  -> final Vietnamese sentence
```

The Vision LLM baseline will later become a comparison mode, while the main product path will use our own trained checkpoint model.

## What Is Included

- React + Vite frontend
- FastAPI backend
- Gemini Vision baseline endpoint
- Optional text-normalization service
- Local sample-manifest support
- Clean folders for future ML checkpoints and inference code

## What Is Not Included

This public repository does not include:

- private dataset files
- private VSL videos
- model checkpoints
- API keys
- local planning notes

Those files should stay local or be stored in private infrastructure.

## Tech Stack

- Frontend: React, Vite, TypeScript
- Backend: FastAPI
- Vision baseline: Gemini video understanding
- Future inference: custom VSL checkpoint service

## Run Locally

### Backend

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8080
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://127.0.0.1:5173
```

## Environment

For local UI testing without external API calls:

```env
LLM_ENABLED=false
VISION_LLM_ENABLED=false
```

For Vision LLM baseline testing:

```env
LLM_ENABLED=true
VISION_LLM_ENABLED=true
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash-lite
VISION_LLM_MODEL=gemini-3.1-flash-lite-preview
LLM_API_KEY=your_local_key
```

Do not commit `.env` or API keys.

## Local Samples

Public GitHub does not include videos. To test with local samples, add your own files:

```text
data/samples/videos/ID1.mp4
data/samples/videos/preview/ID1.mp4
data/samples/labels/sample_manifest.csv
```

Manifest schema:

```csv
sample_id,video_filename,preview_video_filename,expected_text,gloss_sequence,label,split,signer,vid,notes
ID1,ID1.mp4,preview/ID1.mp4,Example expected sentence.,EXAMPLE/GLOSS/SEQUENCE,0,0,demo-signer,demo-video,local sample
```

Videos and `sample_manifest.csv` are ignored by git.

## Roadmap

- Add checkpoint inference contract
- Add local ML inference script/service
- Add continuous gloss support
- Add evaluation metrics
- Add model comparison view
- Add Docker-based deployment
- Add public demo once the model and safety limits are ready

## Note

This branch is intentionally experimental. Vision LLM output may be incomplete or inaccurate for VSL because it is not trained specifically for this dataset. The final version will replace the middle inference step with a dedicated checkpoint model.

