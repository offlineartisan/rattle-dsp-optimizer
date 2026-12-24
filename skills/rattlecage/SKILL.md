---
name: rattlecage
description: Use when asked to “put this repo in a rattlecage” or use rattlecage to optimize, prove, fix or benchmark DSP code in the library's own language. Follow the requested action. Route scouting to rattlecage-scout and new instruments or pure-Rust GEDK ports to rattlecage-synth.
---

# rattlecage

Treat “put this repo in a rattlecage” as a request to use this workflow on the current repository. The rest of the sentence sets the scope. Resolve this skill directory's symlink before following sibling references.

- For discovery, a review, or a request with no specific action, follow [rattlecage-scout](../rattlecage-scout/SKILL.md) in read-only local mode. Stop at the recommendations unless implementation was requested.
- For a new synth or an explicit pure-Rust GEDK port, follow [rattlecage-synth](../rattlecage-synth/SKILL.md). An existing Rust library can use the native workflow below.
- For a concrete task such as “Put this repo in a rattlecage and speed up the resampler,” trace the shipped backend, use Rattle to prove the kernel, and test the native change. Limit the steps to the request. Benchmark-only work ends with measurements. Publishing requires a separate request.

## Environment anchors

Paths below are relative to the root of the `rattlecage` checkout (`$RATTLE_DSP`, two levels above the resolved skill directory).

- **Host for proving & Rattle execution:** x86-64 Linux with AVX2 and a built `$RATTLE_DSP/rattle/build/rattle` (building from source takes hours; check it exists first). Set `RATTLE_BAZEL_DISK_CACHE="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}"` so Bazel shares compiled `@rattle` stdlib/logic across all forks (~20s instead of ~2 min on new forks).
- **Direct fork scratchpad:** `~/code/rattle-scratchpad/<FORK-NAME>` (`origin` = your fork, `upstream` = upstream repo). Keep all Rattle proofs, FFI harnesses, and ledgers on an isolated local branch **`rattle-opt`** under `rattle_opt/`, never merged into upstream PR branches.
- **Portable shared proofs:** `$RATTLE_DSP/proofs/` (`module(name = "rattle_dsp_proofs")`, containing `//dsp_core`). Only general, reusable primitives go into `$RATTLE_DSP/proofs/dsp_core/`; library-specific proofs stay in `<FORK>/rattle_opt/`.
- **Rattle & AnTT:** `skills/rattle/SKILL.md`, `skills/rattle/references/large.md`, `skills/antt/SKILL.md`.
- **DSP proof methodology:** `docs/dsp/APPROACH.md` (regimes A/B/C, trust tiers 0/1/2), `docs/dsp/PROOF_PATTERNS.md`, `docs/dsp/DSP_CORE.md`, `docs/dsp/LICENSING.md`, `docs/dsp/tools/jev_proof_match.py`, `docs/dsp/tools/dup_scan.py`.
- **Worked pilot exemplar:** `~/code/rattle-scratchpad/MRTKLIB/rattle_opt/` (branch `rattle-opt`: `TARGET_SHEET.md`, `MODULE.bazel`, `include/mrtklib_rattle.h`, `c_harness/`, `scripts/check_pilot.sh`, `FLOW_LEDGER.md`).

## Disclosed references

- Read [`TARGET_SHEET.md`](TARGET_SHEET.md) at Step 1 for the target-sheet template, stack-frame audit, emulated ARM64/WASM checks, embedded and 16-bit `int` ABI runs, and linked real-hardware verification (Mac / Raspberry Pi via T3 Connect).
- Follow [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md) **before Step 2** whenever the repo or any target file is copyleft (GPL, LGPL, AGPL, MPL), mixed/dual-licensed, or has an unclear license.
- Read [`FFI.md`](FFI.md) at Step 2 for the portable `MODULE.bazel`, C ABI header pattern, and direct C/C++/Rust/Python FFI harness wiring.
- Read [`FLEET.md`](FLEET.md) before the first `delegate_task` call for coordinator/implementer/helper payloads and remote hardware delegation.
- Read [`BACKPORT.md`](BACKPORT.md) at Step 4 for native-language backport triage, _red_ regression tests, planted-bug checks, accuracy vs compatibility, and the benchmark and cost protocol. Read its §3 as soon as you find a defect in upstream code, at any step, and its §5 when two or more branches or PRs are in flight.
- Follow [rattlecage-pr](../rattlecage-pr/SKILL.md) at Step 6, before drafting any issue or PR, including one that picks up our work downstream.

## Hard rules

