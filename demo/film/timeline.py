"""Every cue in the film, in seconds. The picture and the score both read this file.

The score runs at 120 BPM, so a beat is 0.5 s and most cues sit on one.
"""

import numpy as np

from .kernel import N, SHIPPED, SPAN, WIDE

LENGTH = 62.0

# 1. A request, and the cage lands around the repo.
TYPE, ENTER, DROP, TITLE = 0.4, 2.5, 3.0, 4.0
# 2. Scan the repo. The hot loop rises out of it.
SCOUT, SCAN, HEAT, LIFT = 6.5, 7.0, 9.0, 10.5
# 3. The loop as shipped, then its output saved as the answer key.
LOOP, FREEZE, KEYED = 13.0, 19.5, 21.0
# 4. The cage closes on the kernel. A planted bug hits the wall.
CAGE, WALLS, PLANT, EDGE, REACH, HIT = 21.5, 24.0, 25.5, 26.5, 27.5, 28.5
FIX, AGAIN, FIT, PROVED = 31.0, 31.5, 32.5, 33.0
# 5. Four outputs at a time against the answer key.
WIDE_RUN, MATCHED = 33.5, 37.0
# 6. Back to C, and its own tests.
CARRY, TESTS, TESTED = 38.0, 41.0, 45.0
# 7. The race.
RACE, GO, FINISH = 46.0, 46.5, 51.0
# 8. Merged.
MERGED = 52.0
STAMPS = (52.5, 53.0, 53.5)
# 9. Your turn.
OUTRO, ASK, SHUT = 55.5, 56.0, 58.0

CUTS = (TESTS, RACE, MERGED, OUTRO)

# Medians from https://github.com/rafat/wavelib/pull/42: modwt, db4 per, N=1024, J=4.
BEFORE_US, AFTER_US = 200.4, 23.4


def _shipped_times():
    """Start slowly enough to follow one read at a time, then run the loop at speed."""
    spans = [2.0, 0.9, 0.55]
    left, rest = 6.0 - sum(spans), N - len(spans)
    lo, hi = 0.5, 1.0
    for _ in range(60):
        ratio = (lo + hi) / 2
        total = sum(max(0.045, 0.32 * ratio**k) for k in range(rest))
        lo, hi = (lo, ratio) if total > left else (ratio, hi)
    spans += [max(0.045, 0.32 * lo**k) for k in range(rest)]
    starts = LOOP + np.concatenate([[0], np.cumsum(spans)])
    return np.array([starts[i] + spans[i] * l / 8 for i, l, *_ in SHIPPED] + [starts[-1]])


def _wide_times():
    """The merged loop: edge outputs, the first block against the wall, then the rest."""
    times = []
    for i, width, l, _ in WIDE:
        if i < SPAN:
            times.append(AGAIN + (i + l / 8) * 0.5 / SPAN)
        elif i == SPAN:
            times.append(FIT - 0.5 + l * 0.5 / 7)
        elif width == 4:
            times.append(WIDE_RUN + ((i - SPAN) // 4 - 1 + l / 8) * 0.5)
        else:
            times.append(WIDE_RUN + 2.5 + l * 0.5 / 8)
    return np.array(times + [WIDE_RUN + 3.0])


SHIPPED_AT = _shipped_times()
WIDE_AT = _wide_times()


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


def fall(t, height, d=0.22):
    """Height above the landing point for something that lands at t=0 and bounces once."""
    t = np.asarray(t, float)
    drop = height * np.clip(1 - ((t + d) / d) ** 2, 0, 1)
    bounce = height * 0.035 * np.clip(np.sin(np.pi * np.clip(t / 0.16, 0, 1)), 0, 1)
    return np.where(t < 0, drop, bounce)
