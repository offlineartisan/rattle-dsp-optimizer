"""Everything flat: captions, code windows, tags and the glitch behind the cage bars."""

from math import exp

import numpy as np

from . import paint as p
from .kernel import CHECKS, FILTER, N, SHIPPED, TAPS
from .paint import CYAN, DIM, INK, KEY, PINK, RULE, TEAL, YELLOW
from .shots import (
    BIG, BUG_AT, BUG_SPOTS, CHECK_AT, CITY, DECK, DEMO_AT, DEMO_SPOTS, FOUR_AT, FOUR_SPOTS, HOT_X, HOT_Z, IN_Z, KEY_Z,
    LANE, LAP, LOOP_CAGE, MATCH_AT, OUT_Z, PLACES, SAMPLE, SHIPPED_SPOTS, SIG, SLOT, SMALL, STEP, WIDE_SPOTS, probe_at,
)  # fmt: skip
from .timeline import *  # noqa: F403
from .timeline import mix, out, ramp, swing

PROMPT = "put this repo in a rattlecage"
URL = "github.com/offlineartisan/rattlecage"

CAPTIONS = [
    (SCAN, HEAT + 2.6, "Find the loop that takes the time."),
    (DEMO - 0.6, LOOP - 1.2, "One output is a weighted sum of eight inputs."),
    (LOOP, CHECK - 0.6, "The first outputs reach back past the start."),
    (CHECK - 0.3, FREEZE - 0.4, "So the original checks on every step."),
    (FREEZE, IDEA - 0.2, "Its output becomes the answer key."),
    (FIRST - 0.4, FOUR - 0.9, "Only the first seven outputs can wrap."),
    (FOUR - 0.5, CATCH - 0.2, "The rest need no checks, so take four at once."),
    (CATCH + 0.2, CAGE - 0.5, "Start one step early, and you leave the array."),
    (CAGE + 0.3, WALLS - 0.4, "Rebuild the loop with a proof around it."),
    (WALLS, say("three") - 0.3, "A test tries some inputs. A proof covers them all."),
    (PLANT, EDGE - 0.3, "Plant a bug by changing one character."),
    (EDGE, REFUSED - 0.6, "Now the fast part starts too early."),
    (REFUSED, FIX - 0.3, "The checker refuses the proof."),
    (FIX, WIDE_RUN - 0.5, "Undo it, and the proof goes through."),
    (WIDE_RUN, say("both") - 0.5, "Four outputs at a time, with no checks."),
    (say("both"), CARRY - 0.7, "Proved safe, and it matches the answer key."),
    (CARRY, BEHIND - 1.0, "Carry the idea back to plain C."),
    (BEHIND - 0.5, TESTS - 0.3, "The proof stays behind, so test the C."),
    (TESTS + 0.4, RACE - 0.3, "Test it against the original, bit for bit."),
    (RACE + 0.4, MERGED - 0.3, "The same job, slowed about 45,000 times."),
    (MERGED + 0.4, OUTRO - 0.3, "Merged upstream, in each library's own language."),
]

