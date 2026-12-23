"""One take: a repo, its hot loop, the cage, the planted bug, and the trip back to C."""

from bisect import bisect_right
from math import cos, exp, pi, sin

import numpy as np

from .kernel import ANSWER, FILTER, N, SHIPPED, SIGNAL, SPAN, WIDE
from .paint import ALT, CYAN, INK, KEY, PANEL, PINK, RULE, SUNK, SURFACE, TEAL, YELLOW
from .stage import Boxes, Camera, rgb
from .timeline import *  # noqa: F403 - every cue is used here
from .timeline import mix, out, ramp, spring, swing
from .world import Cage, city

IN_Z, OUT_Z, KEY_Z, DECK = -2.1, 2.1, 8.4, 0.5
SLOT = np.arange(N) - (N - 1) / 2
SIG, ANS = np.array(SIGNAL), np.array(ANSWER)
HALF = N / 2

CITY = city("rafat/wavelib", 46, 30)
HOT = CITY.loop
HOT_X, HOT_Z = CITY.x[HOT], CITY.z[HOT]
# gprof on wavelib before the patch: modwt, db4, N=1024, J=4, GCC -O1.
SHARE = np.zeros(len(CITY.x))
SHARE[HOT] = 0.88
SHARE[np.argsort(np.hypot(CITY.x - HOT_X - 6, CITY.z - HOT_Z + 5))[:2]] = 0.07, 0.05

REPO_CAGE = Cage(-24, 24, -16, 16, 0, 8, 25, 25, 17, 0.16)
LOOP_CAGE = Cage(-HALF - 0.12, HALF + 0.12, -4.3, 4.3, DECK, 4.6, 33, 17, 11)


def blend(a, b, k):
    k = np.asarray(k, float)[..., None]
    return np.asarray(rgb(a)) * (1 - k) + np.asarray(rgb(b)) * k


def aim(keys, t):
    """Camera keys are (time, x, y, z, yaw, pitch, zoom, sx, sy), eased between each pair."""
    i = max(0, min(bisect_right([k[0] for k in keys], t) - 1, len(keys) - 2))
    a, b = np.array(keys[i], float), np.array(keys[i + 1], float)
    k = swing(t - a[0], b[0] - a[0])
    values = a + (b - a) * k
    values[6] = a[6] * (b[6] / a[6]) ** k
    return Camera(*values[1:])


STORY = [
    (0, 0, 0, 0, -44, 40, 23, 960, 560),
    (TITLE, 0, 0, 0, -36, 38, 24.3, 960, 584),
    (SCOUT - 0.3, 0, 0, 0, -33, 37, 25.3, 960, 582),
    (SCAN + 0.6, -1, 0, 0, -28, 42, 34, 960, 510),
    (HEAT, -2, 0, 1, -24, 44, 37, 960, 520),
    (HEAT + 0.8, HOT_X + 5, 2, HOT_Z - 1, -24, 38, 58, 960, 560),
    (LIFT, HOT_X + 4, 2, HOT_Z - 1, -23, 37, 61, 960, 560),
    (LOOP - 0.3, 0, 1, 0, -24, 33, 46, 960, 662),
    (FREEZE, 0, 1, 0, -21, 33, 47.5, 960, 655),
    (KEYED, 0, 1, 2.4, -22, 36, 45, 960, 600),
    (CAGE + 0.3, 0, 1, 2.4, -23, 36, 45, 960, 600),
    (WALLS, 0, 1, 1.5, -30, 31, 46, 960, 610),
    (PLANT + 0.6, 0, 1, 1.5, -31, 31, 46, 960, 610),
    (REACH, -12.5, 1.6, -0.6, 31, 25, 82, 640, 585),
    (HIT + 0.3, -13, 1.7, -0.8, 35, 24, 92, 610, 585),
    (AGAIN, -12.8, 1.7, -0.8, 37, 24, 89, 610, 585),
    (FIT + 0.1, -12.6, 1.7, -0.8, 34, 25, 88, 610, 585),
    (WIDE_RUN + 0.2, 0, 1, 2.4, -26, 33, 45, 960, 620),
    (MATCHED, 0, 1, 2.4, -20, 35, 47, 960, 615),
    (CARRY, 0, 1, 2.4, -20, 35, 47, 960, 615),
    (CARRY + 1.2, 0, 1.5, 0, -30, 32, 25, 500, 440),
    (TESTS + 0.5, 0, 1.5, 0, -33, 32, 25.5, 500, 440),
]