1. **Never push to `rattlecage`'s `main` without asking.** General reusable proofs proposed for `$RATTLE_DSP/proofs/dsp_core/` are verified and staged locally for the user to review and merge.
2. **Never call a backport "formally verified".** Rattle proofs cover the x86-64 Linux Rattle kernels in `rattle_opt/` only — never the C, C++, or Rust patch shipped to upstream.
3. **State every speedup against the upstream code as shipped**, in its default configuration, naming the backend, compiler, flags, CPU, and workload. Never claim ARM speed from QEMU emulation.
4. **Never leak `rattle_opt/` into an upstream PR branch.** Keep `rattle_opt/` on branch `rattle-opt`; put upstream patches on clean topic branches off upstream's integration branch (`develop` or `main` per `TARGET_SHEET.md`).
5. **Keep correctness fixes and optimizations in separate commits and branches**, fixes first ([`BACKPORT.md`](BACKPORT.md) §3).
6. **Respect copyleft boundaries ([`rattlecage-copyleft`](../rattlecage-copyleft/SKILL.md)).** Audit both the repo root and every target source file at Step 1. In any copyleft or mixed-license repo, follow `rattlecage-copyleft`: never copy code, specs, constants, or test vectors into `$RATTLE_DSP/proofs/dsp_core/`, never publish `rattle-opt` for `GPL-2.0-only`, and keep copyleft `rattle-opt` branches local/private unless explicitly approved under a compatible license.

## Workflow

Track all decisions, target-sheet gates, golden digests, proved crate verdicts, optimization techniques, and pinned measurements in `rattle_opt/FLOW_LEDGER.md`.

### 1. Fork setup, Target Sheet, _oracle_, and _contract_

1. **Clone the direct fork** into `~/code/rattle-scratchpad/<FORK-NAME>`, add `upstream`, fetch both remotes, and create local branch `rattle-opt` off upstream's integration branch (`develop` or `main` per `CONTRIBUTING.md`).
2. **Author `rattle_opt/TARGET_SHEET.md` first** (using [`TARGET_SHEET.md`](TARGET_SHEET.md)). Treat the target project as the specification: inspect `CONTRIBUTING.md`, `.github/workflows/`, build files (`CMakeLists.txt`, `CMakePresets.json`, `Cargo.toml`, `meson.build`, `Makefile`), distro/release configs, the tests, the code around your target, and open and recently merged PRs:
   - **Integration & policy rules:** root and per-file license (invoke [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md) immediately if any copyleft, optional GPL flag, or unclear license is present), PR base branch, branch naming, AI policy, formatter + pinned version, compiler warning gates, sanitizer presets, changelog/authorship rules, regression guards.
   - **Execution targets & backends:** every real build users ship (e.g., LAPACK/Accelerate/OpenBLAS default vs internal LU, WASM, embedded/small-stack library, SIMD dispatch paths), compilers, architectures, and **default FP contraction** (`-ffp-contract=on` on Apple Clang/arm64 vs GCC x86-64).
   - **Configuration options:** every option that changes output, speed or memory, its default, and the combinations upstream tests build.
   - **Work in flight:** open and recently merged PRs that touch the target files.
   - **Shipped impact map:** which targets actually execute the code you plan to optimize (and which targets bypass it via BLAS/LAPACK or hand-tuned SIMD).
   - **Stack budget:** caller thread stack constraints and baseline `-fstack-usage` frames.
   - **Verification coverage:** what runs natively on this x86-64 Linux box, what runs under local emulation (`zig cc` + `qemu-aarch64-static`, `wasm32-wasi`), and what runs on linked real hardware via `t3_environment_links` (MacBook Air / Raspberry Pi).
3. **Freeze the _oracle_:** build the unmodified upstream code in its own language and capture deterministic golden outputs + edge cases (boundary sizes, pivoting/singular inputs, NaN/extreme params) with SHA-256 digests, in the default configuration first and then in each option combination upstream tests. Also compute an **independent reference** for the same inputs ([`BACKPORT.md`](BACKPORT.md) §3). Where upstream misses it by more than its documented accuracy, handle the input as a possible defect under that section instead of freezing it as correct.
4. **Lock the numerical _contract_** (`docs/dsp/APPROACH.md` §5):
   - **Regime A:** Exact fixed-point (`ℤ` / Q-format, `0` LSB drift).
   - **Regime B:** Bit-exact IEEE-754 (`0 ULP`), explicitly scoped to builds **without FP contraction** (`-ffp-contract=off`), while auditing contracted ARM64 behavior separately.
   - **Regime C:** Algebraic equivalence over `ℤ`/`ℚ` + `IsFinite`/`NotNan` + explicit error/stability bound (`≤ ε`).
5. **Measure the _shipped_ baseline** on pinned CPU-0 across every relevant backend (e.g., both internal and LAPACK/SIMD-dispatched builds) at the real call shape, default configuration first.

**Done when:** `rattle_opt/TARGET_SHEET.md` and `rattle_opt/FLOW_LEDGER.md` are on disk, upstream rules, real backends, configuration options and overlapping PRs are recorded, oracle fixtures/digests are frozen, and shipped baseline timings are measured.

