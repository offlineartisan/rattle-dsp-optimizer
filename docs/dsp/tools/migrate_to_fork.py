#!/usr/bin/env python3
"""Migrate legacy prototypes/<slug> + dsp_flow/<slug> artifacts into direct forks
under ~/code/rattle-scratchpad/<FORK-NAME>/rattle_opt/ on local branch `rattle-opt`.

Rewrites `//dsp_core` -> `@rattle_dsp_proofs//dsp_core` and `//<slug>/...` -> `//...`,
scaffolds MODULE.bazel / .bazelrc / .bazelversion / .gitignore, copies FLOW_LEDGER.md,
and runs `bazel test --disk_cache=...` to verify 0-axiom proof portability BEFORE
anything is removed from `rattlecage`.

Examples:
    python3 docs/dsp/tools/migrate_to_fork.py --list
    python3 docs/dsp/tools/migrate_to_fork.py --slug kissfft --dry-run
    python3 docs/dsp/tools/migrate_to_fork.py --batch 1 --dry-run
    python3 docs/dsp/tools/migrate_to_fork.py --slug kissfft
"""
import argparse
import os
import pathlib
import re
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
SCRATCHPAD = pathlib.Path.home() / "code" / "rattle-scratchpad"
DISK_CACHE = pathlib.Path(
    os.environ.get("RATTLE_BAZEL_DISK_CACHE", str(pathlib.Path.home() / ".cache/rattle-bazel-disk-cache"))
)
RATTLE_MAIN = pathlib.Path(os.environ.get("RATTLE_DSP_MAIN", "/home/offlineartisan/rattle"))

