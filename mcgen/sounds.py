"""A short click for buttons, made from numbers."""

from __future__ import annotations

import io
import threading
import wave
from functools import lru_cache

import numpy as np

try:
    import winsound
except ImportError:                    # not on Windows
    winsound = None

RATE = 44100
_playing = threading.Lock()


@lru_cache(maxsize=32)
def click(volume: int, pitch: float = 1.0) -> bytes:
    """A dry tap, as of a stone button, as a WAV file."""
    t = np.arange(int(RATE * .07)) / RATE
    noise = np.random.default_rng(3).uniform(-1, 1, len(t))
    tap = .55 * np.sin(2 * np.pi * 1150 * pitch * t) * np.exp(-t * 130) + \
        .5 * np.sin(2 * np.pi * 420 * pitch * t) * np.exp(-t * 75) + .3 * noise * np.exp(-t * 420)
    samples = (tap * 32767 * .8 * volume / 100).clip(-32767, 32767).astype("<i2")
    out = io.BytesIO()
    with wave.open(out, "wb") as sound:
        sound.setnchannels(1)
        sound.setsampwidth(2)
        sound.setframerate(RATE)
        sound.writeframes(samples.tobytes())
    return out.getvalue()


def play(volume: int, pitch: float = 1.0) -> None:
    """Plays without making the window wait; while one click sounds, another is left out, so they never line up."""
    if winsound is None or volume <= 0 or not _playing.acquire(blocking=False):
        return

    def run():
        try:
            winsound.PlaySound(click(volume, pitch), winsound.SND_MEMORY | winsound.SND_NODEFAULT)
        except RuntimeError:
            pass                       # no sound card, or it is busy
        finally:
            _playing.release()
    threading.Thread(target=run, daemon=True).start()
