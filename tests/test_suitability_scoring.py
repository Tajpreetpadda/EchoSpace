import pytest
from echospace.suitability_scoring import PROFILES, RANGES, score

BEST = {k: v[0] for k, v in RANGES.items()}
WORST = {k: v[1] for k, v in RANGES.items()}


@pytest.mark.parametrize("mode", PROFILES)
def test_bounds_and_weights(mode):
    assert sum(PROFILES[mode]) == pytest.approx(1)
    assert score(BEST, mode)["score"] == 100
    assert score(WORST, mode)["score"] == 0
    assert score({k: 1e9 for k in RANGES}, mode)["score"] == 0


def test_formula_and_distinct_profiles():
    f = BEST | {"rms_db": -40}
    assert score(f, "Creator")["score"] == 80
    assert len({score(f, m)["score"] for m in PROFILES}) >= 3


def test_missing_and_invalid():
    f = WORST | {"zcr": None, "centroid_hz": float("nan")}
    assert score(f, "Music")["score"] == 0
    assert score({}, "Music")["score"] is None
    assert score(BEST | {"silent": True}, "Study")["score"] is None
    with pytest.raises(ValueError):
        score(BEST, "Gaming")
