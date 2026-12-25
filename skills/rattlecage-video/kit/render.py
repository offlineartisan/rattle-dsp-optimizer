"""One line on what this film shows.

    python render.py            stills to ../stills, and all of them on ../stills/sheet.png
    python render.py 12.5 40    chosen stills
    python render.py film       the video
"""

import subprocess
import sys

import cairo as ca
from cues import CUT, LENGTH, NAME, RECAP, SRC, said, say
from demo.film import paint as p
from demo.film.field import Field
from demo.film.paint import CYAN, DIM, INK, KEY, PINK, RULE, SUNK, TEAL, YELLOW  # noqa: F401
from demo.film.timeline import mix, out, ramp, swing  # noqa: F401

W, H, FPS = 1920, 1080, 30
PANEL = (96, 156, 1728, 702)  # The main window. Its content starts at x=146 and ends at x=1774.
URL = "github.com/offlineartisan/rattlecage"
field = Field(W, H)
box, path, text = p.box, p.path, p.text

# Load the evidence here, and assert every number the narrator says against it.


def pop(t, when, d=0.3):
    """0 before a cue, then a quick ease to 1."""
    return out(t - when, d) if t >= when else 0


def fit(x, y, s, size, width, col=INK, **kw):
    """Text that must stay inside a card of this width."""
    used = p.measure(s, size, kw.get("bold", False))
    if used > width:
        raise ValueError(f"{s!r} is {used:.0f} px wide and the card has {width}")
    text(x, y, s, size, col, **kw)


def captions(t, *items):
    """(start, sentence) pairs, then the scene's end."""
    *items, end = items
    for i, (at, s) in enumerate(items):
        stop = (items[i + 1][0] if i + 1 < len(items) else end) - 0.2
        if at <= t < stop + 0.2:
            p.caption(t - at, s, stop - t)


# Chapter names in the header, and when each one lights up.
STEPS = (("BODY", CUT["body"]),)


def header(t):
    text(96, 92, "rattlecage", 36, TEAL, bold=True)
    now = sum(t >= at for _, at in STEPS) - 1
    x = 1822
    for i in reversed(range(len(STEPS))):
        name = STEPS[i][0]
        live = i == now and t < RECAP
        done = i < now or t >= RECAP
        w = p.measure(name, 25, live)
        text(x - w, 90, name, 25, TEAL if live or done else DIM, bold=live, alpha=1 if live else 0.75)
        box(x - w, 104, w, 4, TEAL if live or done else RULE, 1 if live else 0.45)
        x -= w + 40


# 1. The opening.
def hook(t):
    p.window(t + 0.05, *PANEL, "window title", "note on the right")
    p.headline(t - 0.15, 146, 390, "the hook", 120)


# 2. A scene, drawn on the narrator's words.
def body(t):
    p.window(t - CUT["body"], *PANEL, "the body")
    a = pop(t, say("body", "box"))
    if a:
        box(146, 330, 496, 200, KEY, 0.45 * a)
        box(146, 330, 12, 200, TEAL, a)
        fit(190, 446, "a box", 44, 420, bold=True, alpha=a)
    captions(t, (say("body"), "Every picture waits for a word."), RECAP)


# 3. The recap, then the end card.
END = said("recap") + 0.7


def recap(t):
    if t < END:
        x, y, w = 340, 330, 1240
        if p.window(t - RECAP, x, y, w, 320, gone=t - END + 0.2 if t > END - 0.2 else None):
            rows = ((say("recap"), "Change the words."), (say("recap", "and"), "The pictures move with them."))
            for i, (when, s) in enumerate(rows):
                a = pop(t, when, 0.4)
                if a:
                    box(x + 60, y + 78 + i * 110, 18, 54, TEAL, a)
                    text(x + 112, y + 122 + i * 110, s, 50, INK, alpha=a)
        return
    w, h = 1240, 400
    x, y = (W - w) / 2, 340
    if p.window(t - END, x, y, w, h):
        p.headline(t - END, W / 2, y + 205, "rattlecage", 176, centre=True)
        text(W / 2, y + 288, URL[: int(len(URL) * out(t - END - 0.3, 0.4))], 34, TEAL, centre=True)
        text(W / 2, y + 350, "AI agents made this film. The voice is synthetic.", 28, DIM, centre=True, alpha=ramp(t - END - 0.6, 0.3))


SCENES = ((0, hook), (CUT["body"], body), (RECAP, recap))


def frame(t):
    raw = bytearray(field.draw(t, tuple(CUT.values())).read())  # The shader returns top-down BGRX.
    surface = ca.ImageSurface.create_for_data(raw, ca.FORMAT_RGB24, W, H)
    p.begin(surface)
    box(0, 0, W, H, SUNK, 0.35)
    header(t)
    next(draw for at, draw in reversed(SCENES) if t >= at)(t)
    if t > LENGTH - 0.6:
        box(0, 0, W, H, SUNK, ramp(t - LENGTH + 0.6, 0.55))
    surface.flush()
    return surface, raw


# The last full moment of each scene. Add the busiest moment of any scene that clears itself partway.
STILLS = [at - 0.4 for at, _ in SCENES[1:]] + [END - 0.4, LENGTH - 1.2]


def stills(times):
    folder = SRC.parent / "stills"
    folder.mkdir(exist_ok=True)
    rows = (len(times) + 1) // 2
    sheet = ca.ImageSurface(ca.FORMAT_RGB24, W, H * rows // 2)
    c = ca.Context(sheet)
    c.scale(0.5, 0.5)
    for i, t in enumerate(times):
        shot = frame(t)[0]
        shot.write_to_png(str(folder / f"{t:06.2f}.png"))
        c.set_source_surface(shot, i % 2 * W, i // 2 * H)
        c.paint()
    sheet.write_to_png(str(folder / "sheet.png"))


def film():
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pixel_format", "bgr0", "-video_size", f"{W}x{H}"]
    cmd += ["-framerate", str(FPS), "-i", "-", "-i", SRC / "mix.wav", "-i", SRC.parent / f"{NAME}.srt"]
    cmd += ["-map", "0:v", "-map", "1:a", "-map", "2:s", "-c:v", "libx264", "-preset", "slow", "-crf", "22"]
    cmd += ["-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-c:s", "mov_text"]
    cmd += ["-metadata:s:s:0", "language=eng", "-movflags", "+faststart", SRC.parent / f"{NAME}.mp4"]
    proc = subprocess.Popen(list(map(str, cmd)), stdin=subprocess.PIPE)
    for i in range(FPS * LENGTH):
        proc.stdin.write(frame(i / FPS)[1])
    proc.stdin.close()
    assert proc.wait() == 0


if __name__ == "__main__":
    args = sys.argv[1:]
    film() if args == ["film"] else stills([float(a) for a in args] or STILLS)
