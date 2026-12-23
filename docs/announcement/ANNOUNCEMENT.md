> **Draft for owner review (updated 2026-12-22).** Do not post externally until approved. This version reflects the slimmed repository, standalone `proofs/` module, four skills (`rattlecage-scout`, `rattlecage`, `rattlecage-synth`, `rattlecage-pr`), Bash-only first run, and the three upstream PRs merged on 2026-12-22.

# Announcing `rattlecage`

We are releasing [`rattlecage`](https://github.com/offlineartisan/rattlecage), a set of agent skills and tools for optimizing DSP code with Anthropic's open-source language [Rattle](https://github.com/anthropics/rattle).

Rattle is a Rust-like, dependently typed language whose proofs reach x86-64 machine code. `rattlecage` wraps that compiler in a repeatable workflow for proving, optimizing, and backporting hot digital signal processing kernels directly into a library's own native language (C, C++, Rust, or Python), grounded in target-platform verification and honest benchmarks.

## Merged upstream case studies

Real merges against upstream maintainers' own review bars are the best test of whether this workflow produces useful patches. Three upstream PRs merged on 2026-12-22, and two more contributions were adopted or fixed directly by maintainers:

### 1. `rafat/wavelib` — [PR #42](https://github.com/rafat/wavelib/pull/42) (C99, merged `47adc9d8`)
Portable C99 optimization of direct-mode 1D/2D wavelet transforms (`src/wtmath.c`, `src/wavelib.c`): boundary/interior split, register-resident accumulators, 4-wide unit-stride interior paths with `restrict` and alias guards, single-branch modulo stepping, and removal of redundant full-signal copies and per-level heap allocations.

Measured on AMD Ryzen 9 7900X3D (x86-64 Linux, GCC 16.2.1 `-std=c99 -O3`, pinned CPU 0, 15-round interleaved ABAB):

| Transform | Workload | Before (µs) | After (µs) | Speedup |
|---|---|---:|---:|---:|
| `swt` | `db4 per N=1024 J=4` | 907.7 | 76.0 | **11.95×** |
| `modwt` | `db4 per N=1024 J=4` | 200.4 | 23.4 | **8.56×** |
| `imodwt` | `db4 per N=4096 J=4` | 688.3 | 137.1 | **5.02×** |
| `dwt` | `sym4 sym N=65536 J=5` | 1842.7 | 413.8 | **4.45×** |
| `idwt` | `db8 sym N=16384 J=5` | 449.7 | 131.2 | **3.43×** |

- **Verification:** `4,887 / 4,887` checks at `0 ULP` vs unmodified `HEAD` on that x86-64 Linux GCC setup; `1,959` 1D/2D transforms clean under ASan+UBSan; upstream `ctest` (`wavelibLibTests`) dropped from `65.08 s` to `51.08 s`.
- **Scope:** Direct-mode convolution paths only (FFT-mode and CWT untouched). Parity was tested on x86-64 Linux, not ARM64.

### 2. `h-shiono/MRTKLIB` — [PR #817](https://github.com/h-shiono/MRTKLIB/pull/817) (C, merged `84c9c67a`)
Blocked 4-wide internal matrix multiplication/LU solve (`src/core/mrtk_mat.c`) and row-major LAMBDA ambiguity search (`src/pos/mrtk_lambda.c`) for GNSS positioning.

**Independently timed by maintainer `h-shiono` on Apple M6 (Apple clang 21, `mrtk post` user CPU time):**

| Regression suite | Internal backend (WASM / no-LAPACK) | Apple Accelerate (default build) |
|---|---|---|
| MADOCA PPP-AR | `5.70 s → 1.27 s` (**4.5×**) | `0.53 s → 0.55 s` (0.96×) |
| CLAS VRS-RTK | `24.5 s → 7.7 s` (**3.2×**; `3.1×` on final `93940301`) | `4.5 s → 4.2 s` (1.07×) |
| CLAS PPP-RTK | `7.84 s → 4.48 s` (**1.75×**) | `3.91 s → 3.90 s` (1.00×) |
| MADOCA PPP | `0.26 s → 0.25 s` (1.04×) | `0.25 s → 0.25 s` (1.00×) |

**Direct C FFI & cross-architecture follow-up:**
- **AMD Ryzen 9 7900X3D** (GCC 16.2.1 `-O3 -std=c11 -fno-fast-math -ffp-contract=off`, pinned CPU 0, 4-kernel subtotal `lambda_12 + lambda_24 + kf_32x16 + lsq_16x48`): `pre-817 C` `77.98 µs` → `merged-817 C` `32.88 µs` (**2.37×**, capturing 92.9% of the proved AVX2 Rattle kernel via C FFI at `29.46 µs` / **2.65×**), `0 ULP` across all 6 suites.
- **Apple M4 MacBook Air** (arm64 macOS, Apple clang 17.0.0, batched `CLOCK_UPTIME_RAW`): Internal `-ffp-contract=off` measured **2.39×** on `kf_32x16` (`38.41 → 16.07 µs`), **2.69×** on `lsq_16x48` (`7.29 → 2.71 µs`), and **1.72×** on `lambda_24` (`42.68 → 24.79 µs`) with `0` bit diffs; under Apple Clang default flags, only `matmul("TN")` (`kf_32x16`) differs (`<= 3.33e-16`) due to ARM64 FMA contraction; Accelerate `lambda_24` sped up **1.40×** while `kf_32x16` regressed slightly (`7.09 → 7.67 µs`).
- **Why this reshaped the workflow:** The maintainer's Apple M6 review caught four issues our initial x86-64 setup missed (a LAPACK `matinv` return-code assertion failure, default arm64 FMA contraction in `ecef2pos()`, unused 66 KB / 17 KB stack buffers in `filter()`/`smoother()`, and targeting `main` instead of `develop`). That feedback directly motivated the new **Target Sheet**, stack-usage gates, and cross-arch testing in `rattlecage`.

### 3. `cycfi/q` — [PR #110](https://github.com/cycfi/q/pull/110) (C++20, merged `d4902621`)
Writing formal pole-stability preconditions (`0 <= a < 1`) caught a real bug in `ar_envelope_follower` and `peak_envelope_follower`: the degree-3 Maclaurin polynomial `fast_exp3(-2/(sps*dur))` turns negative below `26.1 µs` (`x < -1.596`) and crosses the unit-circle stability boundary `a < -1` below `16.6 µs` (`x < -2.513`) at 48 kHz, reaching `a = -6.54` at `10 µs` (a **7.54× overshoot** on sample 0 and **`-inf` overflow at sample 47**). Replacing `fast_exp3` with `std::exp` at control rate keeps the pole inside `[0, 1)` for every duration (`60/60` samples finite in `[0.492248, 0.500000]`). Maintainer Joel de Guzman reproduced the blow-up, requested regression tests and a comment update, and merged the fix.

### Maintainer-adopted ideas & fixes
- **`HEnquist/rubato` ([PR #156](https://github.com/HEnquist/rubato/pull/156), open):** Our PR #155 was closed; the maintainer adopted the fused stereo sinc-blend-and-dot idea as smaller primitives (`blended_dot_2ch`, `dot_products_1ch`, `make_combined_sinc`), reporting **-34% to -49%** per stereo chunk on x86 AVX (Core Ultra 7 356H) and **-40% to -55%** on ARM NEON (Snapdragon X Elite) at 256 taps.
- **`jurihock/qdft` ([PR #13](https://github.com/jurihock/qdft/pull/13) → [`6e53f31`](https://github.com/jurihock/qdft/commit/6e53f31bccd996c477fca53fcee3874914f8acea)):** Maintainer replaced non-portable `std::acos<double>(-1)` with `std::numbers::pi`.

## When we don't patch

Some libraries came out slower with Rattle and we left them alone. `pffft` and `libblur`, for example, already ship well-tuned SIMD. When upstream already ships hand-tuned SIMD or uses Accelerate or BLAS, the right answer is often not to patch.

## Limits, authorship, and roadmap

- **Proof boundary:** Formal Rattle proofs cover only the x86-64 Linux Rattle kernels (`proofs/dsp_core/` and each fork's `rattle_opt/`). They **never** cover C, C++, Rust, or Python backports sent upstream; those rely on unit tests, sanitizers, stack checks, and parity tests on each target.
- **Research preview:** Rattle is unaudited research software with [known holes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md). Do not rely on it for production or untrusted code.
- **Authorship and upstream etiquette:** Agents wrote most of the code, proofs, and initial PR text under human direction. Our early PRs did not disclose AI use; on 2026-12-22 we added an AI disclosure to every open post, narrowed exactness claims to tested setups, withdrew PRs that conflicted with project rules or didn't help shipped packages (`adaptif #356`, `obspy #3855`, `qdft #14`), and wrote those rules into the skills ([`rattlecage-pr`](../../skills/rattlecage-pr/SKILL.md)).
- **Platform requirements & headless roadmap:** Building and executing Rattle kernels requires x86-64 Linux with AVX2 (4–6 hours on 12 cores from source). Headless environment support is on the roadmap — portable checkouts, a prebuilt x86-64 Linux container image, remote build/proof targeting for macOS/Windows/ARM hosts, and remote `./start doctor` checks. It is remote execution of x86-64 Linux, not a native ARM port.

## Try it in 30 seconds (Bash only)

No Rattle compiler, no Python, and no API key required for the offline demo or local scouting:

```sh
git clone --depth 1 https://github.com/offlineartisan/rattlecage.git
cd rattlecage
./start
./start install
```

Open a new agent session and ask in plain language.

- “Use rattlecage to scout for improvements.”
- “Put this repo in a rattlecage and speed up the resampler.”
- “Create a rattlecage synth with a warm bass and a filter sweep.”

Run `./demo/run.sh --quick` (requires a C++20 compiler) to build and test the pinned `cycfi/q #110` bug and fix from upstream source, or `./demo/run.sh` for all four upstream reproductions.

---

## Short version (under 280 characters)

Released rattlecage, agent skills and tools for optimizing DSP code with Anthropic's Rattle: standalone 152 KB proofs/ module, Bash-only onboarding, native C/C++/Rust backport skills, and 3 merged upstream PRs (wavelib #42, MRTKLIB #817, cycfi/q #110). https://github.com/offlineartisan/rattlecage

---

## Medium version (about 130 words)

We released `rattlecage` (https://github.com/offlineartisan/rattlecage), a set of agent skills and tools for optimizing DSP code with Anthropic's open-source language Rattle (`anthropics/rattle`).

The slimmed repo pins the Rattle toolchain and our AVX-512 EVEX patch (downloaded by `./start toolchain`), a standalone 152 KB Bazel proof module (`proofs/dsp_core`), Bash-only onboarding (`./start`), and four agent skills: `rattlecage-scout` (read-only local review), `rattlecage` (native C/C++/Rust/Python backports with Target Sheets and direct C FFI in isolated forks), `rattlecage-synth` (new instruments and pure-Rust GEDK ports), and `rattlecage-pr` (disclosed, fork-staged pull requests). Three upstream PRs merged on 2026-12-22: `rafat/wavelib#42` (2.1×–11.9× direct-mode C99 wavelets), `h-shiono/MRTKLIB#817` (1.75×–4.5× internal GNSS matrix math on Apple M6), and `cycfi/q#110` (C++20 envelope follower fix).

Agents wrote most code and proofs under human direction. Formal proofs cover only x86-64 Linux Rattle kernels (unaudited preview), not upstream patches.
