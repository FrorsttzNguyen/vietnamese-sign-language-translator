from pathlib import Path

import shutil
from uuid import uuid4

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.app.schemas import NormalizeTextRequest, TranslateResponse, VisionBaselineResponse
from backend.app.services.normalizer import build_normalizer
from backend.app.services.sample_catalog import (
    get_sample,
    infer_sample_id_from_filename,
    list_samples,
    mock_raw_prediction,
    normalize_sample_id,
)
from backend.app.settings import get_settings
from backend.app.services.vision_baseline import GeminiVisionBaseline


settings = get_settings()
app = FastAPI(title="Vietnamese Sign Language Translation MVP", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict:
    return {
        "status": "ok",
        "llm_enabled": settings.llm_enabled,
        "vision_llm_enabled": settings.vision_llm_enabled,
    }


@app.get("/api/samples")
def samples():
    return list_samples(settings.sample_video_dir)


@app.post("/api/normalize-text")
def normalize_text(payload: NormalizeTextRequest):
    normalizer = build_normalizer(settings)
    normalized_text, metadata = normalizer.normalize(payload.raw_text, payload.confidence, payload.gloss_sequence)
    return {
        "raw_text": payload.raw_text,
        "normalized_text": normalized_text,
        "changed": normalized_text != payload.raw_text,
        "normalizer": metadata,
    }


@app.post("/api/translate-sample/{sample_id}", response_model=TranslateResponse)
def translate_sample(sample_id: str):
    key = normalize_sample_id(sample_id)
    try:
        sample = get_sample(key, settings.sample_video_dir)
        raw_text, confidence, gloss_sequence = mock_raw_prediction(key)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown sample ID: {key}") from exc

    normalizer = build_normalizer(settings)
    normalized_text, metadata = normalizer.normalize(raw_text, confidence, gloss_sequence)

    return TranslateResponse(
        sample_id=sample.sample_id,
        raw_text=raw_text,
        normalized_text=normalized_text,
        confidence=confidence,
        model_name="mock_gloss_free_v0",
        latency_ms=25,
        gloss_sequence=gloss_sequence,
        normalizer=metadata,
    )


@app.post("/api/translate-video", response_model=TranslateResponse)
async def translate_video(file: UploadFile = File(...)):
    sample_id = infer_sample_id_from_filename(file.filename or "")
    if sample_id is None:
        raise HTTPException(
            status_code=400,
            detail="This first demo has no real inference model yet. Upload a sample file named like ID1.mp4.",
        )
    return translate_sample(sample_id)


@app.post("/api/vision-baseline", response_model=VisionBaselineResponse)
async def vision_baseline(file: UploadFile = File(...)):
    suffix = Path(file.filename or "sample.mp4").suffix or ".mp4"
    tmp_dir = Path("tmp/uploads")
    tmp_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = tmp_dir / f"{uuid4().hex}{suffix}"
    sample_id = infer_sample_id_from_filename(file.filename or "")
    try:
        with tmp_path.open("wb") as output:
            shutil.copyfileobj(file.file, output)
        return GeminiVisionBaseline(settings).translate_video(tmp_path, sample_id=sample_id)
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass


@app.post("/api/vision-baseline/sample/{sample_id}", response_model=VisionBaselineResponse)
def vision_baseline_sample(sample_id: str):
    key = normalize_sample_id(sample_id)
    try:
        sample = get_sample(key, settings.sample_video_dir)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown sample ID: {key}") from exc

    video_path = settings.sample_video_dir / sample.video_filename
    if not video_path.exists():
        raise HTTPException(status_code=404, detail=f"Missing sample video: {sample.video_filename}")
    return GeminiVisionBaseline(settings).translate_video(video_path, sample_id=sample.sample_id)


sample_video_path = Path("data/samples/videos")
if sample_video_path.exists():
    app.mount("/sample-videos", StaticFiles(directory=sample_video_path), name="sample-videos")

frontend_path = Path("frontend/dist") if Path("frontend/dist").exists() else Path("frontend")
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
