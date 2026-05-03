from pathlib import Path
import csv
import unicodedata

from backend.app.schemas import SampleVideo


def _strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFD", value)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").replace("đ", "d").replace("Đ", "D")


MANIFEST_PATH = Path("data/samples/labels/sample_manifest.csv")


def list_samples(sample_video_dir: Path) -> list[SampleVideo]:
    samples = _load_manifest()
    return [get_sample(sample_id, sample_video_dir, samples=samples) for sample_id in sorted(samples)]


def get_sample(sample_id: str, sample_video_dir: Path, samples: dict[str, dict] | None = None) -> SampleVideo:
    samples = samples or _load_manifest()
    key = normalize_sample_id(sample_id)
    if key not in samples:
        raise KeyError(key)

    item = samples[key]
    filename = item.get("video_filename") or f"{key}.mp4"
    preview_filename = item.get("preview_video_filename") or f"preview/{filename}"
    preview_path = sample_video_dir / preview_filename
    gloss = item.get("gloss_sequence", "")
    return SampleVideo(
        sample_id=key,
        video_filename=filename,
        preview_video_filename=preview_filename if preview_path.exists() else filename,
        sentence=item.get("expected_text", ""),
        gloss_sequence=[part for part in gloss.split("/") if part],
        label=int(item.get("label") or 0),
        split=int(item.get("split") or 0),
        signer=item.get("signer", ""),
        vid=item.get("vid", ""),
        has_video=(sample_video_dir / filename).exists(),
        notes=item.get("notes", ""),
    )


def normalize_sample_id(value: str) -> str:
    cleaned = value.strip().upper().replace(".MP4", "")
    return cleaned if cleaned.startswith("ID") else f"ID{cleaned}"


def infer_sample_id_from_filename(filename: str) -> str | None:
    stem = Path(filename).stem.upper().replace(" ", "")
    for sample_id in _load_manifest():
        if stem.startswith(sample_id):
            return sample_id
    return None


def mock_raw_prediction(sample_id: str) -> tuple[str, float, list[str]]:
    sample = _load_manifest()[normalize_sample_id(sample_id)]
    raw_text = _strip_accents(sample.get("expected_text", ""))
    label = int(sample.get("label") or 0)
    confidence = 0.82 if label == 0 else 0.72
    gloss = sample.get("gloss_sequence", "")
    return raw_text, confidence, [part for part in gloss.split("/") if part]


def _load_manifest() -> dict[str, dict]:
    if not MANIFEST_PATH.exists():
        return {}

    with MANIFEST_PATH.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        samples: dict[str, dict] = {}
        for row in reader:
            sample_id = normalize_sample_id(row.get("sample_id", ""))
            if sample_id:
                samples[sample_id] = row
        return samples