def pulse(t, width=0.25):
    return exp(-max(t, 0) / width) if t >= 0 else 0.0


def repo_blocks(boxes, t):
    k = CITY
    lift = swing(t - LIFT, 1.3)
    if lift >= 1:
        return
    height = k.rest.copy()
    if t < SCOUT:  # The request lands and runs through the repo.
        far = np.hypot(k.x, k.z)
        tau = t - ENTER - far / 34
        height += np.where(tau > 0, 2.6 * np.exp(-3.2 * np.maximum(tau, 0)) * np.sin(9 * tau).clip(0), 0)
    sweep = (HEAT - SCAN - 0.3) / (k.width + 4)
    seen = t - SCAN - (k.x + k.width / 2 + 2) * sweep
    height += np.where(seen > 0, 1.5 * np.exp(-6 * np.maximum(seen, 0)), 0)
    warm = SHARE / SHARE.max()
    height += warm * 8.2 * np.where(t > HEAT, spring(t - HEAT, 0.5, 6), 0)
    heat = np.clip((t - HEAT + 0.1) / 0.25, 0, 1) * np.where(warm > 0, 0.35 + 0.65 * warm, 0)
    glint = np.where(seen > 0, np.exp(-5 * np.maximum(seen, 0)), 0)
    col = blend(SURFACE, KEY, k.shade) * (1 - 0.35 * ramp(t - HEAT, 0.4) * (heat == 0))[:, None]
    col = col + (np.array(rgb(CYAN)) - col) * (0.75 * glint)[:, None]
    col = col + (np.array(rgb(YELLOW)) - col) * heat[:, None]
    keep = np.arange(len(k.x)) != HOT if t > LIFT else slice(None)
    boxes.add(
        k.x[keep], (-26 * lift**2), k.z[keep], k.w[keep], height[keep], k.d[keep], col[keep],
        line=1.2, alpha=1 - ramp(lift - 0.35, 0.6), glow=0.4 * np.maximum(glint, heat)[keep],
    )  # fmt: skip
    if SCAN <= t < HEAT - 0.1:
        x = -k.width / 2 - 2 + (t - SCAN) / sweep
        boxes.add(x, 0, 0, 0.1, 4.5, k.depth + 3, CYAN, alpha=0.4, glow=1)
        boxes.add(x, 0, 0, 0.22, 0.12, k.depth + 3, CYAN, glow=1)


def tray(boxes, t):
    """The hot block unfolds into the loop it holds: a row of samples and a row of outputs."""
    if t < LIFT:
        return
    a, b = swing(t - LIFT, 0.9), swing(t - LIFT - 0.55, 1.2)
    w = mix(CITY.w[HOT], N + 0.9, b)
    d = mix(CITY.d[HOT], 9.2, swing(t - LIFT - 0.9, 0.9))
    h = mix(CITY.rest[HOT] + 8.2, DECK, a)
    x, z = mix(HOT_X, 0, b), mix(HOT_Z, 0, b)
    col = blend(YELLOW, ALT, np.array([ramp(t - LIFT - 0.4, 1.1)]))
    boxes.add(x, 0, z, w, h, d, col, line=2, glow=0.6 * (1 - ramp(t - LIFT, 1.4)))
    # Rows rise one after another once the tray is open.
    grow = np.clip(t - (LIFT + 1.5) - np.arange(N) * 0.022, 0, None)
    slot = np.clip(grow / 0.1, 0, 1)
    for z in (IN_Z, OUT_Z):
        boxes.add(SLOT, DECK, z, 0.88 * slot, 0.05, 0.88, SUNK)
    boxes.add(SLOT, DECK, IN_Z, 0.7, SIG * spring(grow, 0.36, 7), 0.7, "8D9691", line=1.2)


def probe_at(times, spots, t, snap=0.1):
    """Where the reader is: it arrives at each spot exactly on its cue."""
    i = bisect_right(times, t)
    if i == 0:
        return spots[0], 0
    if i >= len(spots):
        return spots[-1], len(spots) - 1
    gap = times[i] - times[i - 1]
    k = swing(t - (times[i] - min(snap, gap * 0.7)), min(snap, gap * 0.7))
    a, b = spots[i - 1], spots[i]
    return tuple(u + (v - u) * k for u, v in zip(a, b)), i - 1


def reader(boxes, x, width, col, target):
    boxes.add(x, DECK, IN_Z, width, 3.3, 1.02, col, edge=col, line=3.2, wire=1, glow=1)
    boxes.add(target, DECK, OUT_Z, width, 0.12, 1.02, col, edge=col, line=3.2, wire=1, glow=1)


