---
name: rattlecage-synth
description: Use for “create a rattlecage synth” with a requested sound or controls, building a new desktop instrument, or porting DSP into a pure-Rust GEDK workspace. For changes to an existing library in its original language, use rattlecage.
---

# rattlecage-synth

For “Create a rattlecage synth that does X,” treat X as the instrument brief. Resolve the skill symlink, then choose the starting point.

- **New instrument.** Turn the requested sound into a signal path, playable controls and a repeatable note sequence. Build a working pure-Rust GEDK instrument using Step 2. Test note-on and release, silence, parameter extremes and finite output. Render a short audio example and verify the requested controls. Give launch instructions. When optimization is in scope, freeze this first working engine and its render as the reference for Steps 3–6. Skip comparisons against a nonexistent upstream build.
- **Existing DSP port.** Start at Step 1 with the original library as the reference. Check its root and per-file license first: if the source is copyleft (GPL, LGPL, AGPL, MPL), mixed, or unclear, invoke [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md) and confirm licensing with the user **before** porting — a translated port inherits the upstream copyleft license and cannot be released as Apache-2.0/MIT. Preserve its behavior as you port it and backport measured wins to pure Rust.
- **Existing native project.** To optimize a synth in its own language without a GEDK conversion, follow [rattlecage](../rattlecage/SKILL.md). For an inspection only, use [rattlecage-scout](../rattlecage-scout/SKILL.md).

## Environment anchors

Set `RATTLE_DSP` to the root of the `rattlecage` checkout (two levels above the resolved skill directory). Set `GEDK` to the absolute path of a clone of `https://github.com/offlineartisan/gedk`. Set `RATTLE_BAZEL_DISK_CACHE="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}"`.

Building and running Rattle kernels needs x86-64 Linux with AVX2 and a built `$RATTLE_DSP/rattle/build/rattle` (check it exists before running Bazel).

Read these canonical sources on demand:

- **Rattle & AnTT:** `skills/rattle/SKILL.md`, `skills/rattle/references/large.md`, `skills/antt/SKILL.md`.
- **Portable shared proofs:** `$RATTLE_DSP/proofs/dsp_core` (`@rattle_dsp_proofs//dsp_core`), `docs/dsp/DSP_CORE.md`, `docs/dsp/APPROACH.md`, `docs/dsp/PROOF_PATTERNS.md`, `docs/dsp/tools/jev_proof_match.py`, `docs/dsp/tools/dup_scan.py`.
- **GEDK native app & Workbench:** `$GEDK/crates/gedk` (crate to pin), `$GEDK/.agents/skills/workbench/SKILL.md` (plus `GEDK.md`, `COMPUTER-USE.md`), and `$GEDK/.agents/skills/gedk-native/SKILL.md`.
- **Shared references:** [`../rattlecage/TARGET_SHEET.md`](../rattlecage/TARGET_SHEET.md), [`../rattlecage/FFI.md`](../rattlecage/FFI.md), [`../rattlecage/FLEET.md`](../rattlecage/FLEET.md), and [`BACKPORT.md`](BACKPORT.md).

## Hard rules

1. **Never push to `rattlecage`'s `main` without asking.** General reusable proofs proposed for `$RATTLE_DSP/proofs/dsp_core/` are verified and staged locally for the user to review and merge.
2. **Never call the pure-Rust backport "formally verified".** Rattle proofs cover the x86-64 Linux Rattle kernels only.
3. **Name the baseline, CPU, compiler, flags and workload.** For ports, report headline speedups against the shipped build and port gains against `gedk-rust-orig`. For original synths, report changes against the frozen first engine only.
4. **Respect copyleft boundaries ([`rattlecage-copyleft`](../rattlecage-copyleft/SKILL.md)).** Never port copyleft DSP code into a permissive-labeled workspace, never copy copyleft-derived proofs into `$RATTLE_DSP/proofs/dsp_core/`, and never distribute a `GPL-2.0-only` port linked with Apache-2.0 Rattle kernels.

