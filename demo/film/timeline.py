"""Every cue in the film, in seconds. The picture, the music and the voice all read this file.

The narration sets the pace: a cue is usually the moment the narrator says a certain word.
"""

import json
from pathlib import Path

import numpy as np

from .kernel import N, SHIPPED, SPAN, WIDE
from .narration import LINES

_voice = json.loads(Path(__file__).with_name("voice.json").read_text())
RATE = _voice["rate"]
SPOKEN = {}  # key: (start in the film, length, first sample in voice.flac, words)
_at = 1.2
for _key, _, _quiet in LINES:
    _line = _voice["lines"][_key]
    SPOKEN[_key] = (_at, _line["size"] / RATE, _line["at"], _line["words"])
    _at += _line["size"] / RATE + _quiet


def say(key, word=None):
    """When a line starts, or when the first use of a word in it does."""
    start, _, _, words = SPOKEN[key]
    return start if word is None else start + next(a for w, a, _ in words if w == word)


def said(key):
    return SPOKEN[key][0] + SPOKEN[key][1]


def tenth(t):
    """The background only changes on tenths of a second, so cuts sit on them."""
    return round(t, 1)


# 1. A repo, a request, and the cage lands around it.
BLOCKS, BIGGER = say("blocks", "Each"), say("blocks", "bigger")
TYPE = say("ask", "ask")
TYPED = said("ask") - TYPE
ENTER = said("ask") + 0.3
DROP = ENTER + 0.5
TITLE = tenth(DROP + 1.9)
# 2. Scan the repo. The hot loop rises out of it.
SCOUT, SCAN = say("find") - 0.3, say("find", "find")
HEAT, LIFT = say("few", "one"), say("open", "open")
# 3. What the loop does, on two outputs from the middle.
INPUTS, OUTPUTS = say("rows", "back"), say("rows", "front")
DEMO, WEIGHTS, NEXT = say("sum", "eight"), say("weigh", "weight"), say("next", "moves")
# 4. The loop as shipped, then its output saved as the answer key.
LOOP, WRAP, CHECK, HURRY = say("start", "very"), say("start", "wraps"), say("checks", "code"), say("waste")
FREEZE, KEYED = say("key", "keep"), say("key", "answer")
# 5. The idea: only the first outputs can wrap, so the rest can go four at a time.
IDEA, FIRST, REST = say("only") - 0.2, say("only", "first"), say("rest", "after")
FOUR, CATCH, EARLY = say("four", "four"), say("catch"), say("catch", "starting")
OURS = say("catch", "memory")
# 6. The cage closes on the kernel. A planted bug hits the wall.
CAGE, WALLS = say("rattle", "Rattle"), say("proof") - 0.2
BOUNDS, OVERFLOW, FINISHES = say("three", "read"), say("three", "arithmetic"), say("three", "loop")
PLANT, SWAP = say("plant", "We"), say("plant", "character")
EDGE, REACH, HIT = say("run", "first"), say("run", "four"), say("run", "falls")
REFUSED, SIX = say("why"), say("why", "nothing")
FIX = say("fix", "Put")
AGAIN, FIT, PROVED = FIX + 0.35, say("fix", "fits"), say("fix", "proof")
# 7. Four outputs at a time against the answer key.
BLOCK = 1.0  # seconds for each group of four
WIDE_RUN, MATCHED = say("wide", "rest"), say("both", "right")
# 8. Back to C, and its own tests.
CARRY, BEHIND = say("carry", "So"), say("behind", "only")
TESTS, TESTED = tenth(say("tests") - 0.4), say("none")
# 9. The race.
RACE, FINISH = tenth(say("race") - 0.5), say("result", "once")
GO = FINISH - 9.0
# 10. Merged.
MERGED = tenth(say("merged") - 0.5)
STAMPS = (say("merged", "wavelib"), say("merged", "satellite"), say("merged", "audio"))
# 11. Your turn.
OUTRO = tenth(say("recap") - 0.5)
RECAP = (say("recap", "Find"), say("recap", "Prove"), say("recap", "Test"))
ASK = say("yours", "ask")
SHUT = ASK + 3.9
LENGTH = float(np.ceil((SHUT + 4.5) / 2) * 2)  # Ends on a bar of the music.

CUTS = (TESTS, RACE, MERGED, OUTRO)

# Medians from https://github.com/rafat/wavelib/pull/42: modwt, db4 per, N=1024, J=4.
BEFORE_US, AFTER_US = 200.4, 23.4
# The narrator says how far the race is slowed down and how many passes fit, so check both.
assert 44_000 < (FINISH - GO) / BEFORE_US * 1e6 < 46_000
assert 8 < BEFORE_US / AFTER_US < 9


def _shipped_times():
    """The first output goes at the narrator's pace. The rest speed up and end on the freeze."""
    first = [LOOP, WRAP] + list(np.linspace(CHECK, HURRY - 0.6, 6))
    left, rest = FREEZE - 0.4 - HURRY, N - 1
    lo, hi = 0.5, 1.0
    for _ in range(60):
        ratio = (lo + hi) / 2
        total = sum(max(0.09, 1.1 * ratio**k) for k in range(rest))
        lo, hi = (lo, ratio) if total > left else (ratio, hi)
    spans = [max(0.09, 1.1 * lo**k) for k in range(rest)]
    starts = HURRY + np.concatenate([[0], np.cumsum(spans)])
    return np.array(first + [starts[i - 1] + spans[i - 1] * l / 8 for i, l, *_ in SHIPPED[8:]] + [starts[-1]])


def _wide_times():
    """The merged loop: edge outputs, the first block against the wall, then the rest."""
    times = []
    for i, width, l, _ in WIDE:
        if i < SPAN:
            times.append(AGAIN + (i + l / 8) * 0.8 / SPAN)
        elif i == SPAN:
            times.append(mix(AGAIN + 0.85, FIT, l / 7))
        elif width == 4:
            times.append(WIDE_RUN + ((i - SPAN) // 4 - 1 + l / 8) * BLOCK)
        else:
            times.append(WIDE_RUN + 5 * BLOCK + l * 0.8 / 8)
    return np.array(times + [WIDE_RUN + 5 * BLOCK + 0.8])


def ramp(t, d=1.0):
    return max(0.0, min(t / d, 1.0))


def out(t, d=0.55):
    """Quartic ease-out, the curve the site's reveals use."""
    return 1 - (1 - ramp(t, d)) ** 4


def swing(t, d=1.0):
    """Ease in and out."""
    v = ramp(t, d)
    return v * v * v * (v * (6 * v - 15) + 10)


def mix(a, b, k):
    return a + (b - a) * k


def spring(t, period=0.42, damping=5.5):
    """Settle on 1 with a small overshoot. Works on arrays."""
    t = np.maximum(t, 0.0)
    return 1 - np.exp(-damping * t) * np.cos(2 * np.pi * t / period)


def fall(t, height, d=0.4):
    """Height above the landing point for something that lands at t=0 and bounces once."""
    t = np.asarray(t, float)
    drop = height * np.clip(1 - ((t + d) / d) ** 2, 0, 1)
    bounce = height * 0.035 * np.clip(np.sin(np.pi * np.clip(t / 0.28, 0, 1)), 0, 1)
    return np.where(t < 0, drop, bounce)


SHIPPED_AT = _shipped_times()
WIDE_AT = _wide_times()
