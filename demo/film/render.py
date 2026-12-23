"""Render the film.

    uv run --with moderngl --with pycairo --with numpy python -m demo.film.render

Pass times in seconds to write stills to demo/film/stills/ instead.
"""

import multiprocessing as mp
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from . import paint, shots, words
from .field import Field
from .narration import LINES
from .stage import Stage, rgb
from .timeline import CUTS, LENGTH, SPOKEN, TITLE

W, H, FPS, SHUTTER = 1920, 1080, 60, 4
OUT = Path(__file__).resolve().parents[1]
FADE = 0.35


def start():
    global field, stage
    field = Field(W, H)
    stage = Stage(field.ctx, W, H)


def shot(k, time, poster=False):
    """One finished frame of one shot, even a little past its cut."""
    draw = shots.SHOTS[k]
    moments = [draw(time + j / FPS / 2 / SHUTTER) for j in range(SHUTTER)]
    veil = shots.VEIL[k]
    surface = stage.draw(field.draw(time, CUTS + (TITLE,)), (*rgb("101211"), veil), moments)
    camera = moments[0][1]
    if k == 0:
        words.glitch(surface, time, camera)
    paint.begin(surface)
    words.WORDS[k](time, camera, poster)
    return surface


def pixels(surface):
    surface.flush()
    return np.ndarray((H, W, 4), np.uint8, surface.get_data())


def frame(time, poster=False):
    k = shots.scene(time)
    surface = shot(k, time, poster)
    if k and time - CUTS[k - 1] < FADE:
        # The site's datamosh as a cut: old blocks slide and split before they give way.
        old, new = pixels(shot(k - 1, time)), pixels(surface)
        q = int((time - CUTS[k - 1]) * 20) / 20 / FADE
        rng = np.random.default_rng(k)
        size = 60
        turn = rng.random((H // size, W // size))
        push = rng.integers(-2, 3, (H // size, W // size))
        for by, bx in zip(*np.nonzero(turn > q)):
            y, x = by * size, bx * size
            for channel, split in ((0, -1), (1, 0), (2, 1)):
                shift = int(push[by, bx] * size * q * 1.5 + split * 26 * q)
                xs = np.clip(np.arange(x, x + size) + shift, 0, W - 1)
                new[y : y + size, x : x + size, channel] = old[y : y + size][:, xs, channel]
        surface.mark_dirty()
    paint.begin(surface)
    words.captions(time)
    if time > LENGTH - 0.4:
        paint.box(0, 0, W, H, paint.SUNK, paint.ramp(time - LENGTH + 0.4, 0.36))
    return surface


def encoded(i):
    return bytes(pixels(frame(i / FPS)))


def subtitles(path):
    """The narration as an SRT file, one sentence or long clause at a time."""
    cues = []
    for key, text, _ in LINES:
        start, length, _, timed = SPOKEN[key]
        words = text.split()
        assert len(words) == len(timed), f"Run voice.py again: {key} has changed"
        first = 0
        for i, word in enumerate(words):
            shown = " ".join(words[first : i + 1])
            if word[-1] in ".?" or (word[-1] in ",:" and len(shown) > 38) or i == len(words) - 1:
                end = start + (timed[i + 1][1] if i + 1 < len(words) else length)
                cues.append((start + timed[first][1], end, shown))
                first = i + 1

    def clock(t):
        ms = round(t * 1000)
        return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"

    path.write_text("\n".join(f"{n}\n{clock(a)} --> {clock(b)}\n{s}\n" for n, (a, b, s) in enumerate(cues, 1)))


def main():
    if len(sys.argv) > 1:
        start()
        folder = OUT / "film" / "stills"
        folder.mkdir(exist_ok=True)
        for t in sys.argv[1:]:  # Git ignores this folder.
            frame(float(t)).write_to_png(str(folder / f"{float(t):06.2f}.png"))
        return
    from .score import soundtrack

    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        movie, poster, wav = (Path(tmp) / n for n in ("rattlecage.mp4", "poster.png", "score.wav"))
        soundtrack(wav)
        subtitles(OUT / "rattlecage.srt")
        cmd = ["ffmpeg", "-hide_banner", "-loglevel", "warning", "-y"]
        cmd += [
            "-f",
            "rawvideo",
            "-pix_fmt",
            "bgr0",
            "-s",
            f"{W}x{H}",
            "-r",
            str(FPS),
            "-i",
            "-",
            "-i",
            str(wav),
            "-i",
            str(OUT / "rattlecage.srt"),
        ]
        cmd += ["-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:s", "mov_text", "-metadata:s:s:0", "language=eng"]
        cmd += ["-c:v", "libx264", "-crf", "33", "-preset", "slow", "-pix_fmt", "yuv420p"]
        cmd += ["-c:a", "aac", "-b:a", "192k", "-metadata", "title=rattlecage", "-movflags", "+faststart"]
        with mp.get_context("spawn").Pool(8, start) as pool:
            with subprocess.Popen([*cmd, str(movie)], stdin=subprocess.PIPE) as ff:
                for data in pool.imap(encoded, range(round(FPS * LENGTH)), 15):
                    ff.stdin.write(data)
        if ff.returncode:
            sys.exit(ff.returncode)
        start()
        frame(TITLE + 1.6, True).write_to_png(str(poster))
        movie.replace(OUT / movie.name)
        poster.replace(OUT / poster.name)


if __name__ == "__main__":
    main()
