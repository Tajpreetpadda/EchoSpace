"""Explanations and advice derived from the score breakdown."""
ADVICE = {
    "rms_db": "The background level is high. Turn off fans or appliances, close windows, or pick a quieter time.",
    "variation_db": "The level changes a lot. Avoid traffic, doors and passing conversations, then record again.",
    "zcr": "The signal changes sign often, which can come with hiss. Listen back for hiss or rustling.",
    "centroid_hz": "Energy leans toward high frequencies. Listen for hiss or whine and try another mic position.",
    "bandwidth_hz": "Sound is spread over a wide frequency range. Try a spot further from mixed sound sources.",
    "rolloff_hz": "There is considerable high-frequency energy. Check for electronic or ventilation noise.",
}


def explain(result: dict, features: dict, mode: str) -> dict:
    if result["score"] is None:
        return {"verdict": "Cannot assess: the recording is silent or lacks a level reading.",
                "reasons": [], "advice": ["Check the microphone is not muted and record again."]}
    s = result["score"]
    word = "Well suited" if s >= 75 else "Usable with care" if s >= 50 else "Poorly suited"
    ranked = sorted(result["parts"], key=lambda x: -x["points_lost"])
    reasons = [f"{x['label']} cost {x['points_lost']:.1f} points." for x in ranked]
    advice = [ADVICE[x["key"]] for x in ranked if x["points_lost"] >= 5][:3]
    if features.get("clipped_fraction", 0) > 0.001:
        advice.insert(0, "The recording clips. Lower the input gain and record again before trusting the score.")
    if features.get("duration_s", 99) < 5:
        advice.append("This clip is short. Use 10 to 30 seconds for a steadier estimate.")
    return {"verdict": f"{word} for {mode.lower()} use (experimental estimate).",
            "reasons": reasons, "advice": advice or ["No major issues detected. Do a short test take."]}