# The planted run: one character changed, so the wide loop starts at output 6 instead of 7.
BUG = [(i, 1, l) for i in range(SPAN - 1) for l in range(8)] + [(SPAN - 1, 4, l) for l in range(8)]
BUG_AT = np.array(
    [EDGE + (i + l / 8) * (REACH - EDGE) / (SPAN - 1) for i, w, l in BUG if w == 1]
    + [REACH + l * (HIT - REACH) / 7 for l in range(8)]
)


def spots(steps):
    return [
        (SLOT[0] + ((i - l) % N if w == 1 else i - l) + (w - 1) / 2, float(w), SLOT[0] + i + (w - 1) / 2)
        for i, w, l, *_ in steps
    ]


SHIPPED_SPOTS = [(SLOT[s[2]], 1.0, SLOT[s[0]]) for s in SHIPPED]
WIDE_SPOTS, BUG_SPOTS = spots(WIDE), spots(BUG)
# When each output is finished, and when its outline from the answer key lands on it.
WIDE_DONE = np.array([max(WIDE_AT[k] for k, s in enumerate(WIDE) if s[0] <= j < s[0] + s[1]) for j in range(N)])

MATCH_AT = np.maximum(WIDE_DONE, WIDE_RUN + 0.1 + np.arange(N) * 0.02) + 0.26


def partial(steps, times, t):
    """Heights of the outputs so far, and how many reads have finished."""
    done = bisect_right(times[: len(steps)], t)
    heights = np.zeros(N)
    for s in steps[max(0, done - 40) : done]:
        i, w = s[0], s[1] if isinstance(s[3], list) else 1
        heights[i : i + w] = s[3] if isinstance(s[3], list) else s[4]
    return heights, done


def loop(boxes, t):
    """The original loop, one read at a time, and its output saved as the answer key."""
    if not LOOP - 0.3 <= t < CAGE + 0.4:
        return
    heights, done = partial(SHIPPED, SHIPPED_AT, t)
    row = SHIPPED[min(done, len(SHIPPED) - 1)][0] if done < len(SHIPPED) else N
    heights[:row] = ANS[:row]
    if done and done < len(SHIPPED):  # Ease the column that is being summed.
        i, l, *_, acc, _ = SHIPPED[done - 1]
        prior = SHIPPED[done - 2][4] if l else 0.0
        gap = SHIPPED_AT[done] - SHIPPED_AT[done - 1]
        heights[i] = mix(prior, acc, out(t - SHIPPED_AT[done - 1], min(0.12, gap)))
    fade = 1 - swing(t - CAGE + 0.1, 0.4)
    active = np.arange(N) == row
    col = np.where(active[:, None], rgb(YELLOW), rgb(INK))
    boxes.add(SLOT, DECK, OUT_Z, 0.7, np.maximum(heights, 0.02) * fade, 0.7, col, line=1.2)
    if t < SHIPPED_AT[-1]:
        (x, w, target), _ = probe_at(SHIPPED_AT, SHIPPED_SPOTS, t)
        wide = ramp(t - LOOP + 0.3, 0.2)
        reader(boxes, x, 0.98 * wide, YELLOW, target)


def answer_key(boxes, t):
    """Outlines of the original output. They lift off, wait outside the cage, then come back to check."""
    if t < FREEZE:
        return
    idx = np.arange(N)
    snap = np.clip((t - FREEZE - idx * 0.012) / 0.1, 0, 1)
    gone = np.array([swing(t - KEYED + 0.7 - i * 0.012, 0.5) for i in idx])
    back = np.array([swing(t - when + 0.24, 0.24) for when in MATCH_AT])
    fold = swing(t - CARRY, 0.7)
    z = OUT_Z + (KEY_Z - OUT_Z) * (gone - back)
    y = DECK + 2.2 * np.sin(pi * gone) * (gone < 1) + 1.6 * np.sin(pi * back) * (back < 1)
    y = y - (DECK - 0.3) * (gone - back)
    keep = 1 - fold
    boxes.add(SLOT, y, z, 0.8 * snap, ANS + 0.06, 0.8, CYAN, edge=CYAN, line=2.4, wire=1, glow=1, alpha=keep)
    shelf = swing(t - KEYED + 0.8, 0.5) * (1 - fold)
    if shelf > 0:
        boxes.add(0, 0, KEY_Z, (N + 0.9) * shelf, 0.3, 2.0, ALT, line=2)


