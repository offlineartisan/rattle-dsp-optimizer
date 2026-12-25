"""Speak narration.py with Kokoro, an open model that runs on this machine.

    uv run --no-project --python 3.12 voice.py

Writes voice.flac and voice.json beside this file. The film reads both, so a render needs no model.
"""

# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "torch==2.6.0", "kokoro>=0.9.4",
#   "en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl",
# ]
# ///

import json
import subprocess
from pathlib import Path

import numpy as np
from kokoro import KPipeline
from narration import LINES

VOICE, SPEED, SR, EDGE = "af_heart", 1.0, 24000, 0.03
HERE = Path(__file__).parent


def speak(pipeline, text):
    """Return the audio with its silent ends cut off, and the start and end of every word."""
    audio, words, at = [], [], 0.0
    for part in pipeline(text, voice=VOICE, speed=SPEED):
        words += [(w.text, at + w.start_ts, at + w.end_ts) for w in part.tokens if w.start_ts is not None]
        audio.append(part.audio.numpy())
        at += len(audio[-1]) / SR
    audio = np.concatenate(audio)
    loud = np.flatnonzero(np.abs(audio) > 0.012)
    first, last = max(0, loud[0] - int(EDGE * SR)), loud[-1] + int(4 * EDGE * SR)
    cut = first / SR
    return audio[first:last], [
        (w, round(max(0, a - cut), 3), round(b - cut, 3)) for w, a, b in words if w.isalnum() or len(w) > 1
    ]


def main():
    pipeline = KPipeline(lang_code="a", repo_id="hexgrad/Kokoro-82M")
    clips, index, at = [], {}, 0
    for key, text, _ in LINES:
        audio, words = speak(pipeline, text)
        index[key] = {"at": at, "size": len(audio), "words": words}
        clips.append(audio)
        at += len(audio)
    audio = np.concatenate(clips)
    # Even out the level, so quiet words stay clear over the music.
    level = "highpass=f=70,acompressor=threshold=-24dB:ratio=3:attack=4:release=90:makeup=9dB,alimiter=limit=-2.5dB:level=0:latency=1"
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-", "-af", level]
    cmd += ["-ar", str(SR), "-sample_fmt", "s16", str(HERE / "voice.flac")]
    subprocess.run(cmd, input=audio.astype("<f4").tobytes(), check=True)
    (HERE / "voice.json").write_text(json.dumps({"voice": VOICE, "speed": SPEED, "rate": SR, "lines": index}))
    for key, line in index.items():
        print(f"{key:10}", *(w for w, _, _ in line["words"]))  # The words that say() can wait for.
    print(f"{at / SR:.1f} s of speech")


if __name__ == "__main__":
    main()
