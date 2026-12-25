"""Timing for the picture, the music and the subtitles. Every cue comes from the narration."""

import json
import math
import re
from pathlib import Path

import narration
from narration import LINES, SCREEN

SRC = Path(__file__).resolve().parent
NAME = SRC.parent.name
VOICE = json.loads((SRC / "voice.json").read_text())
SPOKEN = {}  # key: (start, length, first sample, words)
_at = 0.8
for _key, _, _quiet in LINES:
    _line = VOICE["lines"][_key]
    SPOKEN[_key] = (_at, _line["size"] / VOICE["rate"], _line["at"], _line["words"])
    _at += _line["size"] / VOICE["rate"] + _quiet
LENGTH = math.ceil(_at / 2) * 2  # Ends on a bar of the music.


def say(key, word=None, nth=0):
    """When a line starts, or when the nth use of a word in it does."""
    start, _, _, words = SPOKEN[key]
    return start if word is None else start + [a for w, a, _ in words if w == word][nth]


def said(key):
    return SPOKEN[key][0] + SPOKEN[key][1]


# The background changes on tenths of a second, so scene cuts sit on them.
CUT = {key: round(say(key) - 0.25, 1) for key in narration.CUTS}
RECAP = CUT[narration.CUTS[-1]]

# Where the mallets and the drums play. The pad and bass always do.
MELODY = [(0, LENGTH - 2)]
DRUMS = [(CUT[narration.CUTS[0]], RECAP)]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def subtitles():
    """Break lines at sentences, then at commas or word counts, and time each piece by its first word."""
    pieces = []
    for key, script, _ in LINES:
        script = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", script)  # Drop the pronunciation marks.
        start, length, _, words = SPOKEN[key]
        norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())  # noqa: E731
        k = 0
        first = []
        for sentence in re.split(r"(?<=[.?!]) ", script):
            parts = [sentence]
            while any(len(s) > 80 for s in parts):
                s = max(parts, key=len)
                i = parts.index(s)
                middle = len(s) / 2
                spots = [m.end() for m in re.finditer(r", ", s)] or [m.end() for m in re.finditer(" ", s)]
                at = min(spots, key=lambda v: abs(v - middle))
                parts[i : i + 1] = [s[:at].strip(), s[at:].strip()]
            for part in parts:
                head = norm(part.split()[0])
                j = next(j for j in range(k, len(words)) if norm(words[j][0]) == head)
                first.append((start + words[j][1], part))
                k = j + max(1, len(part.split()) - 1)
        first.append((start + length + 0.15, None))
        pieces += [(a, b, s) for (a, s), (b, _) in zip(first, first[1:])]
    out = []
    for i, (a, b, s) in enumerate(pieces):
        for spoken, shown in SCREEN.items():
            s = s.replace(spoken, shown)
        if len(s) > 42:
            at = min((m.start() for m in re.finditer(" ", s)), key=lambda v: abs(v - len(s) / 2))
            s = s[:at] + "\n" + s[at + 1 :]
        out.append(f"{i + 1}\n{stamp(a)} --> {stamp(b)}\n{s}\n")
    (SRC.parent / f"{NAME}.srt").write_text("\n".join(out))


if __name__ == "__main__":
    from demo.film import score

    score.SPOKEN, score.LENGTH, score.VOICE_FILE = SPOKEN, LENGTH, SRC / "voice.flac"
    score.MELODY, score.DRUMS = MELODY, DRUMS
    score.OPEN, score.UNDER = 0.57, 0.26  # Music level in the gaps, and under the voice.
    # score.MUSIC_LEVEL = 0  # Voice only.
    score.DUCK = score._duck()
    score.soundtrack(str(SRC / "mix.wav"))
    subtitles()
    print(f"{LENGTH} s", {k: round(v[0], 2) for k, v in SPOKEN.items()})