K, V, F, S = TEAL, INK, CYAN, DIM
SHIPPED_C = [
    [("for", K), (" (i = ", V), ("0", YELLOW), ("; i < len_cA; ++i) {", V)],
    [("  t = i;", V)],
    [("  cA[i] = filt[", V), ("0", YELLOW), ("] * inp[t];", V)],
    [("  for", K), (" (l = ", V), ("1", YELLOW), ("; l < len_avg; l++) {", V)],
    [("    t -= M;", V)],
    [("    while", K), (" (t >= len_cA) t -= len_cA;", V)],
    [("    while", K), (" (t < ", V), ("0", YELLOW), (")       t += len_cA;", V)],
    [("    cA[i] += filt[l] * inp[t];", V)],
    [("  }", V)],
    [("}", V)],
]
RATTLE = [
    [("let", K), (" span = (len_avg - ", V), ("1", YELLOW), (") * m;", V)],
    [("'pre", S), (": ", V), ("while", K), (" i < span {", V)],
    [("    modwt_per_scalar_one", F), ("(i, …);", V)],
    [("}", V)],
    [("'vec8", S), (": ", V), ("while", K), (" i + ", V), ("4", YELLOW), (" <= n {", V)],
    [("    let", K), (" x7 = ", V), ("load_f64x4", F), ("(inp, i - ", V), ("7", YELLOW), (" * m);", V)],
    [("    …", V)],
    [("    store_f64x4", F), ("(ca, i, sum_a);", V)],
    [("}", V)],
]
MERGED_C = [
    [("for", K), (" (; i + ", V), ("4", YELLOW), (" <= len_cA; i += ", V), ("4", YELLOW), (") {", V)],
    [("  …", V)],
    [("  for", K), (" (l = ", V), ("1", YELLOW), ("; l < ", V), ("8", YELLOW), ("; ++l) {", V)],
    [("    const double", K), (" *pl = inp + (i - l * M);", V)],
    [("    for", K), (" (k = ", V), ("0", YELLOW), ("; k < ", V), ("4", YELLOW), ("; ++k)", V)],
    [("      sa[k] += cl * pl[k];", V)],
    [("  }", V)],
    [("  for", K), (" (k = ", V), ("0", YELLOW), ("; k < ", V), ("4", YELLOW), ("; ++k)", V)],
    [("    cA[i + k] = sa[k];", V)],
    [("}", V)],
]


def captions(t):
    for start, end, s in CAPTIONS:
        if start <= t < end + 0.1:
            p.caption(t - start, s, end - 0.1 - t)


def typed(t, x, y, s, size, span):
    p.text(x, y, ">", size, TEAL, bold=True)
    x += size * 1.1
    shown = s[: int(len(s) * ramp(t, span) + 1e-6)]
    x += p.text(x, y, shown, size)
    if t < span or t % 1 < 0.5:
        p.box(x + 5, y - 0.78 * size, 0.52 * size, 0.96 * size, TEAL)


def prompt_card(t, start, span, enter, y, gone=None):
    w, h = 1210, 150
    x = (p.W - w) / 2
    press = 6 * exp(-(t - enter) * 12) if t >= enter else 0
    if p.window(t - start + 0.3, x, y + press, w, h, border=TEAL if 0 <= t - enter < 0.25 else RULE, gone=gone):
        typed(t - start, x + 50, y + press + 93, PROMPT, 54, span)


def link(camera, x0, x1, col, y=3.9):
    """The path a sample takes from the input row to the output that is being summed."""
    a = camera.screen(x0, y, IN_Z)
    b = camera.screen(x1, y, OUT_Z)
    p.path([a, b, camera.screen(x1, 0.7, OUT_Z)], col, 3)
    for x, z in ((a[0], a[1]), (b[0], b[1])):
        p.box(x - 6, z - 6, 12, 12, col)


def opening(t, camera, poster):
    for block, when, until in ((BIG, BLOCKS, TYPE - 1.2), (SMALL, BIGGER, TYPE - 1.2)):
        if when <= t < until:
            at = camera.screen(CITY.x[block], CITY.rest[block], CITY.z[block])
            p.tag(t - when, *at, f"{CITY.lines[block]:.0f} lines", CYAN, dx=90, dy=-110, sub="one function")
    prompt_card(t, TYPE, TYPED, ENTER, 477, gone=t - TITLE + 0.3 if t > TITLE - 0.3 else None)
    if t < TITLE:
        return
    w, h = 1240, 360
    x, y = (p.W - w) / 2, 372
    if p.window(t - TITLE + 0.05, x, y, w, h, gone=t - SCOUT + 0.35 if t > SCOUT - 0.35 else None):
        p.headline(t - TITLE - 0.05, p.W / 2, y + 205, "rattlecage", 176, centre=True)
        a = out(t - TITLE - 0.55, 0.4)
        if a:
            p.text(
                p.W / 2,
                y + 292,
                "Agent skills for faster signal-processing code",
                34,
                DIM,
                alpha=a,
                centre=True,
            )
    if poster:
        p.window(1, 750, 792, 420, 92)
        p.text(p.W / 2, 850, "▶  Watch the demo", 32, INK, centre=True)


