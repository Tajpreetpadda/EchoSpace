import io
import numpy as np
import pytest
import soundfile as sf
from echospace.audio_features import extract_features
from echospace.audio_loader import SR, AudioError, demo_audio, load_audio


def encode(y, sr, fmt="WAV"):
    b = io.BytesIO()
    sf.write(b, y, sr, format=fmt)
    return b.getvalue()


@pytest.mark.parametrize("fmt", ["WAV", "OGG", "MP3"])
def test_load_stereo_resampled(fmt):
    y = 0.1 * np.random.default_rng(0).standard_normal((88200, 2))
    out, sr = load_audio(encode(y, 44100, fmt), f"a.{fmt.lower()}")
    assert sr == SR and out.ndim == 1 and abs(len(out) / sr - 2) < 0.1


@pytest.mark.parametrize("data,name", [
    (b"", "a.wav"), (b"junk" * 100, "a.wav"), (b"x", "a.txt"),
    (encode(np.zeros(100), SR), "short.wav")])
def test_invalid(data, name):
    with pytest.raises(AudioError):
        load_audio(data, name)


def test_features_of_tone():
    y = 0.5 * np.sin(2 * np.pi * 440 * np.arange(SR * 2) / SR)
    f = extract_features(y, SR)
    assert -11 < f["rms_db"] < -8
    assert 400 < f["centroid_hz"] < 550


def test_silence_and_empty():
    f = extract_features(np.zeros(SR), SR)
    assert f["silent"] and f["centroid_hz"] is None
    with pytest.raises(ValueError):
        extract_features(np.array([]), SR)


def test_demo_loads():
    assert len(load_audio(demo_audio("Fan hum"), "a.wav")[0]) == SR * 5
