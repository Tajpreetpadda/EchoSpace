"""Validate and decode uploads in memory."""
import io
from pathlib import Path
import librosa
import numpy as np
import soundfile as sf

SR = 22050
MAX_BYTES = 20 * 1024 * 1024
MIN_SECONDS, MAX_SECONDS = 1.0, 300.0
FORMATS = ("wav", "mp3", "ogg")


class AudioError(ValueError):
    """A problem the user can fix."""


def load_audio(data: bytes, filename: str):
    if Path(filename).suffix.lower().lstrip(".") not in FORMATS:
        raise AudioError("Unsupported format. Upload a WAV, MP3 or OGG file.")
    if not data:
        raise AudioError("The file is empty.")
    if len(data) > MAX_BYTES:
        raise AudioError("The file is larger than 20 MB.")
    try:
        with sf.SoundFile(io.BytesIO(data)) as f:
            sr = f.samplerate
            if f.frames / sr > MAX_SECONDS:
                raise AudioError("Use a recording of 5 minutes or less.")
            y = f.read(dtype="float32", always_2d=True).mean(axis=1)
    except AudioError:
        raise
    except Exception as exc:
        raise AudioError("Could not decode the file. It may be corrupted.") from exc
    if len(y) < MIN_SECONDS * sr:
        raise AudioError("Record at least 1 second (10 to 30 is better).")
    if not np.isfinite(y).all():
        raise AudioError("The file contains invalid sample values.")
    if sr != SR:
        y = librosa.resample(y, orig_sr=sr, target_sr=SR)
    return y, SR


def demo_audio(kind: str, seconds: float = 5.0) -> bytes:
    """Synthetic WAV: 'Quiet room', 'Fan hum' or 'Busy area'."""
    rng = np.random.default_rng(7)
    t = np.arange(int(SR * seconds)) / SR
    noise = rng.standard_normal(len(t))
    if kind == "Quiet room":
        y = 0.002 * noise
    elif kind == "Fan hum":
        y = 0.04 * np.sin(2 * np.pi * 120 * t) + 0.008 * noise
    else:
        y = noise * (0.03 + 0.2 * (np.sin(2 * np.pi * 0.7 * t) > 0.3))
    out = io.BytesIO()
    sf.write(out, np.clip(y, -1, 1), SR, format="WAV")
    return out.getvalue()