def explain(t, camera):
    """The parts of the tray, then how one output is made."""
    for when, z, name, dy in ((INPUTS, IN_Z, "input", -50), (OUTPUTS, OUT_Z, "output", 110)):
        if when + 0.4 <= t < DEMO - 1.4:
            p.tag(t - when - 0.4, *camera.screen(SLOT[0] - 0.5, DECK, z), name, INK, dx=-50, dy=dy, right=True)
    if DEMO <= t < LOOP - 0.9:
        k = min(int(np.searchsorted(DEMO_AT, t, "right")) - 1, 2 * TAPS - 1)
        (a, _, b), _ = probe_at(DEMO_AT, DEMO_SPOTS, t)
        link(camera, a, b, YELLOW)
        i, l = SAMPLE + k // TAPS, k % TAPS
        if t >= WEIGHTS:  # The weight each input is multiplied by.
            for m in range(l + 1):
                x, y = camera.screen(SLOT[i - m], DECK + SIG[i - m], IN_Z - 0.35)
                s = f"{FILTER[m]:.2f}".replace("0.", ".").replace("-", "−")
                p.box(x - 31, y - 44, 62, 30, "101211", 0.85)
                p.text(x, y - 21, s, 21, YELLOW, bold=True, centre=True)


def ideas(t, camera):
    if FIRST + 0.7 <= t < EARLY:
        at = camera.screen(SLOT[1], DECK + 1.7, OUT_Z + 0.75)
        p.tag(t - FIRST - 0.7, *at, "can wrap", YELLOW, dx=-50, dy=150)
    if REST + 1.2 <= t < CATCH + 0.6:
        at = camera.screen(SLOT[27], DECK + 1.7, OUT_Z + 0.75)
        p.tag(t - REST - 1.2, *at, "never wrap", TEAL, dx=40, dy=150)
    if FOUR + 0.5 <= t < CATCH - 0.4:
        (a, _, b), _ = probe_at(FOUR_AT, FOUR_SPOTS, t)
        link(camera, a, b, TEAL)
    if OURS <= t < CAGE - 0.2:
        at = camera.screen(SLOT[0] - 1, DECK + 1.4, IN_Z)
        p.tag(t - OURS, *at, "outside the array", PINK, dx=-60, dy=-130)


def original(t, camera):
    if not LOOP - 0.3 <= t < KEYED - 0.4:
        return
    k = int(np.searchsorted(SHIPPED_AT, t, "right")) - 1
    running = 0 <= k < len(SHIPPED)
    if running:
        (a, _, b), _ = probe_at(SHIPPED_AT, SHIPPED_SPOTS, t)
        link(camera, a, b, YELLOW)
        if SHIPPED[k][3] and t < SHIPPED_AT[32]:  # Show where a read off the front ends up.
            shown = np.linspace(0, swing(t - SHIPPED_AT[k], min(0.8, SHIPPED_AT[k + 1] - SHIPPED_AT[k])), 40)
            arc = [camera.screen(SLOT[0] - 1 + N * u, 3.9 + 1.5 * np.sin(np.pi * u), IN_Z) for u in shown]
            p.path(arc, YELLOW, 4, a=1 - ramp(t - SHIPPED_AT[k + 1] + 0.1, 0.1), dash=[12, 9])
    x, y, w = 1108, 60, 716
    if not p.window(
        t - CHECK + 1.4,
        x,
        y,
        w,
        54 + 10 * 37 + 90,
        "src/wavelib.c",
        "modwt_per, as shipped",
        gone=t - KEYED + 0.6 if t > KEYED - 0.6 else None,
    ):
        return
    top = y + 92
    if running:
        _, l, *_ = SHIPPED[k]
        step = SHIPPED_AT[k + 1] - SHIPPED_AT[k]
        phase = (t - SHIPPED_AT[k]) / step
        rows = [2] if l == 0 else [5, 6, 7] if step < 0.1 else [5] if phase < 0.35 else [6] if phase < 0.75 else [7]
        for r in rows:
            check = r in (5, 6)
            p.box(x + 2, top + r * 37 - 28, w - 4, 37, YELLOW if check else RULE, 0.26 if check else 0.35)
            p.box(x + 2, top + r * 37 - 28, 6, 37, YELLOW if check else INK)
    p.code(x + 28, top, SHIPPED_C, 25, 37)
    foot = y + 54 + 10 * 37 + 22
    p.box(x + 2, foot, w - 4, 2, RULE)
    count = 0 if k < 0 else CHECKS if not running else SHIPPED[k][5]
    p.text(x + 28, foot + 44, "wraparound checks", 27, DIM)
    p.text(x + w - 28, foot + 46, str(count), 38, YELLOW, bold=True, right=True)