def proof_front(t):
    """How far the proof wave has run down the cage, in slots from the left."""
    return (t - PROVED) / 0.7 * (N + 6) - 3


def cage(boxes, t):
    if t < CAGE - 0.3:
        return
    done = (
        np.clip((proof_front(t) - (LOOP_CAGE.bars[0] + HALF)) / 2.5, 0, 1)
        if t > PROVED
        else 0 * LOOP_CAGE.bars[0]
    )
    flash = done * np.exp(-np.maximum(0, proof_front(t) - (LOOP_CAGE.bars[0] + HALF)) / 5)
    col = blend("8B8F88", TEAL, done)
    col = col + (np.array(rgb(INK)) - col) * (0.7 * flash)[:, None]
    if HIT <= t < FIX:
        near = np.exp(-np.maximum(LOOP_CAGE.bars[0] + HALF, 0) / 7) * exp(-(t - HIT) / 1.3)
        lit = np.clip(near * np.clip((t - HIT) * 60 - (LOOP_CAGE.bars[0] + HALF), 0, 1), 0, 1)
        col = col + (np.array(rgb(PINK)) - col) * lit[:, None]
    LOOP_CAGE.add(boxes, t, CAGE + 0.25, WALLS - CAGE - 0.25, col, hit=HIT, glow=0.3 + 0.4 * done)


def planted(boxes, t):
    if not EDGE - 0.2 <= t < FIX + 0.1:
        return
    heights, done = np.zeros(N), bisect_right(BUG_AT, t)
    for i in range(SPAN - 1):
        heights[i] = ANS[i] if t >= EDGE + (i + 1) * (REACH - EDGE) / (SPAN - 1) else 0
    if done and BUG[done - 1][1] == 1:
        i, _, l = BUG[done - 1]
        heights[i] = max(0.02, sum(FILTER[m] * SIGNAL[(i - m) % N] for m in range(l + 1)))
    first, l = SPAN - 1, min(6, max(-1, done - 1 - (SPAN - 1) * 8))
    block = [sum(FILTER[m] * SIGNAL[first + k - m] for m in range(l + 1)) for k in range(4)]
    heights[first : first + 4] = np.maximum(block, 0.02)
    down = 1 - swing(t - FIX + 0.35, 0.3)
    wrong = np.clip((t - HIT) / 0.08, 0, 1) * ((np.arange(N) >= first) & (np.arange(N) < first + 4))
    col = blend(YELLOW, PINK, wrong)
    jitter = 0.35 * wrong * np.sin(np.arange(N) * 7 + int(t * 24) * 2.3) * exp(-max(0, t - HIT) / 0.6)
    boxes.add(SLOT, DECK, OUT_Z, 0.7, np.maximum(heights + jitter, 0.02) * down, 0.7, col, line=1.2)
    (x, w, target), _ = probe_at(BUG_AT, BUG_SPOTS, t)
    if t > HIT:  # It bangs on the wall and springs back.
        x += 0.9 * exp(-5 * (t - HIT)) * abs(sin(17 * (t - HIT)))
    keep = 1 - ramp(t - FIX + 0.35, 0.25)
    reader(boxes, x, (w - 0.02) * keep, PINK if t >= HIT else YELLOW, target)
    if t > REACH + 0.5:
        k = out(t - REACH - 0.5, 0.2) * keep
        boxes.add(SLOT[0] - 1, DECK, IN_Z, 0.88 * k, 1.4 * k, 0.88, PINK, edge=PINK, line=3, wire=1, glow=1)


def proved(boxes, t):
    if t < AGAIN - 0.15:
        return
    heights, done = partial(WIDE, WIDE_AT, t)
    ready = WIDE_DONE <= t
    heights = np.where(ready, ANS, heights)
    if 0 < done <= len(WIDE):
        i, w, l, acc = WIDE[done - 1]
        prior = np.array(WIDE[done - 2][3]) if l else np.zeros(w)
        gap = WIDE_AT[done] - WIDE_AT[done - 1]
        if not ready[i]:
            heights[i : i + w] = mix(prior, np.array(acc), out(t - WIDE_AT[done - 1], min(0.1, gap)))
    matched = np.clip((t - MATCH_AT) / 0.08, 0, 1)
    pop = matched * np.exp(-np.maximum(0, t - MATCH_AT) / 0.25)
    if t > MATCHED:
        pop = np.maximum(pop, np.exp(-(((np.arange(N) - (t - MATCHED) * 60) / 3) ** 2)))
    col = blend(YELLOW, TEAL, matched)
    col = col + (np.array(rgb(INK)) - col) * (0.8 * pop)[:, None]
    boxes.add(SLOT, DECK, OUT_Z, 0.7, np.maximum(heights, 0.02), 0.7, col, line=1.2, glow=0.4 * pop)
    if t < WIDE_AT[-1]:
        (x, w, target), _ = probe_at(WIDE_AT, WIDE_SPOTS, t)
        reader(boxes, x, w - 0.02, TEAL if t >= PROVED else YELLOW, target)


