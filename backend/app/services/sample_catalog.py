from pathlib import Path
from typing import Iterable
import unicodedata

from backend.app.schemas import SampleVideo


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").replace("đ", "d").replace("Đ", "D")


SAMPLES: dict[str, dict] = {
    "ID1": {
        "sentence": "hôm nay trời nắng nóng quá ra đường phải đội nón",
        "gloss": "hiện tại/trời/nắng/nóng nực/đường/ra/mũ/bắt buộc",
        "label": 0,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "normal clear weather sample",
    },
    "ID2": {
        "sentence": "trời nhiều mây có thể sắp mưa to",
        "gloss": "trời/mây/nhiều/mưa/lớn/gần/có thể",
        "label": 0,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "normal short sample",
    },
    "ID3": {
        "sentence": "dự báo thời tiết nói mai có bão nên cẩn thận",
        "gloss": "thời tiết/dự báo/tương lai/bão/có/nên/cẩn thận",
        "label": 1,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "contains fingerspelling: du bao",
    },
    "ID7": {
        "sentence": "trời âm u cả ngày không có chút nắng nào",
        "gloss": "trời/âm u/cả ngày/nắng/không",
        "label": 1,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "contains fingerspelling: am u",
    },
    "ID10": {
        "sentence": "trời mưa phùn không cần che dù nhưng hơi lạnh",
        "gloss": "trời/mưa/phùn/ô dù/che/không cần/nhưng/lạnh",
        "label": 1,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "contains fingerspelling: phun",
    },
    "ID29": {
        "sentence": "mưa phùn làm đường trơn trượt phải đi chậm",
        "gloss": "mưa/phùn/đường/trơn/đi bộ/chậm/bắt buộc",
        "label": 1,
        "split": 0,
        "signer": "SIGNER 2",
        "vid": "VID9",
        "notes": "contains fingerspelling: phun",
    },
}


def list_samples(sample_video_dir: Path) -> list[SampleVideo]:
    return [get_sample(sample_id, sample_video_dir) for sample_id in sorted(SAMPLES)]


def get_sample(sample_id: str, sample_video_dir: Path) -> SampleVideo:
    key = normalize_sample_id(sample_id)
    if key not in SAMPLES:
        raise KeyError(key)

    item = SAMPLES[key]
    filename = f"{key}.mp4"
    preview_filename = f"preview/{key}.mp4"
    preview_path = sample_video_dir / preview_filename
    return SampleVideo(
        sample_id=key,
        video_filename=filename,
        preview_video_filename=preview_filename if preview_path.exists() else filename,
        sentence=item["sentence"],
        gloss_sequence=item["gloss"].split("/"),
        label=item["label"],
        split=item["split"],
        signer=item["signer"],
        vid=item["vid"],
        has_video=(sample_video_dir / filename).exists(),
        notes=item["notes"],
    )


def normalize_sample_id(value: str) -> str:
    cleaned = value.strip().upper().replace(".MP4", "")
    return cleaned if cleaned.startswith("ID") else f"ID{cleaned}"


def infer_sample_id_from_filename(filename: str) -> str | None:
    stem = Path(filename).stem.upper().replace(" ", "")
    for sample_id in SAMPLES:
        if stem.startswith(sample_id):
            return sample_id
    return None


def mock_raw_prediction(sample_id: str) -> tuple[str, float, list[str]]:
    sample = SAMPLES[normalize_sample_id(sample_id)]
    raw_text = _strip_accents(sample["sentence"])
    confidence = 0.82 if sample["label"] == 0 else 0.72
    return raw_text, confidence, sample["gloss"].split("/")