def key_tag(t, camera):
    if KEYED + 0.9 <= t < FIRST - 0.4 or WIDE_RUN - 0.2 <= t < MATCHED:
        start = KEYED + 0.9 if t < WIDE_RUN - 0.5 else WIDE_RUN - 0.2
        p.tag(t - start, *camera.screen(SLOT[-1] + 0.6, 0.3, KEY_Z), "answer key", CYAN, dx=36, dy=40)


def rattle_code(t, camera):
    if not CAGE + 1.4 <= t < PROVED:
        return
    x, y, w = 1108, 60, 716
    if not p.window(
        t - CAGE - 1.4,
        x,
        y,
        w,
        54 + 9 * 38 + 26,
        "opt_wavelib/src/lib.rt",
        "Rattle",
        gone=t - PROVED + 0.2 if t > PROVED - 0.2 else None,
    ):
        return
    top = y + 94
    lines = [list(r) for r in RATTLE]
    bug = SWAP <= t < FIX + 0.4
    if PLANT <= t < FIX + 0.6:
        hot = t < EDGE or t > FIX - 0.1
        p.box(x + 2, top - 28, w - 4, 38, PINK if bug else TEAL if t > FIX else RULE, 0.3 if hot else 0.2)
        p.box(x + 2, top - 28, 6, 38, PINK if bug else TEAL if t > FIX else INK)
    if bug:
        lines[0][2] = ("2", PINK)
    if REFUSED <= t < FIX:
        p.box(x + 2, top + 5 * 38 - 28, w - 4, 38, PINK, 0.3)
        p.box(x + 2, top + 5 * 38 - 28, 6, 38, PINK)
    unit = p.code(x + 28, top, lines, 25, 38)
    if PLANT <= t < SWAP or FIX - 0.1 <= t < FIX + 0.4:
        col = len("let span = (len_avg - ")
        p.box(x + 28 + unit * col - 2, top - 23, unit + 4, 30, PINK if t < FIX - 0.5 else TEAL, 0.75)


def verdict(t):
    """What `bazel test` printed for this exact change, and for the kernel without it."""
    x, w = 1108, 716
    if REFUSED <= t < FIX + 0.2:
        y = 500
        if p.window(
            t - REFUSED,
            x,
            y,
            w,
            268,
            "bazel test //opt_wavelib:all",
            "FAILED",
            border=PINK,
            gone=t - FIX if t > FIX else None,
        ):
            p.text(x + 28, y + 98, "goal overflow_sub-x7, line 883 :", 25, DIM)
            p.text(x + 28, y + 140, "(7 * args.m) ≤ vec8.i", 30, INK, bold=True)
            if t > SIX:
                p.box(x + 28, y + 166, w - 56, 2, RULE)
                p.text(x + 28, y + 224, "7 ≤ 6", 44, PINK, bold=True)
                p.text(x + 184, y + 220, "false: one read before the start", 25, INK)
    if PROVED + 0.9 <= t < CARRY + 0.2:
        y = 60
        if p.window(
            t - PROVED - 0.9,
            x,
            y,
            w,
            122,
            "bazel test //opt_wavelib:all",
            border=TEAL,
            gone=t - CARRY if t > CARRY else None,
        ):
            p.text(x + 28, y + 98, "wavelib_opt_test", 28, INK)
            p.text(x + w - 28, y + 98, "PASSED", 30, TEAL, bold=True, right=True)


