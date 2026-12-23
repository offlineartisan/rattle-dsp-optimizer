"""Run wavelib's MODWT loop both ways and keep every step for the animation.

`shipped` follows modwt_per in rafat/wavelib before pull request #42.
`four_wide` follows the version that was merged. Nothing on screen is keyed by
hand: the probe positions, partial sums and check counts all come from here.
"""

from math import pi, sin, sqrt

import numpy as np

N, TAPS, M = 32, 8, 1
SPAN = (TAPS - 1) * M

# db4 low-pass decomposition filter from wavelib's src/wavefilt.c, scaled as modwt_per does.
DB4 = [
    -0.010597401784997278,
    0.032883011666982945,
    0.030841381835986965,
    -0.18703481171888114,
    -0.02798376941698385,
    0.6308807679295904,
    0.7148465705525415,
    0.23037781330885523,
]
FILTER = [v / sqrt(2.0) for v in DB4]

_noise = np.random.default_rng(7).uniform(-1, 1, N)
SIGNAL = [
    1.55 + 0.8 * sin(2 * pi * i / 21 + 0.4) + 0.3 * sin(2 * pi * i / 6.3) + 0.38 * float(_noise[i])
    for i in range(N)
]


def shipped():
    """Return the output and one (i, l, t, wrapped, partial sum, checks so far) per read."""
    out, steps, checks = [], [], 0
    for i in range(N):
        t = i
        acc = FILTER[0] * SIGNAL[t]
        steps.append((i, 0, t, False, acc, checks))
        for l in range(1, TAPS):
            t -= M
            wrapped = False
            checks += 1  # while (t >= len_cA)
            while t >= N:
                t -= N
                checks += 1
            checks += 1  # while (t < 0)
            while t < 0:
                t += N
                wrapped = True
                checks += 1
            acc += FILTER[l] * SIGNAL[t]
            steps.append((i, l, t, wrapped, acc, checks))
        out.append(acc)
    return out, steps


def four_wide():
    """Return the output and one (i, width, l, partial sums) per step of the merged loop."""
    out, steps = [0.0] * N, []

    def one(i):
        acc = FILTER[0] * SIGNAL[i]
        steps.append((i, 1, 0, [acc]))
        for l in range(1, TAPS):
            acc += FILTER[l] * SIGNAL[(i - l * M) % N]
            steps.append((i, 1, l, [acc]))
        out[i] = acc

    i = 0
    while i < SPAN:
        one(i)
        i += 1
    while i + 4 <= N:
        acc = [FILTER[0] * SIGNAL[i + k] for k in range(4)]
        steps.append((i, 4, 0, list(acc)))
        for l in range(1, TAPS):
            for k in range(4):
                acc[k] += FILTER[l] * SIGNAL[i + k - l * M]
            steps.append((i, 4, l, list(acc)))
        out[i : i + 4] = acc
        i += 4
    while i < N:
        one(i)
        i += 1
    return out, steps


ANSWER, SHIPPED = shipped()
FAST, WIDE = four_wide()
# The film says every output matches, so check it here, bit for bit.
assert ANSWER == FAST
assert min(ANSWER) > 0 and min(SIGNAL) > 0
CHECKS = SHIPPED[-1][5]
