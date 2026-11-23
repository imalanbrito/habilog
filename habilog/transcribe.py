"""Speech to text with faster-whisper (same setup as streamcut: chunked, word timestamps, VAD)."""
from __future__ import annotations

import os

from .media import read_wav, to_wav

CHUNK_S = 900  # 15 min: whole long files run out of memory on small machines


def transcribe(src: str, workdir: str, model: str = "small", language: str | None = "es",
               track: int | None = None, threads: int = 0) -> dict:
    """Transcribe `src`. Returns {"text": str, "segments": [{"s","e","text"}], "words": [{"w","s","e"}]}.

    `language=None` lets Whisper detect it (useful if you switch between Spanish and English).
    """
    from faster_whisper import WhisperModel

    os.makedirs(workdir, exist_ok=True)
    wav = to_wav(src, os.path.join(workdir, "audio.wav"), track)
    audio, sr = read_wav(wav)
    m = WhisperModel(model, device="cpu", compute_type="int8", cpu_threads=threads)
    segments, words = [], []
    step = CHUNK_S * sr
    for off in range(0, len(audio), step):
        t0 = off / sr
        segs, _ = m.transcribe(audio[off:off + step], language=language, word_timestamps=True,
                               vad_filter=True, beam_size=1, condition_on_previous_text=False)
        for s in segs:
            segments.append({"s": round(t0 + s.start, 2), "e": round(t0 + s.end, 2), "text": s.text.strip()})
            words += [{"w": w.word.strip(), "s": round(t0 + w.start, 2), "e": round(t0 + w.end, 2)}
                      for w in (s.words or [])]
    return {"text": " ".join(s["text"] for s in segments), "segments": segments, "words": words}


def timestamped(segments: list[dict]) -> str:
    """Transcript with [mm:ss] marks, the format the LLM prompts expect."""
    return "\n".join(f"[{int(s['s']) // 60:02d}:{int(s['s']) % 60:02d}] {s['text']}" for s in segments)
