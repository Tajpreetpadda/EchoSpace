"""Transparent weighted-penalty scoring. Experimental, not validated."""
import math

# feature: (value with no penalty, value with full penalty, label)
RANGES = {
    "rms_db": (-60, -20, "Background level"),
    "variation_db": (3, 20, "Level fluctuation"),
    "zcr": (0.03, 0.25, "Zero-crossing rate"),
    "centroid_hz": (800, 4000, "Spectral centroid"),
    "bandwidth_hz": (800, 3500, "Spectral bandwidth"),
    "rolloff_hz": (1500, 8000, "Spectral rolloff"),
}
# Weights follow the order of RANGES and sum to 1.
PROFILES = {
    "Creator": (.40, .25, .08, .12, .07, .08),
    "Music": (.35, .20, .05, .15, .15, .10),
    "Study": (.50, .35, .03, .05, .03, .04),
    "Meeting": (.50, .30, .08, .05, .03, .04),
}


def penalty(value, low, high):
    if value is None or not math.isfinite(value):
        return None
    return min(1.0, max(0.0, (value - low) / (high - low)))


def score(features: dict, mode: str) -> dict:
    if mode not in PROFILES:
        raise ValueError(f"Unknown mode: {mode}")
    parts = []
    for (key, (low, high, label)), weight in zip(RANGES.items(), PROFILES[mode]):
        p = penalty(features.get(key), low, high)
        level = features.get("rms_db")
        # Spectral shape matters less when the sound is very faint.
        if p is not None and key not in ("rms_db", "variation_db") and penalty(level, -60, -40) is not None:
            p *= penalty(level, -60, -40)
        if p is not None:
            parts.append({"key": key, "label": label, "weight": weight, "penalty": p})
    used = sum(x["weight"] for x in parts)
    # Level is essential; silence means there is nothing to assess.
    if features.get("silent") or not any(x["key"] == "rms_db" for x in parts):
        return {"score": None, "parts": [], "coverage": 0.0}
    for x in parts:
        x["points_lost"] = 100 * x["weight"] * x["penalty"] / used
    total = 100 - sum(x["points_lost"] for x in parts)
    return {"score": round(min(100, max(0, total)), 1), "parts": parts, "coverage": used}
