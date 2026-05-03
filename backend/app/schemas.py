from pydantic import BaseModel, Field


class SampleVideo(BaseModel):
    sample_id: str
    video_filename: str
    preview_video_filename: str
    sentence: str
    gloss_sequence: list[str]
    label: int
    split: int
    signer: str
    vid: str
    has_video: bool
    notes: str = ""


class NormalizeTextRequest(BaseModel):
    raw_text: str = Field(min_length=1)
    confidence: float | None = None
    model_name: str = "mock_gloss_free_v0"
    gloss_sequence: list[str] | None = None


class NormalizerMetadata(BaseModel):
    enabled: bool
    provider: str
    model: str
    fallback: bool = False
    error: str | None = None


class TranslateResponse(BaseModel):
    sample_id: str | None = None
    raw_text: str
    normalized_text: str
    confidence: float
    model_name: str
    latency_ms: int
    gloss_sequence: list[str] = []
    normalizer: NormalizerMetadata


class VisionBaselineResponse(BaseModel):
    sample_id: str | None = None
    vision_text: str
    normalized_text: str
    confidence: str
    model_name: str
    provider: str
    fallback: bool = False
    error: str | None = None


class ApiError(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ApiError