# Batch table: slug -> (batch, upstream, fork_name)
MANIFEST = {
    # Batch 0 (piloted)
    "mrtklib": (0, "h-shiono/MRTKLIB", "MRTKLIB"),
    # Batch 1 (C flagships)
    "miniaudio": (1, "mackron/miniaudio", "miniaudio"),
    "kissfft": (1, "mborgerding/kissfft", "kissfft"),
    "liquid_dsp": (1, "jgaeddert/liquid-dsp", "liquid-dsp"),
    "rnnoise": (1, "xiph/rnnoise", "rnnoise"),
    "speexdsp": (1, "xiph/speexdsp", "speexdsp"),
    "cmsis_dsp": (1, "ARM-software/CMSIS-DSP", "CMSIS-DSP"),
    "bitshuffle": (1, "kiyo-masui/bitshuffle", "bitshuffle"),
    "csdr": (1, "ha7ilm/csdr", "csdr"),
    "ft8_lib": (1, "kgoba/ft8_lib", "ft8_lib"),
    "libcorrect": (1, "quiet/libcorrect", "libcorrect"),
    # Batch 2 (remaining C)
    "libfixkalman": (2, "sunsided/libfixkalman", "libfixkalman"),
    "libfixmath": (2, "PetteriAimonen/libfixmath", "libfixmath"),
    "pocketsdr": (2, "tomojitakasu/PocketSDR", "PocketSDR"),
    "savgol_filter": (2, "Tugbars/Savitzky-Golay-Filter", "Savitzky-Golay-Filter"),
    "sleef": (2, "shibatch/sleef", "sleef"),
    "wavelib": (2, "rafat/wavelib", "wavelib"),
    "fusion_ahrs": (2, "xioTechnologies/Fusion", "Fusion"),
    "pan_tompkins": (2, "hooman650/Pan-Tompkins-FixedPoint", "Pan-Tompkins-FixedPoint"),
    "tomopy_libtomo": (2, "tomopy/tomopy", "tomopy"),
    # Batch 3 (C++ audio/embedded)
    "signalsmith_dsp": (3, "Signalsmith-Audio/dsp", "dsp"),
    "cycfi_q": (3, "cycfi/q", "q"),
    "daisysp": (3, "daisyaudio/DaisySP", "DaisySP"),
    "iir1": (3, "berndporr/iir1", "iir1"),
    "teensy_audio": (3, "PaulStoffregen/Audio", "Audio"),
    "brainflow": (3, "brainflow-dev/brainflow", "brainflow"),
    "openjph": (3, "aous72/OpenJPH", "OpenJPH"),
    "ruckig": (3, "pantor/ruckig", "ruckig"),
    "tinympc": (3, "TinyMPC/TinyMPC", "TinyMPC"),
    "zfp": (3, "llnl/zfp", "zfp"),
    # Batch 4 (remaining C++/scientific)
    "aff3ct": (4, "aff3ct/aff3ct", "aff3ct"),
    "alp": (4, "cwida/ALP", "ALP"),
    "arrus_das": (4, "us4useu/arrus", "arrus"),
    "dmt": (4, "pravirkr/dmt", "dmt"),
    "scopehal_filters": (4, "ngscopeclient/scopehal", "scopehal"),
    "sfwa_ukf": (4, "sfwa/ukf", "ukf"),
    "sptk": (4, "sp-nitech/SPTK", "SPTK"),
    "vqf": (4, "dlaidig/vqf", "vqf"),
    "libpower": (4, "shishir-dey/libpower", "libpower"),
    "radar_toolkit": (4, "abdulrahman-1212/Radar-Signal-Processing-Toolkit", "Radar-Signal-Processing-Toolkit"),
    "silent_ear": (4, "neurabytelabs/silent-ear", "silent-ear"),
    # Batch 5 (native Rust)
    "adaptif": (5, "bglid/adaptif", "adaptif"),
    "dasp": (5, "RustAudio/dasp", "dasp"),
    "drifters": (5, "hewers/drifters", "drifters"),
    "fast_image_resize": (5, "Cykooz/fast_image_resize", "fast_image_resize"),
    "fluxkit": (5, "gmmyung/fluxkit", "fluxkit"),
    "fundsp": (5, "SamiPerttu/fundsp", "fundsp"),
    "futuredsp": (5, "FutureSDR/FutureSDR", "FutureSDR"),
    "idsp": (5, "quartiq/idsp", "idsp"),
    "labrador_ldpc": (5, "adamgreig/labrador-ldpc", "labrador-ldpc"),
    "libblur": (5, "awxkee/libblur", "libblur"),
    "osclet": (5, "awxkee/osclet", "osclet"),
    "pcodec": (5, "pcodec/pcodec", "pcodec"),
    "qdft": (5, "jurihock/qdft", "qdft"),
    "reed_solomon_simd": (5, "AndersTrier/reed-solomon-simd", "reed-solomon-simd"),
    "rubato": (5, "HEnquist/rubato", "rubato"),
    "rustfft": (5, "ejmahler/RustFFT", "RustFFT"),
    "sdr_rs": (5, "adamgreig/sdr-rs", "sdr-rs"),
    "sonora": (5, "dignifiedquire/sonora", "sonora"),
    "uf_ahrs": (5, "jettify/uf-ahrs", "uf-ahrs"),
    # Batch 6 (needs fork first)
    "biquad_rs": (6, "korken89/biquad-rs", "biquad-rs"),
    "pffft": (6, "marton78/pffft", "pffft"),
    "stmlib_plaits": (6, "pichenettes/stmlib", "stmlib"),
}


def module_bazel_text(slug: str) -> str:
    proofs_mod = (REPO_ROOT / "proofs" / "MODULE.bazel").read_text()
    # Reuse the exact pinned rules_rust stanza from proofs/MODULE.bazel
    idx = proofs_mod.index('bazel_dep(name = "rules_cc"')
    tail = proofs_mod[idx:]
    return (
        f'"""Portable Rattle proofs and FFI bridge for {slug}."""\n\n'
        f'module(name = "{slug}_rattle_opt")\n\n'
        f'bazel_dep(name = "rattle")\n'
        f'local_path_override(\n'
        f'    module_name = "rattle",\n'
        f'    path = "{RATTLE_MAIN / "rattle"}",\n'
        f')\n\n'
        f'bazel_dep(name = "rattle_dsp_proofs")\n'
        f'local_path_override(\n'
        f'    module_name = "rattle_dsp_proofs",\n'
        f'    path = "{RATTLE_MAIN / "proofs"}",\n'
        f')\n\n'
        + tail
    )


def rewrite_build_bazel(text: str, slug: str) -> str:
    text = text.replace('"//dsp_core"', '"@rattle_dsp_proofs//dsp_core"')
    text = text.replace('"//dsp_core:dsp_core"', '"@rattle_dsp_proofs//dsp_core"')
    text = text.replace('"//dsp_core:', '"@rattle_dsp_proofs//dsp_core:')
    text = text.replace('"//dsp_core/', '"@rattle_dsp_proofs//dsp_core/')
    text = re.sub(rf'"//{re.escape(slug)}([:/])', r'"//\1', text)
    text = text.replace('"///', '"//')
    return text


