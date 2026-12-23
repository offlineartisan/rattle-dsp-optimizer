"""The things in the film: repos drawn as fields of blocks, the sample tray and the cage."""

import json
from functools import cache
from pathlib import Path

import numpy as np

from .timeline import fall

REPOS = json.loads(Path(__file__).with_name("repos.json").read_text())


def _treemap(sizes, x, y, w, h):
    """Squarified treemap. Sizes are descending. Returns (x, y, w, h) per size."""
    sizes = np.asarray(sizes, float) * w * h / np.sum(sizes)
    cells, i = [], 0
    while i < len(sizes):
        side, best, j = min(w, h), np.inf, i + 1
        while j <= len(sizes):
            row = sizes[i:j]
            thick = row.sum() / side
            worst = max((row / thick).max() / thick, thick / (row / thick).min())
            if worst > best:
                break
            best, j = worst, j + 1
        row = sizes[i : j - 1]
        thick, at = row.sum() / side, 0.0
        for v in row:
            cells.append((x, y + at, thick, v / thick) if w >= h else (x + at, y, v / thick, thick))
            at += v / thick
        if w >= h:
            x, w = x + thick, w - thick
        else:
            y, h = y + thick, h - thick
        i = j - 1
    return cells


class City:
    """One block per function, sized by its line count and grouped by source file."""

    def __init__(self, repo, width, depth, street=0.5):
        files, loop = REPOS[repo]["files"], REPOS[repo].get("loop")
        order = sorted(range(len(files)), key=lambda k: -sum(files[k][0]))
        files = [files[k] for k in order]
        plots = _treemap([sum(f[0]) for f in files], -width / 2, -depth / 2, width, depth)
        rows, hot = [], []
        for k, ((lines, touched), (x, y, w, h)) in enumerate(zip(files, plots)):
            s = min(street, 0.25 * min(w, h))
            for i, (a, b, u, v) in enumerate(_treemap(lines, x + s / 2, y + s / 2, w - s, h - s)):
                rows.append((a + u / 2, b + v / 2, u, v, lines[i], k))
                hot.append(i in touched)
                if loop == [order[k], i]:
                    self.loop = len(rows) - 1
        x, z, w, d, self.lines, self.file = np.array(rows).T
        gap = np.minimum(0.14, 0.2 * np.minimum(w, d))
        self.x, self.z, self.w, self.d = x, z, w - gap, d - gap
        self.touched = np.array(hot)  # functions the merged pull request changed
        self.width, self.depth = width, depth
        roll = np.random.default_rng(3).random(len(x))
        self.rest = np.minimum(0.35 + 0.9 * roll**2, 0.3 + 0.8 * np.minimum(w, d))
        self.shade = np.where(self.file % 2 == 0, 1.0, 0.72)


@cache
def city(repo, width, depth):
    return City(repo, width, depth)


class Cage:
    """Bars around a box from (x0, z0) to (x1, z1), with the time each one lands."""

    def __init__(self, x0, x1, z0, z1, base, height, back, front, end, thick=0.12):
        self.x0, self.x1, self.z0, self.z1 = x0, x1, z0, z1
        self.base, self.top = base, base + height
        bars = []  # x, y, z, w, h, d, landing order from 0 to 1

        def post(x, z, order):
            bars.append((x, base, z, thick, height, thick, order))

        for x in np.linspace(x0, x1, back):
            post(x, z0, (x - x0) / (x1 - x0) * 0.8)
        for x in np.linspace(x0, x1, front):
            post(x, z1, (x - x0) / (x1 - x0) * 0.8 + 0.06)
        for x in (x0, x1):
            for z in np.linspace(z0, z1, end)[1:-1]:
                post(x, z, 0.9 if x == x0 else 0.95)
        mid, long, deep = (x0 + x1) / 2, x1 - x0 + thick, z1 - z0 + thick
        for y in (base, self.top):
            for z in (z0, z1):
                bars.append((mid, y, z, long, thick * 1.3, thick * 1.3, 0 if y == base else 1.0))
            for x in (x0, x1):
                bars.append((x, y, (z0 + z1) / 2, thick * 1.3, thick * 1.3, deep, 0 if y == base else 1.0))
        for x in np.linspace(x0, x1, front)[1:-1]:
            bars.append((x, self.top, (z0 + z1) / 2, thick * 0.7, thick * 0.7, deep, 1.0))
        self.bars = np.array(bars).T
        rng = np.random.default_rng(11)
        self.phase = rng.uniform(0, 2 * np.pi, len(bars))
        self.rate = rng.uniform(8, 13, len(bars))

    def corners(self):
        return [
            (x, y, z) for x in (self.x0, self.x1) for y in (self.base, self.top) for z in (self.z0, self.z1)
        ]

    def add(self, boxes, t, start, span, col, *, height=26, hit=None, leave=None, alpha=1.0, glow=0.35):
        """Drop the bars between start and start + span, shake them after hit, lift them after leave."""
        x, y, z, w, h, d, order = self.bars
        since = t - (start + order * span)
        up = fall(since, height)
        show = np.where(since > -0.2, alpha, 0.0)
        if leave is not None and t > leave:
            k = np.clip((t - leave - order * 0.3) / 0.4, 0, 1)
            up = up + height * 1.4 * k**2
            show = np.where(k < 1, show, 0.0)
        tilt, lean = 0.05 * np.sin(since * 60) * np.exp(-14 * np.maximum(since, 0)) * (since > 0), 0.0
        if hit is not None:
            near = (x if np.ndim(x) else np.full(len(z), x)) - self.x0
            tau = t - hit - near / 45
            force = np.where(tau > 0, np.exp(-2.6 * np.maximum(tau, 0) - near / 16), 0.0)
            tilt = tilt + 0.17 * force * np.sin(2 * np.pi * self.rate * tau + self.phase * 0.4)
            lean = 0.08 * force * np.sin(2 * np.pi * self.rate * 0.8 * tau + self.phase)
        long = np.maximum(w, d) > 1
        tilt, lean = np.where(long, tilt * 0.06, tilt), np.where(long, 0.0, lean)
        boxes.add(x, y + up, z, w, h, d, col, tilt=tilt, lean=lean, alpha=show, glow=glow)
