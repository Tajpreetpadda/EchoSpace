from echospace.acoustic_analysis import analyze
from echospace.audio_loader import demo_audio
from echospace.recommendations import explain
from echospace.suitability_scoring import PROFILES


def test_all_modes_and_ordering():
    quiet = analyze(demo_audio("Quiet room"), "q.wav", "Q")
    busy = analyze(demo_audio("Busy area"), "b.wav", "B")
    for mode in PROFILES:
        assert quiet["scores"][mode]["score"] > busy["scores"][mode]["score"]
        info = explain(busy["scores"][mode], busy["features"], mode)
        assert info["reasons"] and info["advice"]