## Workflow

Track all decisions, target-sheet facts, golden fixture hashes, contract regimes, proved crate verdicts, optimization techniques, and pinned measurements in `<workdir>/FLOW_LEDGER.md`.

### 1. Lock scope, target sheet, _oracle_, and _contract_

1. Inspect the source DSP (root and per-file license — invoking [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md) if copyleft/mixed/unclear — language, build/test setup, core algorithms, state layout, and whether a GEDK GUI/instrument surface is in scope). If a GUI is in scope and the GEDK release target or design system was omitted, ask once via `ask_question`.
2. Record a compact target sheet (`<workdir>/TARGET_SHEET.md` or section in `FLOW_LEDGER.md`):
   - **Shipped hot path & flags:** the SIMD kernel / runtime dispatch / build flags users actually run (and distro package flags if applicable).
   - **Target architectures:** x86-64 Linux, macOS/Apple Silicon, WASM, or `no_std`/embedded, noting FP contraction defaults and stack limits.
   - **Call shape:** per sample, per block, or N independent streams in lockstep.
3. Freeze the _oracle_: run the unmodified source DSP on fixed representative inputs plus edge cases (silence, impulse, extreme parameters, long-horizon run) and save raw golden outputs with SHA-256 digests.
4. Lock the numerical _contract_ (`docs/dsp/APPROACH.md` §5):
   - **Regime A:** Exact fixed-point (`ℤ` / Q-format, `0` LSB drift).
   - **Regime B:** Bit-exact IEEE-754 (`0 ULP`, scoped to non-contracted builds).
   - **Regime C:** Algebraic equivalence over `ℤ`/`ℚ` + IEEE-754 `IsFinite`/`NotNan` + bounded error (`≤ ε`) / stability (Jury, Lyapunov, `fl_stays`).
5. Partition the DSP into up to 4 _disjoint_ subsystems/kernels, read [`../rattlecage/FLEET.md`](../rattlecage/FLEET.md), and assign implementers + any justified Helium helpers.

### 2. Build the pure-Rust GEDK engine (`stage: gedk`)

1. Scaffold one offline-ready Cargo workspace pinning `gedk = { path = "<absolute $GEDK>/crates/gedk" }` (seeding `Cargo.lock` from `$GEDK` so `--offline` resolves cleanly). Keep every engine module pure Rust (`std` + `gedk` only) and strictly separated from UI, audio I/O, and storage so hot kernels expose narrow slice/array entry points.
2. For a new instrument, finish the playable build and tests described above. For an instrument-only request, verify any UI and stop here. Before optimizing a new synth, use Step 1 to record its target, numerical contract and reference output. For both ports and new synths, snapshot the initial engine source (`orig_snapshot/`) before any backport edits so Stage 5 benchmarks compare against the real untouched Step 2 baseline.
3. For a port, verify the GEDK Rust engine against the original under the locked contract. If a GEDK UI is present, render it with `SoftwareRunner` and inspect the PNGs.
4. For a port, measure the pinned CPU-0 baseline _floor_ and the _shipped_ upstream timing on the same pinned core and inputs. The bar every later stage must clear is the faster of the two. For new synths, time the original engine on the fixed note sequence as the sole baseline.

### 3. Extract and prove baseline Rattle kernels (`stage: rattle-base`)

