"""Write the soundtrack as a REAPER project: the narration line by line, and a MIDI track for each instrument.

Run `python -m demo.film.reaper` from the repository root. It rewrites
demo/reaper/rattlecage.rpp. The instruments sit beside it in Effects/.
"""

import tempfile
import uuid
from pathlib import Path

from .narration import LINES
from .score import DUCK, MUSIC_LEVEL, SR, VOICE_LEVEL, soundtrack
from .timeline import *  # noqa: F403

PROJECT = Path(__file__).parent.parent / "reaper" / "rattlecage.rpp"
TEMPO, BAR = 120, 2.0
PPQ = SR * 60 // TEMPO  # One tick per audio sample, so no note moves off its place in the film.
RING = {"brush": 500}  # CC72 steps per second of ring

PARTS = ["Pad", "Bass", "Kick", "Hats", "Snare", "Melody"]
GREY, BLUE, GOLD = (150, 150, 150), (90, 150, 220), (225, 150, 60)

SCENES = [
    (0, "The repo"), (SCOUT, "Find the loop"), (LIFT, "What the loop does"), (LOOP, "Why it checks"),
    (IDEA, "The idea"), (CAGE, "The proof"), (PLANT, "The bug"), (FIX, "The fix"), (CARRY, "Back to C"),
    (RACE, "The race"), (MERGED, "Merged"), (OUTRO, "Your turn"), (LENGTH, ""),
]  # fmt: skip
MARKERS = [
    (TITLE, "Title"), (HEAT, "Hot loop"), (WRAP, "First wrap"), (KEYED, "Answer key"), (FOUR, "Four at once"),
    (WALLS, "Cage shut"), (HIT, "Bug hits the wall"), (PROVED, "Proved"), (MATCHED, "All match"), (TESTS, "Tests"),
    (GO, "Go"), (FINISH, "Finish"), (SHUT, "Cage shut again"),
]  # fmt: skip


def guid(name):
    """The same name always gets the same id, so a rebuild with no changes writes the same file."""
    return "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "rattlecage/" + name)).upper() + "}"


def num(x):
    return f"{x:.10f}".rstrip("0").rstrip(".")


def spread(notes):
    """Give each note a channel where its pitch is free and nothing else needs different controls."""
    ends, controls, placed = {}, {}, []
    for n in sorted(notes, key=lambda n: n.start):
        on, off = round(n.start * SR), round(n.start * SR) + int(n.length * SR)
        cc = (64 + round(63 * n.pan), round(n.ring * RING.get(n.voice, 0)))
        for ch in range(16):
            if ends.get((ch, n.pitch), 0) <= on and controls.get((ch, on), cc) == cc:
                break
        else:
            raise ValueError(f"{n.track} needs more than 16 channels at {n.start:.3f} s")
        ends[ch, n.pitch], controls[ch, on] = off, cc
        placed.append((on, off, ch, cc, n))
    return placed


def phrases(placed):
    """Split a track into items that start and end on bars, with a break where a whole bar is empty."""
    bar = int(BAR * SR)
    out = []
    for p in placed:
        first, last = p[0] // bar, -(-p[1] // bar)
        if out and first <= out[-1][1]:
            out[-1][1] = max(out[-1][1], last)
            out[-1][2].append(p)
        else:
            out.append([first, last, [p]])
    return [(a * bar, b * bar, ps) for a, b, ps in out]


def midi(start, end, placed, top):
    events = []
    for on, off, ch, (pan, ring), n in placed:
        events.append((off, 0, f"8{ch:x} {n.pitch:02x} 00"))
        events.append((on, 1, f"b{ch:x} 0a {pan:02x}"))
        if ring:
            events.append((on, 1, f"b{ch:x} 48 {ring:02x}"))
        events.append((on, 2, f"9{ch:x} {n.pitch:02x} {max(1, round(127 * n.level / top)):02x}"))
    at = start
    for when, _, message in sorted(set(events)):
        yield f"E {when - at} {message}"
        at = when
    yield f"E {end - at} b0 7b 00"


def effect(name, values):
    sliders = " ".join([num(v) for v in values] + ["-"] * (64 - len(values)))
    return [
        "BYPASS 0 0 0",
        f'<JS "<Project>/{name}.jsfx" ""',
        sliders,
        ">",
        f"FXID {guid('fx ' + name + sliders)}",
        "WAK 0 0",
    ]


def envelope(kind, name, points):
    return [
        f"<{kind}", f"EGUID {guid('envelope ' + name)}", "ACT 1 -1", "VIS 1 1 1", "LANEHEIGHT 0 0", "ARM 0", "DEFSHAPE 0 -1 -1",
        *(f"PT {num(t)} {num(v)} 0" for t, v in points), ">",
    ]  # fmt: skip