def story(t):
    boxes = Boxes()
    repo_blocks(boxes, t)
    if t < SCOUT + 0.8:
        REPO_CAGE.add(boxes, t, DROP, TITLE - DROP, TEAL, height=40, leave=SCOUT - 0.45, glow=0.35)
    tray(boxes, t)
    loop(boxes, t)
    answer_key(boxes, t)
    cage(boxes, t)
    planted(boxes, t)
    proved(boxes, t)
    camera = aim(STORY, t)
    for when, size in ((DROP + 0.05, 5), (TITLE, 14), (HEAT, 8), (WALLS, 9), (HIT, 24), (FIT, 5)):
        if 0 <= t - when < 0.7:  # Knocks, held for two frames each like the rest of the theme.
            k = size * exp(-(t - when) * 6)
            beat = int((t - when) * 30)
            camera.sx += k * sin(beat * 2.4 + 1)
            camera.sy += k * cos(beat * 3.1)
    if t < LIFT + 1:
        centre, reach = (0, 0, 0), 36
    elif EDGE < t < PROVED:
        centre, reach = (-8, 0, 0), 17
    else:
        centre, reach = (0, 0, 2), 24
    sink = 26 * swing(t - LIFT, 1.3) ** 2
    level = -sink if t < LIFT + 1.3 else -1.0
    return boxes, camera, centre, reach, level


# ---------------------------------------------------------------- 4,887 checks

COLUMNS, CHECKED = 90, 4887
_at = np.arange(CHECKED)
CX, CZ = _at % COLUMNS - COLUMNS / 2 + 0.5, _at // COLUMNS - 27.0
_roll = np.random.default_rng(5).random(CHECKED)
_front = (CX * 0.8 + CZ * 0.9 + 60) / 122
CHECK_AT = TESTS + 0.35 + (TESTED - TESTS - 0.6) * np.clip(_front * 0.92 + 0.08 * _roll, 0, 1)


def tests(t):
    boxes = Boxes()
    age = t - CHECK_AT
    lit = np.clip(age / 0.06, 0, 1)
    pop = np.where(age > 0, np.exp(-4.5 * np.maximum(age, 0)), 0)
    done = np.exp(-((((t - TESTED) * 70 - np.hypot(CX, CZ)) / 5) ** 2)) if t > TESTED else 0
    col = blend(KEY, PANEL, lit)
    col = col + (np.array(rgb(TEAL)) - col) * np.clip(pop * 1.3 + done, 0, 1)[:, None]
    height = 0.3 + 0.25 * lit + 2.6 * pop * np.clip(age / 0.05, 0, 1) + 1.2 * done
    boxes.add(CX, 0, CZ, 0.8, height, 0.8, col, line=0.8, edge=RULE, glow=0.35 * np.clip(pop + done, 0, 1))
    k = (t - TESTS) / (RACE - TESTS)
    return boxes, Camera(0, 0, 0, -40 + 9 * k, 40 + 3 * k, 17.4 + 0.6 * k, 960, 560), (0, 0, 0), 56, 0


# ---------------------------------------------------------------- the race

LAP = (FINISH - GO) * AFTER_US / BEFORE_US
LANE, STEP = -8.2, 1.35


