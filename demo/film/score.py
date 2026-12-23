"""The soundtrack: an original 120 BPM synth bed that steps back whenever the narrator speaks."""

import subprocess
import wave
from pathlib import Path
from typing import NamedTuple

import numpy as np

from .timeline import *  # noqa: F403

SR = 48000
VOICE_FILE = Path(__file__).with_name("voice.flac")
VOICE_LEVEL, MUSIC_LEVEL = 1.15, 0.95
OPEN, UNDER = 0.8, 0.34  # Music level in the gaps, and under the voice.


def _duck():
    """Volume points for the music. It stays down through short pauses and comes up in long ones."""
    points = [(0.0, OPEN)]
    spoken = [(start, start + length) for start, length, *_ in SPOKEN.values()]
    for i, (start, end) in enumerate(spoken):
        if points[-1][1] == OPEN:
            points += [(start - 0.5, OPEN), (start, UNDER)]
        following = spoken[i + 1][0] if i + 1 < len(spoken) else LENGTH
        if following - end > 2.2:
            points += [(end + 0.1, UNDER), (end + 0.9, OPEN)]
    return [*points, (LENGTH - 3.0, OPEN), (LENGTH, 0.0)]


DUCK = _duck()

# Where the drums play and where the mallets do. The rest is pad and bass.
DRUMS = [(SCAN, LIFT), (HURRY, FREEZE), (FOUR, CATCH), (PROVED, CARRY), (TESTS, SHUT)]
MELODY = [(0, SCAN), (KEYED, FIRST), (REST, CATCH), (WALLS, PLANT), (PROVED, TESTS), (MERGED, SHUT)]


class Note(NamedTuple):
    """One note as reaper.py writes it. Only noise uses `ring`."""

    track: str
    voice: str
    start: float
    length: float
    pitch: int
    level: float
    pan: float = 0.0
    ring: float = 0.0


def speech():
    """The narration at the film's sample rate, one long mono track."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(VOICE_FILE), "-ar", str(SR), "-f", "f32le", "-"]
    clips = np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, "<f4")
    track = np.zeros(int(LENGTH * SR))
    for start, length, first, _ in SPOKEN.values():
        clip = clips[first * SR // RATE :][: int(length * SR)]
        at = round(start * SR)
        track[at : at + len(clip)] = clip
    return track


def soundtrack(path, notes=None):
    """Write the soundtrack to a WAV file, and add its notes to the list if there is one."""
    rng = np.random.default_rng(20)
    size = int(LENGTH * SR)
    music = np.zeros((size, 2))
    track = ""

    def log(*note):
        if notes is not None:
            notes.append(Note(track, *note))

    def add(start, audio, pan=0.0):
        at = round(start * SR)
        audio = audio[: size - at]
        music[at : at + len(audio)] += audio[:, None] * np.sqrt([1 - pan, 1 + pan])

    def clock(d):
        return np.arange(int(SR * d)) / SR

    def osc(t):
        return np.sin(2 * np.pi * t)

    def note(m):
        return 440 * 2 ** ((m - 69) / 12)

    def mallet(start, m, level, pan):
        log("mallet", start, 0.25, m, level, pan)
        t, f = clock(1.65), note(m)
        v = (
            osc(f * t + 0.12 * osc(2 * f * t) * np.exp(-12 * t))
            + 0.32 * osc(2.006 * f * t) * np.exp(-5 * t)
            + 0.16 * osc(3 * f * t) * np.exp(-10 * t)
        )
        v *= level * np.exp(-4.6 * t) * (1 - np.exp(-260 * t))
        for delay, gain, side in ((0, 1, pan), (0.375, 0.24, -pan), (0.75, 0.095, pan)):
            add(start + delay, gain * v, side)

    def brush(start, d, amp, pan, m):
        log("brush", start, d, m, amp, pan, d)
        t = clock(d)
        n = np.diff(rng.normal(size=len(t)), prepend=0)
        add(start, amp * n * np.exp(-7 * t / d) * (1 - np.exp(-1500 * t)), pan)

    def during(spans, b):
        """Parts come and go on whole bars."""
        return any(round(start / 2) * 2 <= b < round(end / 2) * 2 for start, end in spans)

    # D major / B minor, resolving to a major ninth.
    chords = [[38, 57, 61, 64, 66], [33, 52, 59, 61, 64], [35, 54, 57, 61, 66], [31, 50, 57, 59, 66]]
    last = int(LENGTH / 2)
    for bar in range(last):
        b = bar * 2
        bass, *ch = chords[bar % 4 if bar < last - 2 else 0]
        drums = during(DRUMS, b)
        track = "Pad"
        t = clock(2.7)
        for j, m in enumerate(ch):
            pan = [-0.6, 0.38, -0.25, 0.63][j]
            log("pad", b, 2.65 - 1 / 1.5, m, 0.03, pan)
            f = note(m)
            pad = osc(t * f) + 0.55 * osc(t * f * 1.003) + 0.25 * osc(t * f * 1.997)
            add(b, pad * 0.03 * (1 - np.exp(-5 * t)) * np.clip((2.65 - t) * 1.5, 0, 1), pan)
        track = "Bass"
        for off in [0, 1.25] if drums else [0]:
            m = bass - 12 if bass >= 36 else bass
            log("bass", b + off, 1.12, m, 0.2)
            t, f = clock(1.12), note(m)
            v = osc(f * t) + 0.32 * osc(2 * f * t) + 0.08 * osc(3 * f * t)
            add(b + off, 0.2 * v * np.exp(-2.8 * t) * np.minimum(1, t * 38))
        if drums:
            track = "Kick"
            for beat in [0, 1.5] if bar % 4 == 3 else [0, 1, 1.75]:
                log("kick", b + beat, 0.25, 31, 0.25)
                t = clock(0.48)
                kick = osc(49 * t + 2.05 * (1 - np.exp(-43 * t))) * np.exp(-10 * t) * np.minimum(1, t * 800)
                add(b + beat, 0.25 * kick)
            track = "Hats"
            for j in range(8):
                d, level, m = (0.13, 0.02, 46) if j % 2 else (0.052, 0.008, 42)
                brush(b + j / 4, d, level, 0.33 * (-1) ** j, m)
            track = "Snare"
            for off in (0.5, 1.5):
                brush(b + off, 0.16, 0.036, -0.2, 38)
                brush(b + off + 0.014, 0.12, 0.03, 0.25, 40)
        if during(MELODY, b):
            track = "Melody"
            pattern = [(0.25, 2), (0.625, 1), (1.25, 0)] if bar % 2 else [(0, 1), (0.375, 2), (0.75, 3), (1.5, 0)]
            for j, (off, i) in enumerate(pattern):
                mallet(b + off, ch[i] + 12, 0.08 if j == 0 else 0.058, (-1) ** j * 0.38)

    music *= np.interp(np.arange(size) / SR, *zip(*DUCK))[:, None]
    mix = MUSIC_LEVEL * music + VOICE_LEVEL * speech()[:, None]
    assert np.abs(mix).max() < 0.95, "The mix clips"
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, SR, 0, "NONE", ""))
        wav.writeframes((mix * 32767).astype("<i2").tobytes())