def track(name, rgb, level=1.0, folder=(0, 0), to_master=1, body=()):
    colour = 0x1000000 | rgb[0] | rgb[1] << 8 | rgb[2] << 16
    return [
        f"<TRACK {guid('track ' + name)}", f'NAME "{name}"', f"PEAKCOL {colour}", "BEAT -1", "AUTOMODE 0",
        f"VOLPAN {num(level)} 0 -1 -1 1", "MUTESOLO 0 0 0", "ISBUS {} {}".format(*folder), "NCHAN 2", "FX 1",
        f"TRACKID {guid('track ' + name)}", f"MAINSEND {to_master} 0", *body, ">",
    ]  # fmt: skip


def part(name, notes, folder):
    kind, top = notes[0].voice, max(n.level for n in notes)
    effects = effect("thud", [top, 10, 0.48]) if kind == "kick" else effect(kind, [top])
    body = ["<FXCHAIN", "SHOW 0", "LASTSEL 0", "DOCKED 0", *effects, ">"]
    for i, (start, end, placed) in enumerate(phrases(spread(notes))):
        key = f"{name} item {i}"
        source = [
            "<SOURCE MIDI",
            f"HASDATA 1 {PPQ} QN",
            *midi(start, end, placed, top),
            f"GUID {guid(key + ' midi')}",
            ">",
        ]
        body += item(key, name, start / SR, (end - start) / SR, source)
    return track(name, BLUE, folder=folder, body=body)


def item(key, name, start, length, source, offset=0.0):
    return [
        "<ITEM", f"POSITION {num(start)}", "SNAPOFFS 0", f"LENGTH {num(length)}", "LOOP 0", "ALLTAKES 0",
        "FADEIN 0 0 0", "FADEOUT 0 0 0", "MUTE 0 0", f"IGUID {guid(key)}", f'NAME "{name}"', "VOLPAN 1 0 1 -1",
        f"SOFFS {num(offset)}", "PLAYRATE 1 1 0 -1 0 0.0025", f"GUID {guid(key + ' take')}", *source, ">",
    ]  # fmt: skip


def narrator():
    """One item per line of the script, named after its words."""
    body, source = [], ["<SOURCE FLAC", 'FILE "../film/voice.flac"', ">"]
    for key, text, _ in LINES:
        start, length, first, _ = SPOKEN[key]
        body += item(f"voice {key}", text, start, length, source, first / RATE)
    return track("Narrator", GOLD, VOICE_LEVEL, body=body)


def film():
    """The film itself. Its sound stays out of the master, because the project plays the same score."""
    source = ["<SOURCE VIDEO", 'FILE "../rattlecage.mp4"', ">"]
    body = item("film", "rattlecage.mp4", 0, LENGTH, source)
    return track("Film (its own sound is not sent)", GREY, to_master=0, body=body)


def project(notes):
    lines = [
        '<REAPER_PROJECT 0.1 "7.0" 0 0', "RIPPLE 0 0", "AUTOXFADE 129", "PANLAW 1", "PROJOFFS 0 0 0", "GRID 3199 8 1 8 1 0 0 0",
        "TIMEMODE 1 5 -1 60 0 0 -1 0", "PANMODE 3", "CURSOR 0", "ZOOM 6 0 0", "VZOOMEX 2 0", f"SAMPLERATE {SR} 1 0",
        'RENDER_FILE ""', 'RENDER_PATTERN "rattlecage-mix"', f"RENDER_FMT 0 2 {SR}", "RENDER_RANGE 1 0 0 0 0", "RENDER_ADDTOPROJ 0",
        "RENDER_STEMS 0", "<RENDER_CFG", "ZXZhdxgAAQ==", ">", f"TEMPO {TEMPO} 4 4 0", "PLAYRATE 1 0 0.25 4",
        "MASTER_NCH 2 2", "MASTER_VOLUME 1 0 -1 -1 1",
    ]  # fmt: skip
    for i, ((start, name), (end, _)) in enumerate(zip(SCENES, SCENES[1:]), 1):
        lines += [f'MARKER {i} {num(start)} "{name}" 1', f'MARKER {i} {num(end)} "" 1']
    lines += [f'MARKER {i} {num(at)} "{name}" 0' for i, (at, name) in enumerate(MARKERS, 1)]
    lines += film() + narrator()
    lines += track("Music", BLUE, MUSIC_LEVEL, (1, 1), body=envelope("VOLENV2", "Music", DUCK))
    for name in PARTS:
        lines += part(name, [n for n in notes if n.track == name], (2, -1) if name == PARTS[-1] else (0, 0))
    depth, out = 0, []
    for line in lines + [">"]:
        depth -= line == ">"
        out.append("  " * depth + line)
        depth += line.startswith("<")
    return "\n".join(out) + "\n"


def main():
    notes = []
    with tempfile.TemporaryDirectory() as tmp:
        soundtrack(Path(tmp) / "score.wav", notes)
    PROJECT.write_text(project(notes))
    print(f"{PROJECT}: {len(LINES)} spoken lines, {len(PARTS)} instruments, {len(notes)} notes")


if __name__ == "__main__":
    main()