def coverage(t):
    """Every square is one possible input. A test visits a few, and a proof answers for them all."""
    start, end = say("proof") - 0.3, BOUNDS - 0.2
    x, y, w, cols, rows, size = 1108, 484, 716, 30, 10, 22
    if not start <= t < end or not p.window(t - start, x, y, w, 344, gone=t - end + 0.2 if t > end - 0.2 else None):
        return
    tried = np.random.default_rng(4).choice(cols * rows, 9, replace=False)
    since = t - say("proof", "covers")
    for i in range(cols * rows):
        cx, cy = i % cols, i // cols
        a = 0.85 * ramp(since - (cx + cy) * 0.035, 0.3)
        p.box(x + 29 + cx * size, y + 30 + cy * size, size - 5, size - 5, KEY)
        if a:
            p.box(x + 29 + cx * size, y + 30 + cy * size, size - 5, size - 5, TEAL, a)
        for k in np.flatnonzero(tried == i):
            if since < 0 and t > say("proof", "tries") + k * 0.12:
                p.box(x + 29 + cx * size, y + 30 + cy * size, size - 5, size - 5, YELLOW)
    s, col = ("a proof: every input", TEAL) if since > 0 else ("a test: a few inputs", YELLOW)
    p.text(x + 29, y + 306, s, 30, col, bold=True)


def cage_tags(t, camera):
    if BOUNDS <= t < PLANT + 0.3:
        c = LOOP_CAGE
        for when, at, s, dx, dy in (
            (BOUNDS, (c.x0, c.top, c.z1), "every read in bounds", 30, -60),
            (OVERFLOW, (c.x0 + 6, c.top, c.z0), "no overflow", 30, -50),
            (FINISHES, (c.x1, c.base, c.z1), "always finishes", 20, 130),
        ):
            if t >= when:
                p.tag(t - when, *camera.screen(*at), s, INK, dx=dx, dy=dy, right=s == "always finishes")


def matching(t, camera):
    if not WIDE_RUN - 0.1 <= t < CARRY + 0.2:
        return
    count = int((MATCH_AT <= t).sum())
    w = 470
    if p.window(t - WIDE_RUN - 0.2, 1354, 206, w, 132, gone=t - CARRY if t > CARRY else None):
        p.text(1354 + 28, 252, "outputs that match", 25, DIM)
        p.text(1354 + 28, 318, f"{count}", 60, TEAL, bold=True)
        p.text(1354 + w - 28, 316, f"of {N}", 36, INK, right=True)


def carry(t, camera):
    if t < CARRY + 0.7:
        return
    x, y, w, h = 1010, 180, 814, 54 + 10 * 40 + 34
    k = swing(t - CARRY - 0.7, 1.1)
    if k < 1:  # The idea leaves the cage as an outline and opens into a C file.
        a = camera.screen(4, 1.4, OUT_Z)
        for lag in (0, 0.06, 0.12):
            q = swing(t - CARRY - 0.7 - lag, 1.1)
            sx, sy = mix(a[0] - 50, x, q), mix(a[1] - 40, y, q)
            sw, sh = mix(100, w, q), mix(80, h, q)
            p.path(
                [(sx, sy), (sx + sw, sy), (sx + sw, sy + sh), (sx, sy + sh), (sx, sy), (sx + 1, sy)],
                TEAL,
                4,
                1 - lag * 6,
            )
        return
    age = t - CARRY - 1.8
    p.window(age, x, y, w, h, "src/wtmath.c", "C99, no Rattle")
    shown = int(len(MERGED_C) * ramp(age, 2.4) + 0.999)
    p.code(x + 30, y + 96, MERGED_C[:shown], 26, 40)
    if t > BEHIND:
        p.tag(
            t - BEHIND,
            *camera.screen(LOOP_CAGE.x0 + 3, LOOP_CAGE.base, LOOP_CAGE.z1),
            "the proof covers this kernel",
            TEAL,
            dx=20,
            dy=290,
            sub="x86-64 Linux",
        )