### 2. Portable Rattle proofs & direct native-language FFI (`stage: rattle-base`)

1. Read [`FFI.md`](FFI.md) and scaffold `rattle_opt/` as a standalone Bazel module (`MODULE.bazel`, `.bazelrc`, `.bazelversion`, `.gitignore`) depending on `@rattle` and `@rattle_dsp_proofs//dsp_core` (using `--disk_cache="$RATTLE_BAZEL_DISK_CACHE"`).
2. **Reuse `dsp_core` first:** before writing any proof, run hot-kernel snippets through `python3 "$RATTLE_DSP/docs/dsp/tools/jev_proof_match.py" match <file> --source "<library, language, flags>"`. Follow its advice (`@rattle_dsp_proofs//dsp_core` call + `bazel build`); the proof checker decides. Record every match and build outcome in `FLOW_LEDGER.md`.
   - If `TYPESAFE_API_KEY` is absent or Jev errors, inspect `$RATTLE_DSP/proofs/dsp_core/` directly — never block on Jev.
   - If a Jev `match` hits a named `dsp_core` entry, optionally fire the off-critical-path proof-fit blog dispatch if enabled in [`FLEET.md`](FLEET.md).
3. Create `rattle_opt/base/` (`#![total]`, `proved = True`, `0` axioms) modeling the library's exact algorithm at coarse-grained slice/array boundaries, plus the bridge `rattle_opt/BUILD.bazel` (`rattle_exports` + `cc_binary(linkshared = True, linkopts = ["-fuse-ld=bfd"])` + `rattle_join(o3 = True, whole_program = True)`).
4. **Write the C ABI header** `rattle_opt/include/<slug>_rattle.h` exposing every exported symbol with explicit `(ptr, len)` slice pairs and precondition comments.
5. **Write the direct native-language FFI parity & benchmark harness** in the library's own language (e.g. `rattle_opt/c_harness/test_rattle_ffi.c` + `bench_rattle_ffi.c`, or C++/Rust/Python equivalent), compiling the library's real source files alongside `lib<slug>_rattle.so` and verifying parity against the frozen oracle and live upstream functions.

**Done when:** `bazel test --disk_cache="$RATTLE_BAZEL_DISK_CACHE" @rattle_dsp_proofs//dsp_core:dsp_core_test //base:...` and `bazel build //:<slug>_bridge //:lib<slug>_rattle.so` exit `0` with 0 axioms, `dup_scan.py --min 2 --extra rattle_opt` shows zero duplicates of `dsp_core`, and the direct native-language FFI parity harness passes.

### 3. Optimize under fixed proof (`stage: rattle-opt`)

1. Apply optimizations in roofline order (`skills/rattle/references/large.md` §8 & `docs/dsp/APPROACH.md` §4):
   1. Algorithm & data layout (blocking, transposition/SoA, precomputed LUTs, state-space / Lookahead-K, exact fixed-point telescoping).
   2. Zero hot-path allocation & coarse-grained fusion (respecting the `TARGET_SHEET.md` stack budget).
   3. Branch and bounds-check elision (Cousot-Cousot intervals, power-of-2 bitmasks).
   4. Explicit `core::simd` (`f32x8` / `f64x4`) in `#[inline(never)]` kernels.
   5. Disjoint-slice multithreading (`std::thread::join`) when justified by call shape.
   6. Verified AVX-512 `asm fn` (last, for register-bound fused loops).
2. Iterate in Tier 0 (`proved = False`) only to confirm a candidate beats the shipped baseline past noise; discard non-wins before proving. Once it wins, prove it in `rattle_opt/opt/` under the exact Step 1 contract (`#![total]`, `proved = True`, `0` axioms).
3. **Planted-bug check:** inject one deliberate bug into each proved kernel, confirm `bazel test` refuses it, and restore the clean body.
4. **Codegen & parity audit:** check `objdump -d` on `lib<slug>_rattle.so` (`0` `ud2` traps, expected SIMD instructions, no unintended `%rsp` spills) and re-run the direct FFI parity + pinned benchmark harness.
5. **Reusable proofs:** if you proved a generally reusable primitive or lemma useful beyond this library, note it in `FLOW_LEDGER.md` and propose adding it to `$RATTLE_DSP/proofs/dsp_core/` — do **not** auto-push to `main`. In a copyleft repo, follow [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md): **do not** edit `$RATTLE_DSP/proofs/dsp_core/` in this session; record only a math-only cleanroom candidate in `FLOW_LEDGER.md`.

**Done when:** `bazel test --nocache_test_results` exits `0` with 0 axioms across `dsp_core`, `base`, and `opt`, planted-bug rejection passes, direct FFI parity passes, and `rattle_opt` timings are logged in `FLOW_LEDGER.md`.