1. Rank hot kernels from Step 2 and design coarse-grained slice/array boundaries at the recorded call shape.
2. Scaffold a portable Rattle Bazel module (`rattle_opt/` in the workspace or fork scratchpad) consuming `@rattle` and `@rattle_dsp_proofs//dsp_core` per [`../rattlecage/FFI.md`](../rattlecage/FFI.md), with `#![total]` crates, `rattle_exports`, `cc_binary(linkshared = True, linkopts = ["-fuse-ld=bfd"])`, and `rattle_join(o3 = True, whole_program = True)`.
3. Check `$RATTLE_DSP/proofs/dsp_core/` first via `python3 "$RATTLE_DSP/docs/dsp/tools/jev_proof_match.py" match <file> --source "<library, language, flags>"`. Reuse `@rattle_dsp_proofs//dsp_core` rather than copying lemmas; keep library-specific proofs local.
4. Wire an optional `rattle` Cargo feature in the GEDK crate:
   - `build.rs` builds **both** the proof targets (`bazel test`) and the `rattle_join` `.so` (`rattle_join` alone skips library proofs).
   - Provide a runtime selector env var (`<SLUG>_RATTLE=rust|<kernel>|all|opt`) so one binary compares every kernel against pure Rust while `--no-default-features` stays zero-Rattle pure Rust.

**Done when:** `bazel test --disk_cache="$RATTLE_BAZEL_DISK_CACHE" @rattle_dsp_proofs//dsp_core:dsp_core_test //base:...` exits `0` with 0 axioms and `proved = True`, `dup_scan.py --min 2 --extra rattle_opt` shows zero duplicates of `dsp_core`, `cargo test --offline --release --features rattle` exits `0`, and every isolated Rattle kernel matches the _oracle_.

### 4. Optimize under fixed proof (`stage: rattle-opt`)

1. Apply optimizations in roofline order (layout/SoA/LUTs/state-space → zero-alloc/fusion → branch/bounds elision → `core::simd` → disjoint-slice threads → verified AVX-512 `asm fn`).
2. Iterate in Tier 0 (`proved = False`) only to confirm a candidate beats the faster of _floor_ and _shipped_ past noise; once it wins, prove it in `opt/` under the exact Step 1 _contract_ (`#![total]`, `proved = True`, `0` axioms).
3. Plant one deliberate bug in each proved kernel, confirm `bazel test` rejects it, and restore the clean body.
4. Audit `objdump -d` (`0` `%rsp` spills, `0` `ud2` traps, expected SIMD/FMA ops), long-horizon drift, and parity. Stage any newly proved general lemmas for `$RATTLE_DSP/proofs/dsp_core/` locally for user review — never auto-push to `main`, and never edit `$RATTLE_DSP/proofs/dsp_core/` from a session that read copyleft source code (see [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md)).

### 5. Backport wins to pure Rust and benchmark the result (`stage: backport`)

Use [`BACKPORT.md`](BACKPORT.md) for the procedure. For original synths, omit the upstream arm and its ratios throughout Steps 5 and 6.

1. Triage optimizations into Bucket A (pure Rust) vs Bucket B (Rattle-only).
2. Backport every Bucket A win into the default zero-Rattle pure-Rust GEDK build cleanly and idiomatically.
3. Run one unified pinned, seeded-shuffled 4-way benchmark comparing:
   - `upstream-shipped`
   - `gedk-rust-orig`
   - `gedk-rattle-opt`
   - `gedk-rust-backport`
4. If the Rust crate also targets macOS/Apple Silicon, run `cargo test --release` (and hardware timing) on a linked Mac via `t3_environment_links` per [`../rattlecage/TARGET_SHEET.md`](../rattlecage/TARGET_SHEET.md) §4 when reachable.

### 6. Final verification, cleanup, and handoff

1. Run one reproducible end-to-end `check` script covering `bazel test --nocache_test_results`, 0-axiom grep, `cargo fmt --check`, `cargo test` (pure Rust and `--features rattle`), and parity across every selector (`rust`, each kernel, `all`, `opt`).
2. Clean temporary build dumps; confirm clean `git status` in `$GEDK` and `$RATTLE_DSP`.
3. Present a concise report citing only measured numbers from `FLOW_LEDGER.md` (headline speedups vs `upstream-shipped`, port gains vs `gedk-rust-orig`, backport capture %, and Bucket B gap attributions).

### 7. Offer upstream (only when the user asks)

When the user asks to contribute upstream, follow [rattlecage-pr](../rattlecage-pr/SKILL.md).
