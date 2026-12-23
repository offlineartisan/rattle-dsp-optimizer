#!/usr/bin/env python3
"""Shortlist the dsp_core kernel whose proof a hot kernel can reuse, using Jev.

Jev only proposes. The proof checker decides: swap the suggested dsp_core call into the
kernel and run `bazel build`; a wrong match fails to prove. See docs/dsp/JEV_PROOF_MATCH.md.

The candidate list is read from prototypes/dsp_core/src/lib.rt (each `pub fn`: doc comment,
signature and body), so it follows dsp_core as it grows.

    # One kernel (Rattle, Rust or C), from a file or stdin:
    python3 docs/dsp/tools/jev_proof_match.py match kernel.rt --source "liquid-dsp dotprod, -O3"
    # Regression check against the 14 known cases, after changing dsp_core or this file:
    python3 docs/dsp/tools/jev_proof_match.py pilot
    # Offline: validate requests, list candidates
    python3 docs/dsp/tools/jev_proof_match.py pilot --dry-run
    python3 docs/dsp/tools/jev_proof_match.py candidates

Real calls send the kernel code and dsp_core's kernel bodies to the provider (TypeSafe by
default, key in TYPESAFE_API_KEY; --provider openrouter uses OPENROUTER_API_KEY). About
2,000 input tokens per kernel. Exit status of `match`: 0 shortlist produced, 1 error (no key,
rejected key, bad response), 3 the provider was not called (--dry-run).
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
_PROOFS_CORE = REPO / "proofs/dsp_core/src/lib.rt"
DSP_CORE = _PROOFS_CORE if _PROOFS_CORE.exists() else (REPO / "prototypes/dsp_core/src/lib.rt")
JEV_DEFAULT = pathlib.Path.home() / ".agents/skills/jev/scripts/jev.py"
TRY_ONE = 0.8  # top choice at or above this: try it alone; below: try the top two

NONE = ("No listed entry performs exactly these operations in this order, at this precision and lane "
        "width (for example: a different FMA placement, no FMA where the entry uses one or the "
        "reverse, binary64 where the entry is binary32, a conjugate product, or an accumulate).")

RULES = [
    "A reusable entry must perform the same operations in the same order, with the same rounding "
    "points, the same FMA use, the same precision (binary32 vs binary64) and the same lane width.",
    "Variable and function names are irrelevant; only the computation counts.",
    "In Rust-like code, x.mul_add(y, z) is a fused multiply-add fma(x, y, z) with one rounding; "
    "a * b and a + b on floats each round once. A call to another library entry inside a body "
    "(add32, mul32, magsq_fma_f32x8, ...) performs exactly that entry's computation.",
]


def candidates() -> dict:
    """Each `pub fn` of dsp_core, described by its doc comment, signature and body."""
    lines = DSP_CORE.read_text().splitlines()
    out = {}
    i = 0
    while i < len(lines):
        m = re.match(r"pub fn (\w+)(.*)", lines[i])
        if not m:
            i += 1
            continue
        name = m.group(1)
        j = i - 1
        while j >= 0 and lines[j].startswith("#["):
            j -= 1
        doc = []
        while j >= 0 and lines[j].startswith("///"):
            doc.insert(0, lines[j][3:].strip())
            j -= 1
        sig = [m.group(2)]
        k = i + 1
        while k < len(lines) and not lines[k].lstrip().startswith(("ensures", "requires")) and lines[k] != "{":
            sig.append(lines[k])
            k += 1
        sig_text = " ".join(" ".join(sig).split())
        while k < len(lines) and lines[k] != "{":  # skip the contract, up to the body's `{`
            k += 1
        body = []
        k += 1
        while k < len(lines) and lines[k] != "}":
            body.append(lines[k])
            k += 1
        out[name] = (" ".join(doc) + " " if doc else "") + \
            f"fn {name}{sig_text} {{ {' '.join(' '.join(body).split())} }}"
        i = k + 1
    if not out:
        sys.exit(f"no `pub fn` found in {DSP_CORE}")
    out["none"] = NONE
    return out


def request(code: str, source: str, cands: dict) -> dict:
    return {
        "model": "typesafe/jev-1.13",
        "state": {
            "goal": "Find the proved library kernel whose bit-exact IEEE-754 contract this hot kernel "
                    "can reuse, so its proof need not be rewritten.",
            "rules": RULES,
            "library_entries": cands,
            "kernel_source": source,
            "kernel_code": code,
        },
        "questions": {
            "match": {
                "type": "choice",
                "instructions": "Which library entry performs exactly the computation in kernel_code, "
                                "under the rules? Choose none if no entry matches exactly.",
                "criteria": cands,
            },
            "reusable": {
                "type": "noul",
                "instructions": "Does at least one library entry other than none perform exactly the "
                                "computation in kernel_code, under the rules?",
                "criteria": {
                    "true": "Some entry has the same operations, order, rounding points, FMA use, "
                            "precision and lane width.",
                    "false": "Every entry differs in at least one of operations, order, rounding, FMA "
                             "use, precision or lane width.",
                },
            },
        },
    }


def ask(req: dict, args, trace: pathlib.Path):
    """Run one request through the jev skill's CLI. Returns the parsed response or raises."""
    trace.parent.mkdir(parents=True, exist_ok=True)
    trace.with_suffix(".request.json").write_text(json.dumps(req, indent=2, ensure_ascii=False))
    cmd = [sys.executable, args.jev, "decide", str(trace.with_suffix(".request.json"))]
    cmd += ["--dry-run"] if args.dry_run else ["--provider", args.provider]
    p = subprocess.run(cmd, capture_output=True, text=True)
    trace.with_suffix(".response.txt").write_text(p.stdout + p.stderr)
    if args.dry_run:
        return None
    try:
        resp = json.loads(p.stdout)
        answers = resp["response"]["answers"]
        answers["match"]["probabilities"], answers["reusable"]["noul"]
    except (json.JSONDecodeError, KeyError, TypeError):
        msg = (p.stdout + p.stderr).strip().splitlines()
        raise RuntimeError(msg[-1] if msg else f"jev exited {p.returncode}")
    return answers