def detect_base_ref(fork_dir: pathlib.Path) -> str:
    for ref in ("upstream/develop", "upstream/main", "upstream/master", "origin/HEAD", "HEAD"):
        chk = subprocess.run(["git", "rev-parse", "--verify", ref], cwd=fork_dir, capture_output=True)
        if chk.returncode == 0:
            return ref
    sys.exit(f"Could not determine base ref in {fork_dir}")


def check_zero_axioms(rattle_opt: pathlib.Path) -> None:
    pattern = re.compile(r"proved\s*=\s*False|axioms\s*=|\bunproved\b|\badmit\b|\bsorry\b")
    hits = []
    for p in sorted(rattle_opt.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(rattle_opt)
        if any(part.startswith("bazel-") for part in rel.parts):
            continue
        if p.name != "BUILD.bazel" and p.suffix not in (".rt", ".antt"):
            continue
        for lineno, line in enumerate(p.read_text(errors="replace").splitlines(), 1):
            if pattern.search(line):
                hits.append(f"{rel}:{lineno}: {line.strip()}")
    if hits:
        print("  FAIL: forbidden axiom/unproved token(s) found:")
        for h in hits[:20]:
            print("   ", h)
        sys.exit(1)
    print("  Zero-axiom audit: PASS")


def run(cmd, cwd=None):
    print("  $", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, cwd=cwd, check=True)


def migrate_one(slug: str, dry_run: bool, skip_test: bool, no_commit: bool, push_branch: bool):
    batch, upstream, fork_name = MANIFEST[slug]
    proto_src = REPO_ROOT / "prototypes" / slug
    ledger_src = REPO_ROOT / "dsp_flow" / slug / "FLOW_LEDGER.md"
    fork_dir = SCRATCHPAD / fork_name
    rattle_opt = fork_dir / "rattle_opt"

    print(f"\n=== [{slug}] batch={batch} upstream={upstream} -> {fork_dir} ===")
    if not proto_src.is_dir():
        sys.exit(f"Missing {proto_src}")

    if dry_run:
        print(f"  [dry-run] Would clone offlineartisan/{fork_name} (upstream {upstream})")
        print(f"  [dry-run] Would create branch `rattle-opt` and populate {rattle_opt}")
        print(f"  [dry-run] Would copy {proto_src} + {ledger_src.name if ledger_src.exists() else '(no ledger)'}")
        print(f"  [dry-run] Would rewrite //dsp_core -> @rattle_dsp_proofs//dsp_core, run bazel test, and commit on rattle-opt")
        return

    SCRATCHPAD.mkdir(parents=True, exist_ok=True)
    if not fork_dir.exists():
        run(["git", "clone", f"https://github.com/offlineartisan/{fork_name}.git", str(fork_dir)])
        run(["git", "remote", "add", "upstream", f"https://github.com/{upstream}.git"], cwd=fork_dir)
        run(["git", "fetch", "--all", "--prune"], cwd=fork_dir)
        subprocess.run(["git", "remote", "set-head", "upstream", "-a"], cwd=fork_dir, capture_output=True)
        base_ref = detect_base_ref(fork_dir)
        run(["git", "checkout", "-b", "rattle-opt", base_ref], cwd=fork_dir)
    else:
        print(f"  Checkout already exists at {fork_dir}; verifying branch rattle-opt")
        chk = subprocess.run(["git", "rev-parse", "--verify", "rattle-opt"], cwd=fork_dir, capture_output=True)
        if chk.returncode == 0:
            run(["git", "checkout", "rattle-opt"], cwd=fork_dir)
        else:
            run(["git", "checkout", "-b", "rattle-opt", detect_base_ref(fork_dir)], cwd=fork_dir)

    if rattle_opt.exists():
        print(f"  {rattle_opt} already exists; skipping copy")
    else:
        shutil.copytree(proto_src, rattle_opt)
        for bf in rattle_opt.rglob("BUILD.bazel"):
            bf.write_text(rewrite_build_bazel(bf.read_text(), slug))
        (rattle_opt / "MODULE.bazel").write_text(module_bazel_text(slug))
        (rattle_opt / ".bazelrc").write_text(
            "build --@rules_rust//rust/toolchain/channel=nightly\n"
            "build --incompatible_strict_action_env\n"
            "build --keep_going\n"
            "test --test_output=errors\n"
            f"try-import {RATTLE_MAIN / 'rattle' / 'user.bazelrc'}\n"
            "try-import %workspace%/.bazelrc.local\n"
        )
        (rattle_opt / ".bazelversion").write_text("9.3.1\n")
        (rattle_opt / ".gitignore").write_text("bazel-*\n.bazelrc.local\nbuild/\nMODULE.bazel.lock\n*.o\n*.su\n*.so\n")
        if ledger_src.exists():
            shutil.copy2(ledger_src, rattle_opt / "LEGACY_FLOW_LEDGER.md")

    if not skip_test:
        check_zero_axioms(rattle_opt)
        DISK_CACHE.mkdir(parents=True, exist_ok=True)
        run(
            [
                "bazel",
                "test",
                f"--disk_cache={DISK_CACHE}",
                "--repo_env=JAVA_HOME=/usr/lib/jvm/java-27-openjdk",
                f"--override_module=rattle={RATTLE_MAIN / 'rattle'}",
                f"--override_module=rattle_dsp_proofs={RATTLE_MAIN / 'proofs'}",
                "@rattle_dsp_proofs//dsp_core:dsp_core_test",
                "//...",
            ],
            cwd=rattle_opt,
        )
        run(["bazel", "shutdown"], cwd=rattle_opt)

    if not no_commit:
        files_to_track = []
        for p in sorted(rattle_opt.rglob("*")):
            if not p.is_file():
                continue
            rel = p.relative_to(fork_dir)
            parts = rel.parts
            if any(part.startswith("bazel-") for part in parts):
                continue
            if len(parts) >= 2 and parts[1] == "build":
                continue
            if p.name in ("MODULE.bazel.lock", ".bazelrc.local") or p.suffix in (".o", ".su", ".so"):
                continue
            files_to_track.append(str(rel))
        tracked = set(subprocess.check_output(["git", "ls-files", "--", "rattle_opt"], cwd=fork_dir, text=True).splitlines())
        untracked_or_changed = subprocess.check_output(
            ["git", "status", "--porcelain", "--", "rattle_opt"], cwd=fork_dir, text=True
        ).strip()
        missing = [rel for rel in files_to_track if rel not in tracked]
        if missing or untracked_or_changed:
            run(["git", "add", "-f", "--"] + files_to_track, cwd=fork_dir)
            run(
                [
                    "git",
                    "commit",
                    "-m",
                    f"rattle-opt: migrate {slug} portable Rattle proofs and legacy ledger",
                ],
                cwd=fork_dir,
            )
        else:
            print("  rattle_opt already cleanly committed")

    if push_branch:
        run(["git", "push", "-u", "origin", "rattle-opt"], cwd=fork_dir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true", help="List all batches and libraries")
    ap.add_argument("--batch", type=int, help="Migrate all libraries in batch N (0..6)")
    ap.add_argument("--slug", action="append", default=[], help="Migrate specific library slug(s)")
    ap.add_argument("--dry-run", action="store_true", help="Print plan without cloning or modifying files")
    ap.add_argument("--skip-test", action="store_true", help="Skip bazel test verification")
    ap.add_argument("--no-commit", action="store_true", help="Do not commit rattle_opt/ onto branch rattle-opt")
    ap.add_argument("--push", action="store_true", help="Push branch rattle-opt to origin (off by default)")
    args = ap.parse_args()

    if args.list:
        for b in range(7):
            items = [(s, u, f) for s, (bi, u, f) in sorted(MANIFEST.items()) if bi == b]
            print(f"Batch {b} ({len(items)}): " + ", ".join(f"{s}->{f}" for s, _, f in items))
        return

    targets = list(args.slug)
    if args.batch is not None:
        targets.extend(s for s, (b, _, _) in sorted(MANIFEST.items()) if b == args.batch)
    if not targets:
        ap.error("Provide --list, --batch N, or --slug NAME")
    for s in targets:
        if s not in MANIFEST:
            sys.exit(f"Unknown slug: {s}")
        migrate_one(s, args.dry_run, args.skip_test, args.no_commit, args.push)


if __name__ == "__main__":
    main()
