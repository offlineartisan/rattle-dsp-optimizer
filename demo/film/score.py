"""An original 120 BPM synth score. The sounds of the loop come from the loop.

Each read plays the sample it reads, so the shipped code is a line of single
notes and the merged code moves in four-note chords.
"""

import wave

import numpy as np

from .kernel import N, SHIPPED, SIGNAL, SPAN, WIDE
from .timeline import *  # noqa: F403

SR = 48000
SCALE = [0, 2, 4, 7, 9]  # D major pentatonic
CLANK = [(1.0, 1.0, 7), (2.756, 0.62, 10), (5.404, 0.36, 15), (8.933, 0.2, 24)]


def soundtrack(path):
    rng = np.random.default_rng(20)
    size = int(LENGTH * SR)
    music, action = np.zeros((size, 2)), np.zeros((size, 2))

    def add(bus, start, audio, pan=0.0):
        at = round(start * SR)
        audio = audio[max(0, -at) : size - at]
        at = max(0, at)
        bus[at : at + len(audio)] += audio[:, None] * np.sqrt([1 - pan, 1 + pan])

    def clock(d):
        return np.arange(int(SR * d)) / SR

    def osc(t):
        return np.sin(2 * np.pi * t)

    def note(m):
        return 440 * 2 ** ((m - 69) / 12)

    def degree(k):
        return 62 + 12 * (k // 5) + SCALE[k % 5]

    def pitch(sample):
        """Tall samples are high notes."""
        return degree(int(round((SIGNAL[sample % N] - 0.5) * 5.2)))

    def mallet(start, m, level=0.10, pan=0.0, bus=music):
        t, f = clock(1.65), note(m)
        v = (
            osc(f * t + 0.12 * osc(2 * f * t) * np.exp(-12 * t))
            + 0.32 * osc(2.006 * f * t) * np.exp(-5 * t)
            + 0.16 * osc(3 * f * t) * np.exp(-10 * t)
        )
        v *= level * np.exp(-4.6 * t) * (1 - np.exp(-260 * t))
        for delay, gain, side in ((0, 1, pan), (0.375, 0.24, -pan), (0.75, 0.095, pan)):
            add(bus, start + delay, gain * v, side)

    def blip(start, m, level, d=0.09, pan=0.0):
        t, f = clock(d), note(m)
        v = osc(f * t) + 0.4 * osc(2 * f * t) * np.exp(-60 * t)
        add(action, start, level * v * np.exp(-34 * t) * np.minimum(1, t * 1500), pan)

    def brush(start, d, amp, pan=0.0, bus=action):
        t = clock(d)
        n = np.diff(rng.normal(size=len(t)), prepend=0)
        add(bus, start, amp * n * np.exp(-7 * t / d) * (1 - np.exp(-1500 * t)), pan)

    def swish(start, d, amp, pan=0.0, rise=False):
        t = clock(d)
        n = np.convolve(rng.normal(size=len(t)), np.ones(18) / 18, "same")
        shape = (t / d) ** 2.5 * np.minimum(1, (d - t) * 60) if rise else np.sin(np.pi * t / d) ** 3
        add(action, start, amp * n * shape, pan)

    def thud(start, level=0.3, f=49):
        t = clock(0.6)
        v = osc(f * t + 2.05 * (1 - np.exp(-43 * t))) * np.exp(-9 * t) * np.minimum(1, t * 800)
        add(action, start, level * v)

    def clank(start, m, level, pan=0.0, ring=1.0):
        """A struck bar: the partials of free-bar vibration, with a short noise attack."""
        t, f = clock(1.6 * ring), note(m)
        v = sum(a * osc(f * r * t + 0.1 * k) * np.exp(-d * t / ring) for k, (r, a, d) in enumerate(CLANK))
        add(action, start, level * v * np.minimum(1, t * 3000), pan)
        brush(start, 0.05, level * 0.7, pan)

    def bars(start, span, count, level, low=62):
        """Cage bars landing from left to right."""
        for i in range(count):
            u = i / (count - 1)
            clank(
                start + u * span * 0.8,
                low + [0, 7, 12, 16, 19, 24][i % 6],
                level * (0.6 + 0.4 * u),
                1.4 * u - 0.7,
                0.45,
            )

    def slam(start, low=38, level=0.2):
        thud(start, 0.42)
        for m in (low, low + 7, low + 12, low + 19):
            clank(start, m, level, rng.uniform(-0.4, 0.4), 1.5)

    # Bed: D major / B minor, resolving to a major ninth.
    chords = [[38, 57, 61, 64, 66], [33, 52, 59, 61, 64], [35, 54, 57, 61, 66], [31, 50, 57, 59, 66]]
    last = int(LENGTH / 2)
    for bar in range(last):
        b = bar * 2
        bass, *ch = chords[bar % 4 if bar < last - 2 else 0]
        t = clock(2.7)
        for j, m in enumerate(ch):
            f = note(m)
            pad = osc(t * f) + 0.55 * osc(t * f * 1.003) + 0.25 * osc(t * f * 1.997)
            env = (1 - np.exp(-5 * t)) * np.clip((2.65 - t) * 1.5, 0, 1)
            add(music, b, pad * 0.03 * env, [-0.6, 0.38, -0.25, 0.63][j])
        drums = SCOUT <= b + 1 < LIFT or LOOP + 1 <= b < REACH - 1 or PROVED - 1 <= b < OUTRO - 1
        for off in [0, 1.25] if drums else [0]:
            t, f = clock(1.12), note(bass - 12 if bass >= 36 else bass)
            v = osc(f * t) + 0.32 * osc(2 * f * t) + 0.08 * osc(3 * f * t)
            add(music, b + off, 0.2 * v * np.exp(-2.8 * t) * np.minimum(1, t * 38))
        if drums:
            for beat in [0, 1.5] if bar % 4 == 3 else [0, 1, 1.75]:
                t = clock(0.48)
                kick = osc(49 * t + 2.05 * (1 - np.exp(-43 * t))) * np.exp(-10 * t) * np.minimum(1, t * 800)
                add(music, b + beat, 0.25 * kick)
            for j in range(8):
                brush(b + j / 4, 0.13 if j % 2 else 0.052, 0.02 if j % 2 else 0.008, 0.33 * (-1) ** j, music)
            for off in (0.5, 1.5):
                brush(b + off, 0.16, 0.036, -0.2, music)
                brush(b + off + 0.014, 0.12, 0.03, 0.25, music)
        # Leave the melody to the samples whenever the loops are running.
        if not (
            LOOP - 1 <= b < FREEZE or REACH - 1 <= b < FIX or WIDE_RUN - 1 <= b < MATCHED or b >= LENGTH - 4
        ):
            pattern = (
                [(0, 1), (0.375, 2), (0.75, 3), (1.5, 0)]
                if bar % 2 == 0
                else [(0.25, 2), (0.625, 1), (1.25, 0)]
            )
            for j, (off, i) in enumerate(pattern):
                mallet(b + off, ch[i] + 12, 0.08 if j == 0 else 0.058, (-1) ** j * 0.38)

    # 1 and 9. The request, and the cage.
    for start, span in ((TYPE, 1.75), (ASK, 1.35)):
        for i in range(29):
            brush(start + i * span / 29, 0.028, 0.05, rng.uniform(-0.4, 0.4))
    for start, end in ((ENTER, TITLE), (SHUT - 0.5, SHUT)):
        thud(start, 0.22, 70)
        bars(end - (end - start) * 0.67, (end - start) * 0.67, 14, 0.05)
        slam(end)
    for i, m in enumerate([62, 69, 73, 76, 81]):
        mallet(TITLE + 0.5 + i * 0.125, m, 0.07, 0.3 * (-1) ** i)
        mallet(SHUT + 0.5 + i * 0.125, m, 0.08, 0.3 * (-1) ** i)
    swish(SCOUT - 0.45, 0.7, 0.2)
    # 2. The scan, and the tower.
    swish(SCAN, HEAT - SCAN, 0.13, rise=True)
    for i in range(24):
        blip(SCAN + i * (HEAT - SCAN - 0.2) / 24, 74 + SCALE[i % 5] + 12 * (i // 12), 0.02, pan=i / 14 - 0.8)
    slam(HEAT, 43, 0.07)
    swish(LIFT, 1.4, 0.22)
    for i in range(N):
        blip(LIFT + 1.5 + i * 0.022, pitch(i), 0.022, pan=i / N * 1.4 - 0.7)
    # 3. One read, one note. A wrapped read slides up.
    for at, gap, (i, l, sample, wrapped, _, _) in zip(SHIPPED_AT, np.diff(SHIPPED_AT), SHIPPED):
        level = 0.15 * min(1, (gap / 0.12) ** 0.45)
        blip(at, pitch(sample), level, min(0.12, max(0.03, gap * 1.6)), sample / N * 1.4 - 0.7)
        if wrapped and gap > 0.05:
            swish(at - 0.1, 0.2, 0.12, 0.4)
    for i in range(N):
        blip(FREEZE + i * 0.012, pitch(i) + 12, 0.03, 0.3, i / N * 1.4 - 0.7)
    mallet(FREEZE, 78, 0.09, bus=action)
    swish(KEYED - 0.75, 0.9, 0.2)
    # 4. Bars, bug, rattle.
    bars(CAGE + 0.25, WALLS - CAGE - 0.25, 22, 0.045, 57)
    slam(WALLS, 38, 0.12)
    for j, off in enumerate((0, 0.35, 0.7)):
        mallet(WALLS + off, [69, 73, 76][j], 0.07, bus=action)
    brush(PLANT + 0.35, 0.05, 0.11)
    blip(PLANT + 0.35, 61, 0.12, 0.3)
    for i in range(SPAN - 1):
        blip(EDGE + (i + 1) * (REACH - EDGE) / (SPAN - 1), pitch(i), 0.05)
    for l in range(7):
        for k in range(4):
            blip(REACH + l * (HIT - REACH) / 7, pitch(6 + k - l) - 12, 0.045, 0.14, 0.3 * k - 0.45)
    swish(REACH, HIT - REACH, 0.12, -0.3, rise=True)
    thud(HIT, 0.6, 41)
    for m in (37, 43, 44, 50, 56, 61):  # Clashing on purpose.
        clank(HIT, m, 0.17, rng.uniform(-0.7, 0.2), 1.7)
    for i in range(46):  # The rattle runs down the bars and dies away.
        u = rng.random() ** 1.6
        clank(
            HIT + 0.05 + 1.7 * u,
            rng.choice([57, 60, 63, 66, 70, 74, 78]),
            0.13 * (1 - u) ** 1.2,
            1.5 * u - 0.75,
            0.3,
        )
    t = clock(0.5)
    for off in (0.5, 1.0):
        add(action, HIT + off, 0.05 * np.sign(osc(110 * t)) * np.exp(-9 * t))
    brush(FIX + 0.2, 0.05, 0.11)
    blip(FIX + 0.2, 74, 0.1, 0.3)
    # 5. Four reads, one chord.
    for at, (i, width, l, _) in zip(WIDE_AT, WIDE):
        for k in range(width):
            blip(at, pitch(i + k - l), 0.06 if width == 4 else 0.04, 0.1, 0.36 * k - 0.54)
    clank(FIT, 62, 0.06, -0.5, 0.6)
    for i in range(16):  # The proof runs down the cage.
        clank(PROVED + i * 0.042, degree(i // 2 + 2 * (i % 2)), 0.035, i / 9 - 0.8, 0.7)
    for i in range(SPAN, N, 4):
        at = WIDE_RUN + ((i - SPAN) // 4) * 0.5 + 0.24
        for k, m in enumerate((74, 78, 81, 86)):
            mallet(at, m if (i // 4) % 2 else m - 3, 0.026, 0.3 * k - 0.45, action)
    for i, m in enumerate((74, 78, 81, 86, 90)):
        mallet(MATCHED + i * 0.0625, m, 0.06, 0.2 * i - 0.4, action)
    # 6. Out of the cage, then 4,887 checks.
    swish(CARRY + 0.4, 0.9, 0.24)
    for i in range(10):
        brush(CARRY + 1.1 + i * 0.07, 0.03, 0.04, rng.uniform(-0.3, 0.3))
    for u in np.sort(rng.random(420)):
        blip(
            TESTS + 0.35 + u * (TESTED - TESTS - 0.6),
            degree(int(rng.integers(5, 14) + 4 * u)),
            0.012,
            0.05,
            rng.uniform(-0.8, 0.8),
        )
    for i, m in enumerate((62, 69, 74, 78, 81)):
        mallet(TESTED, m, 0.05, 0.2 * i - 0.4, action)
    # 7. One slow line against a fast one.
    lap = (FINISH - GO) * AFTER_US / BEFORE_US
    for i in range(N):
        blip(GO + i * (FINISH - GO) / N, pitch(i) - 24, 0.09, 0.2, -0.5)
    for i in range(int((FINISH - GO) / lap * N)):
        blip(GO + i * lap / N, pitch(i) + 12, 0.02, 0.05, 0.5)
    for i in range(1, 9):
        mallet(GO + i * lap, degree(4 + i), 0.05, 0.4, action)
    thud(FINISH, 0.3)
    # 8. Three merges, one chord.
    for at, notes in zip(STAMPS, ((50, 62), (57, 69), (62, 78))):
        thud(at, 0.3)
        for m in notes:
            clank(at, m, 0.09, 0, 1.2)
            mallet(at, m + 12, 0.07, bus=action)
    for cut in CUTS:
        swish(cut - 0.3, 0.62, 0.22, -0.3)
        swish(cut - 0.24, 0.62, 0.17, 0.4)

    # The bed ducks under the slow reads and stops dead when the bug hits.
    points = [
        (0, 0.7), (LOOP - 0.5, 1), (LOOP, 0.45), (LOOP + 3, 0.45), (FREEZE, 0.8), (REACH - 1, 0.8), (HIT - 0.02, 0.6),
        (HIT, 0), (FIX - 0.5, 0), (FIX + 0.5, 0.6), (PROVED, 1), (LENGTH - 2.2, 1), (LENGTH, 0),
    ]  # fmt: skip
    seconds = np.arange(size) / SR
    music *= np.interp(seconds, *zip(*points))[:, None]
    mix = 0.85 * music + 1.2 * action
    mix *= np.interp(seconds, [0, LENGTH - 1.6, LENGTH - 0.05], [1, 1, 0])[:, None]
    mix = 0.84 * np.tanh(1.75 * mix)
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, SR, 0, "NONE", ""))
        wav.writeframes((mix * 30000).astype("<i2").tobytes())
