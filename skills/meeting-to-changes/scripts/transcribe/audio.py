"""Shared helpers: load a recording, cut it at quiet points, format times. Runs offline."""
import os
import subprocess
from pathlib import Path

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"

import numpy as np
import torch

MODELS = Path(os.environ.get("MEETING_MODELS", Path.home() / ".cache/meeting-to-changes/models"))
DEVICE = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"
RATE = 16000
MAX_SECONDS = 25


def load_audio(path):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(RATE),
         "-f", "f32le", "-"],
        check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def split(audio):
    """Cut at the quietest point between 10 and 25 seconds."""
    frame = RATE // 20
    pieces, start = [], 0
    while len(audio) - start > MAX_SECONDS * RATE:
        window = audio[start + 10 * RATE:start + MAX_SECONDS * RATE]
        count = len(window) // frame
        energy = (window[:count * frame].reshape(count, frame) ** 2).mean(axis=1)
        smooth = np.convolve(energy, np.ones(5) / 5, mode="same")
        cut = start + 10 * RATE + int(smooth.argmin()) * frame + frame // 2
        pieces.append((start, cut))
        start = cut
    if len(audio) - start > RATE // 2:
        pieces.append((start, len(audio)))
    return pieces


def stamp(sample):
    s = int(sample / RATE)
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"