def around(points):
    """Convex hull, by gift wrapping."""
    hull = [min(points)]
    while len(hull) < 2 or hull[-1] != hull[0]:
        ox, oy = hull[-1]
        best = None
        for q in points:
            if q == hull[-1]:
                continue
            if best is None or (best[0] - ox) * (q[1] - oy) - (best[1] - oy) * (q[0] - ox) < 0:
                best = q
        hull.append(best)
    return hull[:-1]


def glitch(surface, t, camera):
    """The bad read tears the picture up, but only between the bars."""
    k = 0.9 * exp(-(t - HIT - 0.15) / 0.6) if HIT + 0.15 <= t < HIT + 1.8 else 0
    if not k:
        return
    c = LOOP_CAGE
    hull = around(
        [camera.screen(x, y, z) for x in (c.x0, c.x0 + 13) for y in (c.base, c.top) for z in (c.z0, c.z1)]
    )
    surface.flush()
    frame = np.ndarray((p.H, p.W, 4), np.uint8, surface.get_data())
    src = frame.copy()
    rng = np.random.default_rng(int(t * 8))
    size = 40
    for by in range(0, p.H, size):
        for bx in range(0, 1100, size):
            mx, my = bx + size / 2, by + size / 2
            if rng.random() > 0.75 * k:
                continue
            side = [
                (b[0] - a[0]) * (my - a[1]) - (b[1] - a[1]) * (mx - a[0])
                for a, b in zip(hull, hull[1:] + hull[:1])
            ]
            if not (min(side) >= 0 or max(side) <= 0):
                continue
            dx = int(rng.integers(-3, 4)) * size // 2
            for channel, extra in ((0, -10), (1, 0), (2, 10)):
                xs = np.clip(np.arange(bx, bx + size) + dx + int(extra * k), 0, p.W - 1)
                frame[by : by + size, bx : bx + size, channel] = src[by : by + size][:, xs, channel]
            if rng.random() < 0.3 * k:
                tint = np.array([0xD8, 0xA9, 0xE3] if rng.random() < 0.7 else [0xE6, 0xDF, 0xA5])
                cell = frame[by : by + size, bx : bx + size, :3]
                cell[:] = (cell * 0.45 + tint * 0.55).astype(np.uint8)
    surface.mark_dirty()


def story(t, camera, poster):
    if t < SCOUT:
        return opening(t, camera, poster)
    if HEAT + 0.6 <= t < LIFT + 0.1:
        p.tag(
            t - HEAT - 0.6,
            *camera.screen(HOT_X, 9.0, HOT_Z),
            "modwt_per()",
            YELLOW,
            dx=110,
            dy=-40,
            size=36,
            sub="33 lines, 88% of the time",
        )
    explain(t, camera)
    original(t, camera)
    ideas(t, camera)
    key_tag(t, camera)
    if EDGE <= t < FIX - 0.3 or AGAIN <= t < WIDE_AT[-1]:
        times, places = (BUG_AT, BUG_SPOTS) if t < FIX else (WIDE_AT, WIDE_SPOTS)
        (a, wide, b), _ = probe_at(times, places, t)
        if wide < 4:  # The edge outputs go by too fast to trace.
            pass
        elif t < HIT:
            link(camera, a, b, YELLOW)
        elif t > FIX:
            link(camera, a, b, TEAL if t >= PROVED else YELLOW)
    cage_tags(t, camera)
    coverage(t)
    rattle_code(t, camera)
    verdict(t)
    matching(t, camera)
    carry(t, camera)


