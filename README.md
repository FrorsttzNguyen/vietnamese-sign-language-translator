# Vietnamese Sign Language Translator

Vietnamese Sign Language translation workbench with:

- a React frontend for video upload and result inspection
- a FastAPI backend
- a Gemini vision baseline for quick experimentation
- a text-normalization layer for future model outputs
- a clean boundary for adding a trained checkpoint inference service later

This repository does not include private videos, dataset spreadsheets, checkpoints, API keys, or local planning notes.

## Current Modes

```text
Vision Baseline:
video -> Gemini vision model -> Vietnamese text

Mock Pipeline:
local sample manifest -> mocked raw text -> LLM text normalizer

Future Checkpoint Pipeline:
video -> trained sign-language model -> raw text / gloss sequence -> LLM normalizer
```

## Tech Stack

- Backend: FastAPI
- Frontend: React + Vite + TypeScript
- UI icons: lucide-react
- LLM provider: Gemini by default

## Local Setup

Backend:

```bash
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8080
```

Frontend:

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

Keep `.env` local. Do not commit API keys.

For free/local UI testing without external calls:

```env
LLM_ENABLED=false
VISION_LLM_ENABLED=false
```

For Gemini testing:

```env
LLM_ENABLED=true
VISION_LLM_ENABLED=true
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.5-flash-lite
VISION_LLM_MODEL=gemini-3.1-flash-lite-preview
LLM_API_KEY=your_local_key
```

## Private Local Samples

Public GitHub does not include sample videos. To use local samples, add:

```text
data/samples/videos/ID1.mp4
data/samples/videos/preview/ID1.mp4
data/samples/labels/sample_manifest.csv
```

Use this schema:

```csv
sample_id,video_filename,preview_video_filename,expected_text,gloss_sequence,label,split,signer,vid,notes
ID1,ID1.mp4,preview/ID1.mp4,Example expected sentence.,EXAMPLE/GLOSS/SEQUENCE,0,0,demo-signer,demo-video,local sample
```

`sample_manifest.csv` and videos are ignored by git.

## Public Safety

Before deploying publicly:

- keep Gemini keys in deployment environment variables
- add upload size and duration limits
- add rate limiting
- keep raw/private videos out of persistent storage
- do not deploy an always-on GPU until the checkpoint model is final

