# rattlecage

dsp toolkit and optimizer utilizing rattle and jev.

in alpha i guess

## install

```sh
git clone --depth 1 https://github.com/offlineartisan/rattlecage.git
cd rattlecage
./start
./start install
```
Optional but recommended [Jev scoring](docs/dsp/JEV_PROOF_MATCH.md) 

**Open a fresh session in your project and ask in plain language.** Agents that support automatic skill selection can choose the workflow from your request.

| Command | Skill | What happens |
|---|---|---|
| “Use rattlecage to scout for improvements.” | [`rattlecage-scout`](skills/rattlecage-scout/SKILL.md) | Read-only local review. Get a candidate loop, which builds run it, a possible proof match and a regression test. |
| “Put this repo in a rattlecage and speed up the resampler.” | [`rattlecage`](skills/rattlecage/SKILL.md) | Prove an optimized kernel with [Rattle](#building-the-toolchain) and test a patch in the library’s own language in a direct fork. |
| “Create a rattlecage synth with a warm bass and a filter sweep.” | [`rattlecage-synth`](skills/rattlecage-synth/SKILL.md) | Build a playable instrument or port DSP to pure Rust with [GEDK](https://github.com/offlineartisan/gedk). |
| “Open a rattlecage PR for this fix.” | [`rattlecage-pr`](skills/rattlecage-pr/SKILL.md) | Draft a PR that leads with the user benefit, discloses AI use and proof scope, and review it on your fork before it goes upstream. |
| “Use rattlecage to scout bounties.” | [`rattlecage-bounties`](skills/rattlecage-bounties/SKILL.md) | Shortlist bug-bounty engagements with native code in scope, check their rules, and keep every finding private until its owner agrees to publish. |
| “Catch me up.” | [`rattlecage-catch-up`](skills/rattlecage-catch-up/SKILL.md) | Pick up parked `dsp_core` proofs: check they are still needed, re-prove them on the current base, and get a 15-second summary with one next step. |
| `/rattlecage-video` *(only when you type it)* | [`rattlecage-video`](skills/rattlecage-video/SKILL.md) | Make a narrated film about a PR, a proof or overall progress, in the style of the [demo film](demo/README.md). It stays on your machine. |
| *(Triggered automatically on copyleft repos)* | [`rattlecage-copyleft`](skills/rattlecage-copyleft/SKILL.md) | Enforce MIT vs GPL/LGPL/AGPL/MPL boundaries when scouting, proving, porting, or contributing proofs. |

For a first look, try the scout in a local checkout. It needs no compiler. Profile the suggested loop before optimizing it. If your agent requires explicit invocation, select the skill by its name in the table.

<details>
<summary>Custom paths, troubleshooting and removal</summary>

- **Check your setup** with `./start doctor`. Missing compilers are fine for the offline demo and local scouting.
- **Another skills directory** can be selected with `./start install --skills-dir ~/.claude/skills`. Pass the same option to `doctor` and `uninstall`.
- **Conflict** means an entry already occupies a skill name. Check where it points before moving it or use another skills directory. An equivalent link already reaches the right skill.
- **No symlink support** or **skill missing in the agent**? Give the agent the absolute path to [the scout instructions](skills/rattlecage-scout/SKILL.md) and ask it to follow local mode. For an installed skill, check the configured directory and restart the agent.
- **Updating** the checkout with `git pull --ff-only` also updates the linked skills. After upgrading from the old skill names, run `./start install` again and start a fresh session. The installer retires old direct links to this checkout only after the new links are ready.
- **Removing** with `./start uninstall` unlinks direct symlinks to the rattlecage skill directories in this checkout. It keeps indirect links, other checkouts and project files. Run it before moving the checkout.

</details>

## what are all these things nicholas?

| Path | Contents |
|---|---|
| [`skills/`](skills) | The rattlecage skills plus the upstream [Rattle](skills/rattle/SKILL.md) and [AnTT](skills/antt/SKILL.md) authoring guides |
| [`proofs/`](proofs/README.md) | Standalone portable Bazel proof module (`rattle_dsp_proofs`, holding `proofs/dsp_core/`: complex multiplies, biquads, scalar binary32/64 helpers, and SIMD lane facts — 152 KB, usable directly from external forks) |
| [`docs/dsp/`](docs/dsp/README.md) | Method, proof patterns, [copyleft & licensing policy](docs/dsp/LICENSING.md), target list, and [fork migration plan](docs/dsp/MIGRATION_PLAN.md) |
| [`docs/announcement/UPSTREAM.md`](docs/announcement/UPSTREAM.md) | Bug fixes and optimizations offered upstream, and what happened to them |
| [`demo/`](demo/README.md) | Offline example, film source, and four upstream bug reproductions |
| [`toolchain/`](toolchain/README.md) | The pinned [Rattle](https://github.com/anthropics/rattle) commit, and our one change to it, which adds AVX-512 float masking, broadcast and exception-suppression forms |

## some stuff it did

Each result links to a public pull request with its measurements and tests. Formal Rattle proofs cover our separate x86-64 Linux kernels only — never the C, C++, or Rust patches sent upstream. All timestamps below are UTC.

| Pull request | Status & turnaround | Headline result |
|---|---|---|
| [cycfi/q #110](https://github.com/cycfi/q/pull/110) | Merged (`d4902621`) · **1h 00m** | Stops `7.54×` overshoot and `-inf` blow-up at short envelope attack/release times |
| [MRTKLIB #817](https://github.com/h-shiono/MRTKLIB/pull/817) | Merged (`84c9c67a`) · **17h 10m** | **1.75×–4.5×** faster `mrtk post` on Apple M6 with the internal matrix backend (Accelerate unchanged) |
| [wavelib #42](https://github.com/rafat/wavelib/pull/42) | Merged (`47adc9d8`) · **18h 13m** | **2.10×–11.95×** faster direct-mode 1D/2D wavelets on Ryzen 9 7900X3D (`0 ULP` on tested setup; FFT mode unchanged) |
| [wavelib #43](https://github.com/rafat/wavelib/pull/43) | Merged (`3d66137c`) · **20h 58m** | Restores MSVC, C++, and C89 builds after `#42` via `WAVELIB_RESTRICT` with identical `gcc -O3` codegen |
| [rubato #156](https://github.com/HEnquist/rubato/pull/156) | Maintainer PR open (from [#155](https://github.com/HEnquist/rubato/pull/155)) | Maintainer adopted fused-sinc design: **-34% to -55%** stereo chunk time on AVX/SSE/NEON |
| [qdft #13](https://github.com/jurihock/qdft/pull/13) | Fixed directly by maintainer ([`6e53f31`](https://github.com/jurihock/qdft/commit/6e53f31bccd996c477fca53fcee3874914f8acea)) | Replaced non-portable `std::acos<double>(-1)` with `std::numbers::pi` |

### 1. `cycfi/q` — [PR #110](https://github.com/cycfi/q/pull/110) (C++20 bug fix)

- **Timeline (1h 00m):** Opened `2026-12-22 01:07 UTC` (`52a0d21e`) → maintainer `@djowel` reproduced the blow-up and requested regression tests and a comment fix at `01:18 UTC` (+11m) → tests and comment update pushed at `01:39 UTC` (`d2187974`, +32m) → merged into `develop` at `02:07 UTC` (`d4902621`).
- **Measured fix (`g++ -std=c++20 -O2`, 48 kHz, steady `0.5` input, `10 µs` attack/release):** Replacing the cubic `fast_exp3` approximation with `std::exp` at control rate changes the pole from an unstable `a = -6.5424` (`y[0] = 3.7712`, `7.54×` overshoot, `-inf` overflow at sample 47) to `a = 0.0155` (`60/60` samples finite in `[0.4922, 0.5000]`). Because coefficients are computed in constructors and `config()`/`attack()`/`release()`, the per-sample audio loop incurs zero extra cost.
- **End-user & downstream benefit:** Audio plugins, synthesizers, and real-time dynamics processors built on Cycfi Q (such as fast brickwall limiters and transient shapers) can set sub-26 µs attack/release times without NaN/`-inf` audio lockups or full-scale output spikes.

### 2. `h-shiono/MRTKLIB` — [PR #817](https://github.com/h-shiono/MRTKLIB/pull/817) (C performance, milestone `v0.7.21`)

- **Timeline (17h 10m):** Opened `2026-12-21 22:30 UTC` (against `main`) → bot flagged test coverage at `22:33 UTC` (+4m); direct unit tests pushed at `22:36 UTC` (`5b505167`, +7m) → maintainer `@h-shiono` tested on Apple M6 / Apple Clang 21 and requested 4 changes at `2026-12-22 10:03 UTC` (+11h 33m: LAPACK `matinv` assertion, restore `ecef2pos()` and scope 0 ULP, drop unused 66 KB / 17 KB stack buffers from `filter()`/`smoother()`, retarget `develop`) → all items addressed and rebased onto `develop` at `14:02 UTC` (`93940301`, +15h 32m) → maintainer re-verified full suites and approved at `15:14 UTC` (+16h 44m) → merged into `develop` at `15:39 UTC` (`84c9c67a`), milestoned `v0.7.21` at `15:59 UTC`.
- **Benchmarks:**
  - *Independently timed by `@h-shiono` (`mrtk post` user CPU time, Apple M6, Apple Clang 21, internal matrix backend):* MADOCA PPP-AR `5.70 s → 1.27 s` (**4.5×**), CLAS VRS-RTK `24.5 s → 7.7 s` (**3.2×**, re-verified **3.1×** on final `93940301`), CLAS PPP-RTK `7.84 s → 4.48 s` (**1.75×**), MADOCA PPP `0.26 s → 0.25 s` (1.04×). Default Apple Accelerate builds showed no clear end-to-end change (`0.53 → 0.55 s`, `4.5 → 4.2 s`, `3.91 → 3.90 s`).
  - *Kernel microbenchmarks (internal backend, x86-64 Linux, `gcc -std=c99 -O3 -fno-fast-math`, pinned CPU 0, 20 ABBA rounds):* `kf_32x16` `63.54 → 20.94 µs` (**3.03×**), `lsq_16x48` `12.78 → 4.28 µs` (**2.98×**), `lambda_12` `5.42 → 3.31 µs` (**1.64×**), `lambda_24` `33.10 → 22.46 µs` (**1.47×**); estimation + LAMBDA subtotal `115.33 → 51.57 µs` (**2.24×**).
  - *Parity & tests:* `0 ULP` with `-ffp-contract=off`; under default arm64 Clang FMA contraction, `matmul("TN")` shifts 7 lines across 2 post-processing files by `≤ 0.1 mm` with identical fix status. Full suites pass (`555` LAPACK, `488` internal).
- **End-user & downstream benefit:** Speeds up every non-LAPACK MRTKLIB target — especially the Emscripten/WebAssembly browser build (`mrtk_web`) and portable/embedded GNSS positioning builds — cutting multi-epoch PPP-AR and VRS-RTK post-processing times by up to 4.5× without changing fix status or inflating `filter()`/`smoother()` stack frames.

### 3. `rafat/wavelib` — [PR #42](https://github.com/rafat/wavelib/pull/42) & [PR #43](https://github.com/rafat/wavelib/pull/43) (C99 performance + portability)

- **Timelines:**
  - **#42 (18h 13m):** Opened `2026-12-21 22:35 UTC` (`d430b995`, `3b598cf7`) → title narrowed and AI/parity scope disclosures added `2026-12-22 14:58 UTC` (+16h 23m) → merged into `master` by `@rafat` at `16:48 UTC` (`47adc9d8`) with zero revision rounds.
  - **#43 (20h 58m):** Opened `2026-12-22 17:42 UTC` (`3c7c5d72`, 54 minutes after `#42` merged) to replace bare C99 `restrict` with `WAVELIB_RESTRICT` → merged into `master` by `@rafat` on `2026-12-23 14:40 UTC` (`3d66137c`), with instruction-for-instruction identical `gcc -O3` object code.
- **Upstream benchmarks (AMD Ryzen 9 7900X3D, x86-64 Linux, GCC 16.2.1 `-std=c99 -O3`, pinned CPU 0, 15 interleaved ABAB rounds):**
  - `swt` (`db4 per N=1024 J=4`): `907.7 → 76.0 µs` (**11.95×**); `db8 per N=16384 J=4`: **8.50×**
  - `modwt` (`db4 per N=1024 J=4`): `200.4 → 23.4 µs` (**8.56×**)
  - `imodwt` (`db4 per N=4096 J=4`): `688.3 → 137.1 µs` (**5.02×**)
  - `dwt` (`sym4 sym N=65536 J=5`): `1842.7 → 413.8 µs` (**4.45×**)
  - `idwt` (`db8 sym N=16384 J=5`): `449.7 → 131.2 µs` (**3.43×**)
  - Upstream `ctest` (`wavelibLibTests`): `65.08 s → 51.08 s`; `4,887/4,887` checks at `0 ULP` on that setup; `1,959` ASan+UBSan transforms clean. Direct-mode convolution only; FFT-mode and CWT are untouched.
- **End-user & downstream benefits (measured in open downstream PRs):**
  - **iOS/macOS ECG detection ([CardioKit/PeakSwift #42](https://github.com/CardioKit/PeakSwift/pull/42), open):** End-to-end Kalidas QRS R-peak detection runs **2.20×–2.24× faster** on Apple M4 (`Swift 6.2.3 -c release`, e.g., 65k-sample 512 Hz ECG `1.69 ms → 0.77 ms`, `129/129` identical R-peaks) and Swift `StationaryWaveletTransformation` runs **3.17×–5.33× faster** (`0.000e+00` diff), reducing latency and battery overhead on live ECG streams.
  - **Browser & Node.js WebAssembly ([flatironinstitute/wasmlets #5](https://github.com/flatironinstitute/wasmlets/pull/5), open):** End-to-end `wavedec` runs **1.98×–2.30× faster** and `wavedec` + `waverec` round-trips run **1.75×–1.95× faster** including JS↔WASM marshaling (`sym4 N=65536 J=5`: `1.46 ms → 0.75 ms`, `216/216` tests pass, +10.2 KB ESM).
  - **System packages ([NixOS/nixpkgs #606076](https://github.com/NixOS/nixpkgs/pull/606076), [freebsd/freebsd-ports #710](https://github.com/freebsd/freebsd-ports/pull/710), open):** Package bumps bring **2.49×–5.13×** (`x86_64-linux` Nix `stdenv`), **3.20×–7.39×** (`x86_64` Release), and **3.91×–17.78×** (Apple M4 ARM64 Clang 17, `0 ULP`) direct-mode speedups to downstream software linking `libwavelib.so` with zero ABI change.
  - **Windows / C++ / C89 consumers (`#43`):** Keeps default MSVC (`/TC`, e.g., `vcpkg`), C++ vendoring projects (such as BrainFlow), and C89 toolchains building cleanly while retaining compiler no-alias hints (`__restrict` / `__restrict__`).

### Maintainer-adopted work (our PR closed, not merged)

- **`HEnquist/rubato` ([PR #156](https://github.com/HEnquist/rubato/pull/156), open; replaces [#155](https://github.com/HEnquist/rubato/pull/155)):** `#155` opened `2026-12-22 00:50 UTC` → maintainer opened `#156` at `10:19 UTC` (+9h 29m) adopting the fused-sinc approach in smaller primitives (`blended_dot_2ch`, `dot_products_1ch`, `make_combined_sinc`) and closed `#155` at `10:20 UTC`. Maintainer-measured chunk time at 256 taps: **-34% to -49%** stereo AVX / **-37% to -46%** SSE (Core Ultra 7 356H) and **-40% to -55%** stereo NEON (Snapdragon X Elite), cutting CPU load for Rust audio apps and resamplers using `rubato`.
- **`jurihock/qdft` ([PR #13](https://github.com/jurihock/qdft/pull/13) → [`6e53f31`](https://github.com/jurihock/qdft/commit/6e53f31bccd996c477fca53fcee3874914f8acea)):** `#13` opened `2026-12-21 22:04 UTC` → maintainer fixed non-portable `std::acos<double>(-1)` directly with `std::numbers::pi` at `2026-12-22 09:59 UTC` (+11h 55m) and closed `#13` at `10:02 UTC`, unblocking C++20 builds on strict standard libraries.

## some rough edges
need a plan for evaluating proofs for reuse from contributors
the wanton hoovering up of proofs from rewrites can get a little sticky with gpl, see the copyleft skill.


## Building the toolchain

Only the proof and optimization work requires this step. Run `./start doctor` on your proof host first. You need x86-64 Linux with AVX2, 32 GiB of memory, GCC, rustup, Bash 4.4+, GNU coreutils, network access and [Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`. Allow four to six hours on 12 cores for a first build. The [bootstrap guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) explains long silent periods.

Rattle's sources are Anthropic's and are not in this repository. `./start toolchain` downloads the pinned version (about 1 GB on disk) and applies [our AVX-512 patch](toolchain/README.md). Reuse an existing compiler when available.

```sh
./start toolchain
if [ ! -x rattle/build/rattle ]; then
  (cd antt && rustup target add x86_64-unknown-linux-musl) && (cd rattle && ./bootstrap.sh)
fi
```

Then check the shared proofs.

```sh
(cd proofs && bazel test --disk_cache="$HOME/.cache/rattle-bazel-disk-cache" //dsp_core/...)
```

## Relationship to Rattle

The language, compiler, proof assistant and processor model are Anthropic's work. We pin their sources and download them when needed. See [their README](https://github.com/anthropics/rattle#readme) for how Rattle works, its open questions and its security notes.

## License

[MIT License](LICENSE), except where a folder's `NOTICE` or license file says otherwise (Anthropic's guides in [`skills/rattle/`](skills/rattle/LICENSE) and [`skills/antt/`](skills/antt/LICENSE) and [`toolchain/avx512-evex.patch`](toolchain/LICENSE-APACHE-2.0) remain Apache-2.0). See [`NOTICE`](NOTICE) and the [licensing and copyleft policy](docs/dsp/LICENSING.md) (required reading before contributing to `proofs/dsp_core/` or using `rattlecage` on GPL/LGPL/AGPL/MPL repos).