def tests(t, camera, poster):
    count = int((CHECK_AT <= t).sum())
    if p.window(t - TESTS - 0.1, 96, 72, 640, 216):
        p.text(132, 178, f"{count:,}", 104, TEAL, bold=True, spacing=-3)
        done = t >= TESTED
        p.text(134, 248, "checks, 0 differences" if done else "checks", 32, INK if done else DIM)


def race(t, camera, poster):
    now = min(max(t - GO, 0), FINISH - GO)
    laps = now / LAP
    p.tag(t - RACE - 0.1, *camera.screen(SLOT[0], 0.6, LANE), "original", INK, dx=-60, dy=-84, size=32)
    p.tag(t - RACE - 0.2, *camera.screen(SLOT[-1] + 1, 0.4, STEP * 8), "merged C", TEAL, dx=60, dy=60, size=32)
    x, y, w = 1294, 60, 530
    if p.window(t - RACE - 0.1, x, y, w, 236):
        p.text(x + 32, y + 52, "original", 28, INK, bold=True)
        p.text(x + 32, y + 88, "200.4 µs a pass", 24, DIM)
        p.text(x + w - 32, y + 80, f"{int(now / (FINISH - GO) * 10) / 10:.1f}×", 46, INK, bold=True, right=True)
        p.box(x + 32, y + 112, w - 64, 2, RULE)
        p.text(x + 32, y + 162, "merged C", 28, TEAL, bold=True)
        p.text(x + 32, y + 198, "23.4 µs a pass", 24, DIM)
        p.text(x + w - 32, y + 200, f"{laps:.1f}×", 84, TEAL, bold=True, right=True)
    if t > RACE + 0.4:
        s = "wavelib modwt, db4, N=1024, J=4  ·  Ryzen 9 7900X3D  ·  GCC 16.2.1 -O3"
        p.text(136, 1050, s, 22, INK, alpha=0.8)


def merged(t, camera, poster):
    named = ("wavelib #42", "MRTKLIB #817", "cycfi/q #110")
    what = ("wavelets, C", "satellite positioning, C", "audio DSP, C++")
    for k, ((_, w, d, x, z), when, s, sub) in enumerate(zip(PLACES, STAMPS, named, what)):
        if t >= when:
            at = camera.screen(x - w * 0.1, 1.5, z - d / 2)
            p.tag(t - when, *at, s, TEAL, dx=60 if k == 2 else 30, dy=-90, size=34, sub=sub, right=k == 2)


def outro(t, camera, poster):
    if RECAP[0] - 0.2 <= t < ASK - 0.4:
        x, y, w = 560, 330, 800
        if p.window(t - RECAP[0] + 0.2, x, y, w, 350, gone=t - ASK + 0.6 if t > ASK - 0.6 else None):
            for i, (when, line) in enumerate(zip(RECAP, ("Find the loop.", "Prove the risky part.", "Test the rest."))):
                a = out(t - when, 0.5)
                if a:
                    p.box(x + 56, y + 70 + i * 90, 16, 44, TEAL, a)
                    p.text(x + 100, y + 108 + i * 90, line, 46, INK, alpha=a)
    prompt_card(t, ASK, 2.0, SHUT - 1.7, 477, gone=t - SHUT + 0.15 if t > SHUT - 0.15 else None)
    if t < SHUT:
        return
    w, h = 1240, 360
    x, y = (p.W - w) / 2, 372
    if p.window(t - SHUT, x, y, w, h):
        p.headline(t - SHUT, p.W / 2, y + 205, "rattlecage", 176, centre=True)
        shown = URL[: int(len(URL) * out(t - SHUT - 0.3, 0.4))]
        p.text(p.W / 2, y + 296, shown, 38, TEAL, centre=True)


WORDS = (story, tests, race, merged, outro)
