#!/usr/bin/env python3
"""Rank AnTT definitions and lemmas that several prototype libraries prove separately.

Groups each top-level declaration (`[abbrev] [pub] NAME : TYPE` plus its clauses) by its
whitespace-normalized text, and counts the distinct libraries (first folder under
prototypes/) that contain it. Declarations already in prototypes/dsp_core are marked.

    python3 docs/dsp/tools/dup_scan.py [--min 3] [--top 40]
"""
import argparse
import collections
import pathlib
import re

REPO = pathlib.Path(__file__).resolve().parents[3]
PROOFS_CORE = REPO / "proofs" / "dsp_core"
ROOT = REPO / "prototypes"
SKIP = {"bazel-bin", "bazel-out", "bazel-prototypes", "bazel-testlogs"}
HEAD = re.compile(r"^((?:abbrev |unfoldable |pub |instance )*)([^\s:(){}]+)(?: \{[^}]*\})? :(?:\s|$)")


def decls(path):
    lines = path.read_text(errors="replace").splitlines()
    i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m:
            i += 1
            continue
        name = m.group(2)
        j = i + 1
        while j < len(lines) and (lines[j].startswith((" ", "\t")) or lines[j].startswith(name + " ") or lines[j] == name):
            j += 1
        text = " ".join(" ".join(lines[i:j]).split())
        yield name, text
        i = j


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int, default=3)
    ap.add_argument("--top", type=int, default=40)
    ap.add_argument("--extra", action="append", default=[], help="Extra external fork rattle_opt/ directory to scan against proofs/dsp_core")
    args = ap.parse_args()
    by_text = collections.defaultdict(set)
    names = {}
    core = set()
    if PROOFS_CORE.exists():
        for f in PROOFS_CORE.rglob("*.antt"):
            for name, text in decls(f):
                core.add(text)
    if ROOT.exists():
        for f in ROOT.rglob("*.antt"):
            rel = f.relative_to(ROOT)
            if rel.parts[0] in SKIP:
                continue
            for name, text in decls(f):
                if rel.parts[0] == "dsp_core":
                    core.add(text)
                    continue
                by_text[text].add(rel.parts[0])
                names[text] = name
    for extra in args.extra:
        p = pathlib.Path(extra).resolve()
        label = p.parent.name if p.name == "rattle_opt" else p.name
        for f in p.rglob("*.antt"):
            if any(part.startswith("bazel-") for part in f.relative_to(p).parts):
                continue
            for name, text in decls(f):
                if text in core:
                    print(f"DUPLICATE OF dsp_core: {label}/{f.relative_to(p)} defines {name}")
                by_text[text].add(label)
                names[text] = name
    rows = sorted(((len(libs), names[t], t, libs) for t, libs in by_text.items() if len(libs) >= args.min),
                  key=lambda r: (-r[0], r[1]))
    print(f"{'libs':>4}  {'in core':7}  name  (libraries)")
    for n, name, text, libs in rows[: args.top]:
        print(f"{n:>4}  {'yes' if text in core else '':7}  {name}  ({', '.join(sorted(libs))})")
    by_name = collections.defaultdict(set)
    for t, libs in by_text.items():
        by_name[names[t]] |= libs
    print("\nSame name, any statement (possible variants to unify):")
    for name, libs in sorted(by_name.items(), key=lambda kv: -len(kv[1]))[: args.top]:
        if len(libs) >= args.min:
            print(f"{len(libs):>4}  {name}")


if __name__ == "__main__":
    main()
