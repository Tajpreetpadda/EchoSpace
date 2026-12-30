import librosa
import librosa.display
import numpy as np
from matplotlib.figure import Figure


def _axes(title):
    fig = Figure(figsize=(9, 2.8), layout="constrained")
    ax = fig.subplots()
    ax.set_title(title)
    return fig, ax


def waveform(y, sr):
    fig, ax = _axes("Waveform")
    librosa.display.waveshow(y, sr=sr, ax=ax, color="#6c4cf0")
    return fig


def spectrogram(y, sr):
    fig, ax = _axes("Spectrogram (dB relative to peak)")
    db = librosa.amplitude_to_db(np.abs(librosa.stft(y)), ref=np.max)
    img = librosa.display.specshow(db, sr=sr, x_axis="time", y_axis="hz", ax=ax, cmap="magma")
    fig.colorbar(img, ax=ax)
    return fig


def frame_energy(features, sr, hop=512):
    fig, ax = _axes("Frame level over time (dBFS)")
    db = features["frame_db"]
    ax.plot(np.arange(len(db)) * hop / sr, db, color="#6c4cf0")
    ax.set_xlabel("Seconds")
    return fig


def penalties(result):
    fig, ax = _axes("Points lost by feature")
    ax.barh([p["label"] for p in result["parts"]], [p["points_lost"] for p in result["parts"]], color="#8B6CFF")
    ax.invert_yaxis()
    return fig
