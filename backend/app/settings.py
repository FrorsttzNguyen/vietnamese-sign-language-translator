from functools import lru_cache
from pathlib import Path
from pydantic import BaseModel
import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass


class Settings(BaseModel):
    app_env: str = os.getenv("APP_ENV", "local")
    cors_allowed_origins: list[str] = [
        origin.strip()
        for origin in os.getenv("APP_CORS_ALLOWED_ORIGINS", "http://localhost:5173").split(",")
        if origin.strip()
    ]

    llm_enabled: bool = os.getenv("LLM_ENABLED", "false").lower() == "true"
    llm_provider: str = os.getenv("LLM_PROVIDER", "none")
    llm_model: str = os.getenv("LLM_MODEL", "")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "")
    llm_timeout_ms: int = int(os.getenv("LLM_TIMEOUT_MS", "8000"))
    llm_temperature: float = float(os.getenv("LLM_TEMPERATURE", "0.1"))
    llm_max_output_tokens: int = int(os.getenv("LLM_MAX_OUTPUT_TOKENS", "128"))

    vision_llm_enabled: bool = os.getenv("VISION_LLM_ENABLED", "false").lower() == "true"
    vision_llm_provider: str = os.getenv("VISION_LLM_PROVIDER", "gemini")
    vision_llm_model: str = os.getenv("VISION_LLM_MODEL", "gemini-3.1-flash-lite-preview")
    vision_llm_timeout_ms: int = int(os.getenv("VISION_LLM_TIMEOUT_MS", "60000"))
    vision_llm_max_output_tokens: int = int(os.getenv("VISION_LLM_MAX_OUTPUT_TOKENS", "256"))

    sample_video_dir: Path = Path(os.getenv("SAMPLE_VIDEO_DIR", "data/samples/videos"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