### 4. Native-language backport & multi-target verification (`stage: backport`)

Read [`BACKPORT.md`](BACKPORT.md) and [`TARGET_SHEET.md`](TARGET_SHEET.md):

1. **Land correctness fixes first.** For each defect found so far, get the regression test _red_ on unmodified upstream, then commit the fix on its own branch ([`BACKPORT.md`](BACKPORT.md) §3).
2. **Triage optimizations** into Bucket A (portable to the library's native language) vs Bucket B (Rattle-only).
3. **Implement the native-language backport** cleanly and idiomatically in the library's own source files (C, C++, Rust, etc.) — zero Rattle headers, zero Bazel files, matching the project's style and coding standards. Keep upstream patches on a clean topic branch off upstream's integration branch (separate from `rattle-opt`). Give every constant a derivation and every LUT a generator script.
4. **Run the planted-bug check on the native tests:** corrupt each correction, guard, branch and constant in the patch, see the library's own suite go _red_, and restore it.
5. **Run the full multi-target verification matrix from `TARGET_SHEET.md`:**
   - **Direct FFI parity:** native backport vs `lib<slug>_rattle.so` (`base` and `opt`) at `-ffp-contract=off` (`0 ULP` under Regime B).
   - **Two references:** compare every output with the previous implementation (compatibility) and the independent reference (accuracy), and list the worst individual differences.
   - **Pinned CPU-0 multi-arm benchmark:** unmodified upstream (`shipped`) vs native backport vs `rattle-base` FFI vs `rattle-opt` FFI vs alternate backends (e.g. LAPACK/OpenBLAS/Accelerate). Cover the configuration and input matrix, default first.
   - **Complete cost:** linked code size, runtime helpers and maintenance on every target the change reaches.
   - **All upstream build backends & test suites:** run full unit/regression tests on **every** enabled backend (e.g. both `-DMRTK_USE_LAPACK=ON` and `-DMRTK_USE_LAPACK=OFF`), compiler warning gates, ASan/UBSan, and formatters (`clang-format`, `cargo fmt`, etc.).
   - **Stack frame budget audit:** run `gcc -O3 -fstack-usage` diff vs baseline across every touched file; resolve any over-budget frames before proceeding.
   - **Emulated cross-architecture checks:** for C/C++ libraries targeting ARM or WASM, compile with `zig cc -target aarch64-linux-musl -O3` (both **default FP contraction** and **`-ffp-contract=off`**) and compare baseline vs backport under `qemu-aarch64-static`; compile-check `zig cc -target wasm32-wasi` when WASM is a target.
   - **Embedded ABIs:** when the library supports a 16-bit `int` or MCU target, run its tests on that ABI per [`TARGET_SHEET.md`](TARGET_SHEET.md) §5.
   - **Linked real hardware verification (T3 Connect):** call `t3_environment_links`; if a Mac (Apple Silicon / Apple Clang / Accelerate) or ARM board (Raspberry Pi) is reachable and the target sheet includes ARM/macOS, delegate a clean verification & real-hardware benchmark run via `delegate_task` (`target.environmentId` + `target.projectId`) per [`TARGET_SHEET.md`](TARGET_SHEET.md) §4.

**Done when:** every backend's test suite, sanitizer/warning/formatter gate, stack-frame audit, cross-arch and target-ABI check, linked hardware check (if reachable), and multi-arm benchmark passes in every configuration, every fix has a recorded _red_ run, every planted bug was caught, no cell of the benchmark matrix regressed without a recorded decision, and all of it is in `rattle_opt/FLOW_LEDGER.md`.

### 5. Reproducible check script & handoff

1. Put all local gates into one executable script (`rattle_opt/scripts/check.sh` or `check_pilot.sh`) and run it end-to-end (`exit 0`).
2. If more than one branch or PR of ours is open, validate the complete series against current upstream ([`BACKPORT.md`](BACKPORT.md) §5).
3. Clean build/temp artifacts, shut down Bazel if needed, and verify clean `git status` on both `rattle-opt` and any clean PR topic branch (confirming zero `rattle_opt/` files exist on the topic branch).
4. Present a concise report citing only measured numbers from `rattle_opt/FLOW_LEDGER.md`: proved Rattle crates & trust tier, direct FFI parity & multi-arm benchmark table (headline speedup vs shipped, scoped to backend/compiler/CPU), cross-target/emulation/hardware results (each marked run, compiled only or not tested), configurations covered, complete cost, accuracy and compatibility results, and links to `TARGET_SHEET.md`, `FLOW_LEDGER.md`, and `check.sh`.

### 6. Offer upstream (only when the user asks)

Finishing the flow does not authorize posting. When the user asks to send work upstream, follow [rattlecage-pr](../rattlecage-pr/SKILL.md) for every issue and pull request.
