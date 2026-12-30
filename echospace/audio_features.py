"""Frame-level acoustic features."""
import librosa
import numpy as np

FRAME, HOP = 2048, 512
SILENCE_RMS = 1e-5  # about -100 dBFS


def extract_features(y: np.ndarray, sr: int) -> dict:
    y = np.nan_to_num(np.asarray(y, dtype=np.float32))
    if y.size == 0:
        raise ValueError("No audio samples.")
    rms = librosa.feature.rms(y=y, frame_length=FRAME, hop_length=HOP)[0]
    db = 20 * np.log10(np.maximum(rms, SILENCE_RMS))
    silent = bool(np.sqrt(np.mean(y**2)) <= SILENCE_RMS)
    out = {
        "duration_s": y.size / sr,
        "silent": silent,
        "clipped_fraction": float(np.mean(np.abs(y) >= 0.999)),
        "rms_db": float(np.median(db)),
        "variation_db": float(np.percentile(db, 90) - np.percentile(db, 10)),
        "frame_db": db,
    }
    keys = ("zcr", "centroid_hz", "bandwidth_hz", "rolloff_hz")
    if silent:
        return out | {k: None for k in keys}
    kw = dict(y=y, sr=sr, n_fft=FRAME, hop_length=HOP)
    frames = (
        librosa.feature.zero_crossing_rate(y, frame_length=FRAME, hop_length=HOP),
        librosa.feature.spectral_centroid(**kw),
        librosa.feature.spectral_bandwidth(**kw),
        librosa.feature.spectral_rolloff(**kw, roll_percent=0.85),
    )
    active = rms > SILENCE_RMS
    for key, values in zip(keys, frames):
        out[key] = float(np.mean(values[0][active[: values.shape[1]]]))
    return out