def race(t):
    boxes = Boxes()
    now = min(max(t - GO, 0), FINISH - GO)
    boxes.add(0, 0, LANE, N + 1.4, 0.4, 2.2, ALT, line=2)
    boxes.add(0, 0, STEP * 4, N + 1.4, 0.4, STEP * 9 + 1.1, ALT, line=2)
    boxes.add(SLOT, 0.4, LANE, 0.88, 0.05, 0.88, SUNK)
    head = now / (FINISH - GO) * N
    part = np.clip(head - np.arange(N), 0, 1)
    boxes.add(SLOT, 0.4, LANE, 0.72, np.maximum(ANS * 0.9 * part, 0.001), 0.72, INK, line=1.2)
    if 0 < now < FINISH - GO:
        x = SLOT[0] - 0.5 + head
        boxes.add(x, 0.4, LANE, 0.1, 3.4, 1.3, YELLOW, glow=1)
    for lap in range(9):
        z = STEP * lap
        boxes.add(SLOT, 0.4, z, 0.88, 0.05, 0.88, SUNK)
        head = np.clip((now - lap * LAP) / LAP, 0, 1) * N
        part = np.clip(head - np.arange(N), 0, 1)
        age = now - (lap + 1) * LAP
        flash = exp(-age * 5) if age > 0 else 0.0
        col = blend(TEAL, INK, np.array([0.75 * flash]))
        boxes.add(
            SLOT, 0.4, z, 0.72, np.maximum(ANS * 0.9 * part, 0.001), 0.72, col, line=1.2, glow=0.3 * flash
        )
        if 0 < head < N and now < FINISH - GO:
            x = SLOT[0] - 0.5 + head
            boxes.add(x, 0.4, z, 0.1, 3.4, 1.2, TEAL, glow=1)
    k = (t - RACE) / (MERGED - RACE)
    return boxes, Camera(0, 0, 2, mix(-25, -19, k), mix(34, 37, k), 39 + k, 930, 578), (0, 0, 2), 26, -0.6


# ---------------------------------------------------------------- merged, and the outro

PLACES = [
    ("rafat/wavelib", 40, 26, -51, 0),
    ("h-shiono/MRTKLIB", 56, 36, 3, 0),
    ("cycfi/q", 40, 26, 57, 0),
]


def repos(boxes, t, stamps, dimmed=0.0):
    for (name, w, d, x, z), when in zip(PLACES, stamps):
        k = city(name, w, d)
        far = np.hypot(k.x, k.z)
        tau = t - when - far / 55
        wave = np.where(tau > 0, np.exp(-3.5 * np.maximum(tau, 0)) * np.sin(10 * tau).clip(0), 0)
        on = np.clip((t - when) / 0.12, 0, 1) * k.touched
        height = k.rest * 0.9 + 2.2 * wave + on * 3.2 * float(spring(max(0.0, t - when), 0.4, 6))
        col = blend(SURFACE, KEY, k.shade)
        lit = np.clip(on + 0.55 * wave, 0, 1)
        col = col + (np.array(rgb(TEAL)) - col) * lit[:, None]
        boxes.add(x, -0.6, z, w + 1.4, 0.6, d + 1.4, SURFACE, line=2)
        boxes.add(x + k.x, 0, z + k.z, k.w, height, k.d, col, edge="4A4C4A", line=0.7, glow=0.4 * lit)


def merged(t):
    boxes = Boxes()
    repos(boxes, t, STAMPS)
    k = swing(t - MERGED, OUTRO - MERGED)
    pull = out(t - MERGED, 2.0)
    camera = Camera(mix(-24, 3, pull), 0, 0, -26 + 5 * k, 40, mix(16, 12.2, pull), 960, 560)
    return boxes, camera, (3, 0, 0), 92, -0.6


def outro(t):
    boxes = Boxes()
    k = CITY
    far = np.hypot(k.x, k.z)
    tau = t - SHUT - far / 34
    wave = np.where(tau > 0, np.exp(-3.2 * np.maximum(tau, 0)) * np.sin(9 * tau).clip(0), 0)
    done = np.clip(tau / 0.2, 0, 1) * (0.35 + 0.65 * k.touched)
    col = blend(SURFACE, KEY, k.shade)
    col = col + (np.array(rgb(PANEL)) - col) * (0.6 * done)[:, None]
    boxes.add(k.x, 0, k.z, k.w, k.rest + 2.2 * wave, k.d, col, line=1.2)
    REPO_CAGE.add(boxes, t, SHUT - 0.5, 0.5, TEAL, height=40, glow=0.35)
    u = (t - OUTRO) / (LENGTH - OUTRO)
    camera = Camera(0, 0, 0, -30 - 5 * u, 38, 24.2 + 0.8 * u, 960, 584)
    if 0 <= t - SHUT < 0.6:
        camera.sx += 14 * exp(-(t - SHUT) * 6) * sin(int((t - SHUT) * 30) * 2.4 + 1)
    return boxes, camera, (0, 0, 0), 36, 0


SHOTS = (story, tests, race, merged, outro)
VEIL = (0.45, 0.35, 0.55, 0.35, 0.45)


def scene(t):
    return sum(t >= cut for cut in CUTS)
