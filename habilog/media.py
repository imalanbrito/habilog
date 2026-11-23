"""Audio extraction with ffmpeg (any video or audio file -> 16 kHz mono WAV)."""
from __future__ import annotations

import subprocess
import wave

import numpy as np


def to_wav(src: str, out: str, track: int | None = None) -> str:
    """Convert `src` (mp4, mov, m4a, ogg voice note...) to 16 kHz mono PCM WAV.

    `track` selects an audio stream (e.g. 3 for an OBS mic-only track); None = default stream.
    """
    cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", src]
    if track is not None:
        cmd += ["-map", f"0:a:{track}"]
    cmd += ["-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", out]
    subprocess.run(cmd, check=True)
    return out


def read_wav(path: str) -> tuple[np.ndarray, int]:
    """Read a 16-bit PCM WAV as float32 in [-1, 1] (what faster-whisper expects)."""
    with wave.open(path, "rb") as w:
        sr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.astype(np.float32) / 32768.0, sr


def duration(src: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                         check=True, capture_output=True, text=True).stdout.strip()
    return float(out or 0)
