import pandas as pd

COLUMNS = ("rms_db", "variation_db", "zcr", "centroid_hz", "bandwidth_hz", "rolloff_hz")


def comparison_table(analyses: list, mode: str) -> pd.DataFrame:
    rows = [{"Location": a["name"],
             **{f"{m} score": r["score"] for m, r in a["scores"].items()},
             **{k: a["features"].get(k) for k in COLUMNS}} for a in analyses]
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values(f"{mode} score", ascending=False, na_position="last", ignore_index=True)


def best_spaces(analyses: list, mode: str) -> list:
    """Names with the top score (ties included)."""
    scored = [(a["name"], a["scores"][mode]["score"]) for a in analyses]
    scored = [x for x in scored if x[1] is not None]
    top = max((s for _, s in scored), default=None)
    return [n for n, s in scored if s == top]
