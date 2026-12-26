"""Narration with Kokoro TTS (runs on CPU, free)."""
import os
import re

import soundfile as sf

MODEL_DIR = os.getenv("KOKORO_DIR", "models")
_k = None


def _kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(os.path.join(MODEL_DIR, "kokoro-v1.0.onnx"), os.path.join(MODEL_DIR, "voices-v1.0.bin"))
    return _k


def speakable(text):
    """Small fixes so the voice reads news text naturally."""
    t = text.replace("mph", "miles per hour").replace("DUI", "D U I").replace("%", " percent")
    t = re.sub(r"\$(\d[\d,.]*)\s*(billion|million|trillion)?", lambda m: f"{m.group(1)} {m.group(2) or ''} dollars", t)
    return t


def say(text, path, voice=None, speed=None):
    a, sr = _kokoro().create(speakable(text), voice=voice or os.getenv("TTS_VOICE", "af_heart"),
                             speed=float(speed or os.getenv("TTS_SPEED", "1.05")), lang="en-us")
    sf.write(path, a, sr)
    return len(a) / sr, sr