def shortlist(answers: dict) -> dict:
    """Turn the answers into the flow's policy: which dsp_core entries to try, in order."""
    probs = answers["match"]["probabilities"]
    ranked = sorted(probs.items(), key=lambda kv: -kv[1])
    top, p = ranked[0]
    if top == "none":
        tries = [] if p >= TRY_ONE else [name for name, _ in ranked[1:2]]
    else:
        tries = [top] if p >= TRY_ONE else [n for n, _ in ranked[:2] if n != "none"]
    return {
        "choice": top,
        "probability": round(p, 3),
        "ranked": [[n, round(q, 3)] for n, q in ranked[:3]],
        "reusable": round(answers["reusable"]["noul"], 3),
        "try": tries,
        "advice": ("prove locally; no dsp_core entry fits" if not tries else
                   f"call {tries[0]} and build" if len(tries) == 1 else
                   f"call {tries[0]} and build; if it fails to prove, try {tries[1]}"),
    }


# Known answers from the 26 dsp_core migrations (names neutral, contracts removed) + 2 decoys.
PILOT = [
    ("kissfft_cmul_x8", "kissfft opt_fft (Rattle)", "cmul_f32x8",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    (ar * br - ai * bi, ar * bi + ai * br)\n}"),
    ("kissfft_cmul_x4", "kissfft opt_fft (Rattle)", "cmul_f32x4",
     "fn kernel(ar: f32x4, ai: f32x4, br: f32x4, bi: f32x4) -> (f32x4, f32x4) {\n    (ar * br - ai * bi, ar * bi + ai * br)\n}"),
    ("volk_cmul_fma", "volk opt (Rattle)", "cmul_fma_f32x8",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    let neg_aibi = -(ai * bi);\n    let re = ar.mul_add(br, neg_aibi);\n    let aibr = ai * br;\n    let im = ar.mul_add(bi, aibr);\n    (re, im)\n}"),
    ("volk_cmul_dot_fma", "volk opt (Rattle)", "cmul_dot_fma_f32x8",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    let neg_aibi = -(ai * bi);\n    let re = ar.mul_add(br, neg_aibi);\n    let arbi = ar * bi;\n    let im = ai.mul_add(br, arbi);\n    (re, im)\n}"),
    ("volk_magsq_fma", "volk opt (Rattle)", "magsq_fma_f32x8",
     "fn kernel(re: f32x8, im: f32x8) -> f32x8 {\n    let im2 = im * im;\n    re.mul_add(re, im2)\n}"),
    ("arrus_demod", "arrus_das opt (Rattle), renamed variables", "cmul_f32x8",
     "fn kernel(re: f32x8, im: f32x8, c: f32x8, s: f32x8) -> (f32x8, f32x8) {\n    let p0 = re * c;\n    let p1 = im * s;\n    let r_re = p0 - p1;\n    let q0 = re * s;\n    let q1 = im * c;\n    let r_im = q0 + q1;\n    (r_re, r_im)\n}"),
    ("pocketsdr_cmul2", "pocketsdr opt (Rattle), helper-call style", "cmul32",
     "fn kernel(ar: f32, ai: f32, br: f32, bi: f32) -> (f32, f32) {\n    (sub32(mul32(ar, br), mul32(ai, bi)), add32(mul32(ar, bi), mul32(ai, br)))\n}"),
    ("kissfft_C_MUL", "kissfft upstream C, float build, compiled with -O3 -ffp-contract=off", "cmul32",
     "typedef struct { float r; float i; } kiss_fft_cpx;\n#define C_MUL(m,a,b) \\\n    do{ (m).r = (a).r*(b).r - (a).i*(b).i;\\\n        (m).i = (a).r*(b).i + (a).i*(b).r; }while(0)"),
    ("obspy_mul32", "obspy_signal base (Rattle)", "mul32",
     "fn kernel(a: f32, b: f32) -> f32 { a.mul(b) }"),
    ("sonora_power_nofma", "sonora opt (Rattle)", "none",
     "fn kernel(re: f32x8, im: f32x8) -> f32x8 {\n    re * re + im * im\n}"),
    ("futuredsp_fir_mac", "futuredsp opt (Rattle)", "fir_mac_f32x8",
     "fn kernel(acc: f32x8, sample: f32x8, tap: f32x8) -> f32x8 {\n    let p = sample * tap;\n    acc + p\n}"),
    ("scipy_sosfilt_f64", "scipy _sosfilt.pyx (f64)", "biquad_df2t_ma_step64",
     "fn step(b0: f64, b1: f64, b2: f64, a1: f64, a2: f64, x: f64, r1: f64, r2: f64) -> (f64, f64, f64) {\n    let y = b0 * x + r1;\n    let nr1 = (b1 * x - a1 * y) + r2;\n    let nr2 = b2 * x - a2 * y;\n    (y, nr1, nr2)\n}"),
    ("radar_cmul_f64", "radar_toolkit opt (Rattle)", "cmul_f64x4",
     "fn kernel(sr: f64x4, si: f64x4, rr: f64x4, nr: f64x4) -> (f64x4, f64x4) {\n    let p0 = sr * rr;\n    let p1 = si * nr;\n    let r_re = p0 - p1;\n    let q0 = sr * nr;\n    let q1 = si * rr;\n    let r_im = q0 + q1;\n    (r_re, r_im)\n}"),
    ("conj_mul_f32x8", "conjugate product a * conj(b), 8 lanes", "conj_cmul_f32x8",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    (ar * br + ai * bi, ai * br - ar * bi)\n}"),
    ("pffft_cmul_fnmadd_x8", "pffft VCPLXMUL AVX2+FMA", "cmul_fnmadd_f32x8",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    let neg_ai = -ai;\n    let arbr = ar * br;\n    let re = neg_ai.mul_add(bi, arbr);\n    let arbi = ar * bi;\n    let im = ai.mul_add(br, arbi);\n    (re, im)\n}"),
    ("biquad_rs_df2t_f64", "biquad-rs DirectForm2Transposed::run (f64)", "biquad_df2t_step64",
     "fn run(b0: f64, b1: f64, b2: f64, a1: f64, a2: f64, input: f64, s1: f64, s2: f64) -> (f64, f64, f64) {\n    let out = s1 + b0 * input;\n    let ns1 = s2 + b1 * input - a1 * out;\n    let ns2 = b2 * input - a2 * out;\n    (out, ns1, ns2)\n}"),
    ("decoy_conj_first", "constructed decoy: conj(a) * b (opposite imaginary sign)", "none",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    (ar * br + ai * bi, ar * bi - ai * br)\n}"),
    ("decoy_fma_other_placement", "constructed decoy: FMA fused on the other imaginary product", "none",
     "fn kernel(ar: f32x8, ai: f32x8, br: f32x8, bi: f32x8) -> (f32x8, f32x8) {\n    let arbr = ar * br;\n    let re = (-ai).mul_add(bi, arbr);\n    let aibr = ai * br;\n    let im = ar.mul_add(bi, aibr);\n    (re, im)\n}"),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("match", "pilot"):
        s = sub.add_parser(name)
        s.add_argument("--provider", choices=["typesafe", "openrouter"], default="typesafe")
        s.add_argument("--dry-run", action="store_true", help="validate the request; no call")
        s.add_argument("--out", default="/tmp/jev_proof_match", help="request/response traces")
        s.add_argument("--jev", default=os.environ.get("JEV_SCRIPT", str(JEV_DEFAULT)),
                       help="the jev skill's scripts/jev.py (or set JEV_SCRIPT)")
        if name == "match":
            s.add_argument("kernel", help="file with the kernel code, or - for stdin")
            s.add_argument("--source", default="", help="where it comes from: library, language, build flags")
            s.add_argument("--json", action="store_true", help="print the shortlist as JSON")
    sub.add_parser("candidates")
    args = ap.parse_args()

    cands = candidates()
    if args.cmd == "candidates":
        for name, desc in cands.items():
            print(f"{name}: {desc}\n")
        return 0
    if not pathlib.Path(args.jev).is_file():
        sys.exit(f"jev CLI not found at {args.jev}; install the jev skill or pass --jev / JEV_SCRIPT")
    out = pathlib.Path(args.out)

    if args.cmd == "match":
        code = sys.stdin.read() if args.kernel == "-" else pathlib.Path(args.kernel).read_text()
        stem = "stdin" if args.kernel == "-" else pathlib.Path(args.kernel).stem
        try:
            answers = ask(request(code, args.source, cands), args, out / stem)
        except RuntimeError as e:
            print(f"jev_proof_match: {e}", file=sys.stderr)
            return 1
        if answers is None:
            print(f"request valid; trace in {out}")
            return 3
        result = shortlist(answers)
        if args.json:
            print(json.dumps(result))
        else:
            ranked = ", ".join(f"{n} {p:.2f}" for n, p in result["ranked"])
            print(f"match: {result['choice']} (p={result['probability']:.2f}; ranked {ranked}; "
                  f"reusable={result['reusable']:.2f})\nadvice: {result['advice']}")
        return 0

    hits, done = 0, 0
    for cid, source, expected, code in PILOT:
        try:
            answers = ask(request(code, source, cands), args, out / cid)
        except RuntimeError as e:
            print(f"{cid:28} {expected:20} error: {e}")
            continue
        if answers is None:
            print(f"{cid:28} {expected:20} request valid")
            continue
        r = shortlist(answers)
        done += 1
        hits += r["choice"] == expected
        nxt = r["ranked"][1]
        print(f"{cid:28} {expected:20} {r['choice']:20} p={r['probability']:.2f} next={nxt[0]}:{nxt[1]:.2f} "
              f"try={r['try']} {'OK' if r['choice'] == expected else 'MISS'}")
    if done:
        print(f"{hits}/{done} matched the known answer")
        return 0 if hits == done else 2
    return 3 if args.dry_run else 1


if __name__ == "__main__":
    sys.exit(main())
