"""One shared pipeline for every mode."""
from .audio_features import extract_features
from .audio_loader import load_audio
from .suitability_scoring import PROFILES, score


def analyze(data: bytes, filename: str, name: str) -> dict:
    y, sr = load_audio(data, filename)
    features = extract_features(y, sr)
    return {"name": name.strip() or filename, "features": features,
            "scores": {m: score(features, m) for m in PROFILES}}
