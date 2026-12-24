# Upstream Work Roundup

This page tracks bug fixes and optimization patches we sent to open-source DSP repositories while building `rattlecage`. Statuses were checked live on GitHub on 2026-12-22.

**Scope of proofs and authorship.** Our formal Rattle proofs cover the separate Rattle kernels (shared proofs in [`proofs/dsp_core/`](../../proofs/README.md) and per-library proofs kept on a `rattle-opt` branch in each library's fork), not the C, C++, or Rust code submitted upstream. Upstream patches are checked with unit tests, sanitizers, and bit-exact or bounded-error comparisons against frozen oracles. Agents wrote most of the code, proofs, and initial PR text under human direction. The posts did not say so at first. On 2026-12-22 we added an AI disclosure to all 70 that were still open, limited their exactness claims to the setup we tested, and removed "formally verified" from their titles.

**Exactness.** "Bit-exact", "0 ULP" and "0 LSB" on this page mean our tests found no differences on one x86-64 Linux machine. Other architectures were not tested unless an entry says so.

## Merged or adopted

- **[rafat/wavelib#42](https://github.com/rafat/wavelib/pull/42)** (optimization, C99): Portable C99 boundary/interior split, register-resident accumulators, 4-wide unit-stride interior paths, single-branch modulo stepping, and eliminated redundant copies/per-level heap allocations in direct-mode DWT, IDWT, SWT, MODWT, and IMODWT (`src/wtmath.c`, `src/wavelib.c`). Measured on AMD Ryzen 9 7900X3D (x86-64 Linux, GCC 16.2.1 `-std=c99 -O3`, pinned CPU 0, 15-round interleaved ABAB): **2.10×–11.95×** faster (`swt` `907.7 → 76.0 µs`, **11.95×**; `modwt` `200.4 → 23.4 µs`, **8.56×**; `imodwt` `688.3 → 137.1 µs`, **5.02×**; `dwt` `1842.7 → 413.8 µs`, **4.45×**; `idwt` `449.7 → 131.2 µs`, **3.43×**), `4,887/4,887` checks at `0 ULP` on that setup, `1,959` ASan+UBSan checks clean, and upstream `ctest` (`wavelibLibTests`) `65.08 s → 51.08 s`. Direct-mode convolution only; FFT-mode and CWT untouched. **Status:** Merged on 2026-12-22 (`47adc9d8`).
- **[h-shiono/MRTKLIB#817](https://github.com/h-shiono/MRTKLIB/pull/817)** (optimization, C): Blocked 4-wide internal matrix math (`src/core/mrtk_mat.c`) and row-major LAMBDA ambiguity search (`src/pos/mrtk_lambda.c`) with small stack scratch in `lsq()`. Independently timed by the maintainer on **Apple M6 (Apple clang 21)** across `mrtk post` regression suites: **4.5×** on MADOCA PPP-AR (`5.70 s → 1.27 s`), **3.2×** (re-verified `3.1×` on final `93940301`) on CLAS VRS-RTK (`24.5 s → 7.7 s`), and **1.75×** on CLAS PPP-RTK (`7.84 s → 4.48 s`) on the internal matrix backend (used by WebAssembly and non-LAPACK builds), with no clear gain on the default Apple Accelerate build. Direct C FFI microbenchmarks on AMD Ryzen 9 7900X3D (`gcc -O3 -ffp-contract=off`) measured **2.37×** for the merged C backport (`77.98 → 32.88 µs`, capturing 92.9% of the proved AVX2 Rattle kernel's `29.46 µs` / `2.65×`), and batched kernel runs on an Apple M4 MacBook Air (`Apple clang 17.0.0`) verified **2.39×** (`kf_32x16`) and **2.69×** (`lsq_16x48`) on the internal backend with `0` bit diffs under `-ffp-contract=off`. **Status:** Merged into `develop` on 2026-12-22 (`84c9c67a`) after addressing four review items (LAPACK `matinv` return-code assertion, restoring `ecef2pos()` and scoping 0 ULP to non-contracted builds, removing unused 66 KB / 17 KB stack buffers from `filter()`/`smoother()`, and retargeting `develop`).
- **[cycfi/q#110](https://github.com/cycfi/q/pull/110)** (bug fix, C++20): Replaced the cubic `fast_exp3` approximation with `std::exp` in `ar_envelope_follower` and `peak_envelope_follower` so short attack and release times do not overshoot (`7.54×` at sample 0) or blow up to `-inf` at sample 47. **Status:** Merged on 2026-12-22 (`d4902621`) after the maintainer reproduced the blow-up and requested regression tests and a comment update.
- **[HEnquist/rubato#156](https://github.com/HEnquist/rubato/pull/156)** (optimization idea adopted; replaces our closed **[PR #155](https://github.com/HEnquist/rubato/pull/155)** and **[issue #154](https://github.com/HEnquist/rubato/issues/154)**): Fused sinc-blending and dot-product pass for mono, stereo, and 3+ channels. **Status:** Our code in #155 was closed, not merged. The maintainer adopted the stereo fusion idea in small primitives (`blended_dot_2ch`, `dot_products_1ch`, `make_combined_sinc`) in #156 (open; reports 34% to 49% less time per stereo chunk on AVX and 37% to 46% on SSE on a Core Ultra 7 356H, and 40% to 55% less time on NEON on a Snapdragon X Elite, 256 taps).
- **[jurihock/qdft#13](https://github.com/jurihock/qdft/pull/13)** (bug fix, fixed by maintainer): Reported non-portable `std::acos<double>(-1)` in `cpp/src/qdft/qdft.h`. **Status:** PR #13 closed; the maintainer fixed the bug directly in commit [`6e53f31`](https://github.com/jurihock/qdft/commit/6e53f31bccd996c477fca53fcee3874914f8acea) using `std::numbers::pi`.

## Open

### Open with review feedback

- **[PetteriAimonen/libfixmath#64](https://github.com/PetteriAimonen/libfixmath/pull/64)**, split into **[#66](https://github.com/PetteriAimonen/libfixmath/pull/66)**, **[#67](https://github.com/PetteriAimonen/libfixmath/pull/67)**, **[#68](https://github.com/PetteriAimonen/libfixmath/pull/68)**, and **[#69](https://github.com/PetteriAimonen/libfixmath/pull/69)** (optimizations): Q16.16 `sqrt` (#66), `exp`/`log`/`trig` (#67), `mul`/`div` (#68), and opt-in FFT twiddle table (#69). **Status:** Open; split into four smaller PRs after a reviewer tested #64 on AVR (ATmega64) and Cortex-M and found 16-bit `int` `__builtin_clz` truncation, 4 KB FFT stack usage on 4 KB SRAM targets, and rounding differences.
- **[quartiq/idsp#66](https://github.com/quartiq/idsp/pull/66)** (optimization): Branchless CORDIC microrotations and pre-expanded hyperbolic steps. **Status:** Open; maintainer noted Stabilizer does not use CORDIC, asked for embedded Cortex-M benchmarks instead of x86 numbers, and asked for human-reviewed PR text.
- **[betaflight/betaflight#16234](https://github.com/betaflight/betaflight/pull/16234)** (bug fix): Resync `laggedMovingAverageUpdate` running sum on ring wraparound to stop silence DC drift. **Status:** Open; a reviewer noted that flight-code PRs require a Blackbox log showing no flight impact.
- **[sunsided/libfixkalman#3](https://github.com/sunsided/libfixkalman/pull/3)** (optimization): Specialized 2x2 and 3x3 Q16.16 Kalman predict and correct paths. **Status:** Open; automated bot review only (answered as false positives against `fixkalman.c`), no maintainer reply yet.

### Open bug fixes (no maintainer reply yet)

- **[RustAudio/dasp#207](https://github.com/RustAudio/dasp/pull/207)**: Fix `Bounded::get` and `get_mut` ignoring `self.start` (returning wrong or popped slots) and `no_std` `sqrt(+inf)` returning `NaN`. **Status:** Open.
- **[mackron/miniaudio#1232](https://github.com/mackron/miniaudio/pull/1232)**: Clamp inputs to `[-1, 1]` and zero `NaN` in `ma_pcm_f32_to_s16__sse2` so large positive samples and `NaN` do not invert to `-32768`. **Status:** Open.
- **[Signalsmith-Audio/dsp#2](https://github.com/Signalsmith-Audio/dsp/pull/2)**: Guard non-power-of-2 sizes in `Hadamard` (fixing an ASan heap-buffer-overflow on odd dynamic sizes and silent 50% energy loss on static sizes) and include `<cmath>` in `mix.h`. **Status:** Open.
- **[daisyaudio/DaisySP#223](https://github.com/daisyaudio/DaisySP/pull/223)**: Use `SoftClip` in `Limiter`, clamp negative frequencies in `OnePole::SetFrequency`, and clamp `DelayLine::ReadHermite` wrap indices. **Status:** Open.
- **[PaulStoffregen/Audio#508](https://github.com/PaulStoffregen/Audio/pull/508)**: Fix negative out-of-bounds delay-line reads and wrong LFO-phase fractional interpolation in `AudioEffectFlange`. **Status:** Open.
- **[xiph/rnnoise#289](https://github.com/xiph/rnnoise/pull/289)**: Clamp AVX `tanh8_approx` and `sigmoid8_approx` inputs to `[-16, 16]` so large inputs and infinities do not propagate `NaN`. **Status:** Open.
- **[SamiPerttu/fundsp#101](https://github.com/SamiPerttu/fundsp/pull/101)**: Remove six `unsafe f32::to_int_unchecked::<usize>` undefined-behavior sites. **Status:** Open.
- **[cwida/ALP#51](https://github.com/cwida/ALP/pull/51)**: Fix float `FACT_ARR[10]` out-of-bounds read, 65-bit double shift mask, `rd::decode` out-of-bounds access, and float `POSITIVE_INF`. **Status:** Open.
- **[aff3ct/aff3ct#262](https://github.com/aff3ct/aff3ct/pull/262)**: Fix `tools::hard_decide` under `-DMIPP_NO_INTRINSICS` and `-0.0` sign handling. **Status:** Open.
- **[shishir-dey/libpower#35](https://github.com/shishir-dey/libpower/pull/35)**: Fix `ButterworthLPF` and `ButterworthHPF` instability with Direct Form II and frequency pre-warping. **Status:** Open.
- **[hooman650/Pan-Tompkins-FixedPoint#2](https://github.com/hooman650/Pan-Tompkins-FixedPoint/pull/2)**: Fix heart-rate divide-by-zero above 60 bpm, `PeakDtcI` prototype mismatch, and signed left-shift UB. **Status:** Open.
- **[brainflow-dev/brainflow#926](https://github.com/brainflow-dev/brainflow/pull/926)**: Resync rolling-mean Kahan sum on period boundaries to remove permanent silence residual. **Status:** Open.
- **[bemoody/wfdb#43](https://github.com/bemoody/wfdb/pull/43)**: Apply the `-dt2` group-delay shift in the final flush loop of `gqrs`. **Status:** Open.
- **[bemoody/wfdb#44](https://github.com/bemoody/wfdb/pull/44)**: Keep fractions in `fir` until the whole sum is computed, then round once. **Status:** Open (sent 2026-12-23).
- **[bemoody/wfdb#45](https://github.com/bemoody/wfdb/pull/45)**: Stop `mfilt` writing one sample more than its input has. **Status:** Open (sent 2026-12-23).
- **[obspy/obspy#3857](https://github.com/obspy/obspy/pull/3857)**: Apply the `window` argument in `lanczos_interpolation()`. **Status:** Open (sent 2026-12-23).
- **[obspy/obspy#3858](https://github.com/obspy/obspy/pull/3858)**: Set the first output sample in `recstalta()`, which could be uninitialized memory. **Status:** Open (sent 2026-12-23).
- **[sebcrozet/cordic#9](https://github.com/sebcrozet/cordic/pull/9)**: Fix `asin` and `acos` shift overflow on types with many fraction bits. **Status:** Open (sent 2026-12-23).
- **[sebcrozet/cordic#10](https://github.com/sebcrozet/cordic/pull/10)**: Fix `sqrt` hanging on large and negative numbers. **Status:** Open (sent 2026-12-23).
- **[sebcrozet/cordic#11](https://github.com/sebcrozet/cordic/pull/11)**: Fix overflow in `atan` and `atan2`. **Status:** Open (sent 2026-12-23).
- **[tpt-solutions/tpt-biosig#1](https://github.com/tpt-solutions/tpt-biosig/pull/1)**: Keep detecting beats when the `u32` sample counter wraps. **Status:** Open (sent 2026-12-23).
- **[tpt-solutions/tpt-biosig#2](https://github.com/tpt-solutions/tpt-biosig/pull/2)**: Rebuild running sums once per window, so ECG detection recovers after a large artifact. **Status:** Open (sent 2026-12-23).
- **[tpt-solutions/tpt-biosig#3](https://github.com/tpt-solutions/tpt-biosig/pull/3)**: Keep SpO2 accurate on raw ADC counts. **Status:** Open (sent 2026-12-23).
- **[neurabytelabs/silent-ear#5](https://github.com/neurabytelabs/silent-ear/pull/5)**: Honor `DetectorConfig::fatal_limit` and prevent RMS overflow in `FileDataSource`. **Status:** Open.
- **[abdulrahman-1212/Radar-Signal-Processing-Toolkit#2](https://github.com/abdulrahman-1212/Radar-Signal-Processing-Toolkit/pull/2)**: Align `SignalProcessor::fft` sign convention and inverse `1/n` scaling with `fft_radix2`. **Status:** Open.
- **[mborgerding/kissfft#156](https://github.com/mborgerding/kissfft/pull/156)**: Scope CMake compile options privately to the `kissfft` target and add a `KISSFFT_FAST_MATH` option. **Status:** Open.

### Open optimizations (no maintainer reply yet)

- **[kiyo-masui/bitshuffle#197](https://github.com/kiyo-masui/bitshuffle/pull/197)**: Fused single-pass zero-scratch AVX2 bitshuffle and bitunshuffle for 2-, 4-, and 8-byte elements. **Status:** Open.
- **[FutureSDR/FutureSDR#250](https://github.com/FutureSDR/FutureSDR/pull/250)**: Runtime-dispatched AVX2 kernels in `futuredsp` for FIR, decimation, and polyphase resampling. **Status:** Open.
- **[cwida/ALP#52](https://github.com/cwida/ALP/pull/52)**: Bit-exact `ALP_RD` encode/decode and AVX-512 `ALP` encode speedups. **Status:** Open.
- **[pravirkr/dmt#37](https://github.com/pravirkr/dmt/pull/37)**: CPU DDMT 8-bit/float delay-sum and cache-aware FDMT streaming-store optimizations. **Status:** Open.
- **[jgaeddert/liquid-dsp#476](https://github.com/jgaeddert/liquid-dsp/pull/476)**: Portable C99 NCO block mixing and FIR `execute_block` optimizations. **Status:** Open.
- **[kgoba/ft8_lib#61](https://github.com/kgoba/ft8_lib/pull/61)**: Portable C99 Costas sync and LDPC belief-propagation optimizations (2.16x faster full-WAV decode on `20m_busy/test_01.wav`, 19.74 ms to 9.12 ms vs shipped upstream C on AMD Ryzen 9 7900X3D, bit-exact across 69 WAV files). **Status:** Open.
- **[gmmyung/fluxkit#9](https://github.com/gmmyung/fluxkit/pull/9)**: `no_std` FOC math, SVPWM, and `sin`/`cos` reuse across Park and inverse-Park transforms. **Status:** Open.
- **[adamgreig/labrador-ldpc#17](https://github.com/adamgreig/labrador-ldpc/pull/17)**: Bit-exact `no_std` LDPC decoding and byte-slice encoding speedups. **Status:** Open.
- **[llnl/zfp#329](https://github.com/llnl/zfp/pull/329)**: Portable C99 bit-exact 1D/2D/3D bitplane encode and decode speedups. **Status:** Open.
- **[jettify/uf-ahrs#63](https://github.com/jettify/uf-ahrs/pull/63)**: `no_std` single-sample Mahony, Madgwick, and VQF speedups (0 ULP). **Status:** Open.
- **[pcodec/pcodec#441](https://github.com/pcodec/pcodec/pull/441)**: Zero-allocation Conv1 decode/compress (1.84x end-to-end `i32` and 1.83x `f32` Conv1 order-6 65k decompress vs shipped upstream Rust on AMD Ryzen 9 7900X3D, 0 `unsafe`, wire-exact), consecutive delta encode speedups, and a tail-slice panic fix. **Status:** Open.
- **[TinyMPC/TinyMPC#90](https://github.com/TinyMPC/TinyMPC/pull/90)**: Remove hot-loop heap allocations in ADMM solves. **Status:** Open.
- **[mborgerding/kissfft#157](https://github.com/mborgerding/kissfft/pull/157)**: Iterative split-SoA FFT fast path for `N <= 1024` (0 ULP float, 0 LSB Q15). **Status:** Open.
- **[tomopy/tomopy#676](https://github.com/tomopy/tomopy/pull/676)**: Portable C99 `libtomo/recon` CPU reconstruction speedups (0 ULP, zero new dependencies). **Status:** Open.

## Withdrawn by us

- **[bglid/adaptif#356](https://github.com/bglid/adaptif/pull/356)** (optimization): Faster safe-Rust LMS, NLMS, and RLS filters. **Status:** Withdrawn on 2026-12-22. The project asks for an issue and a go-ahead before a PR, and for AI use to be disclosed; we had done neither. We opened [issue #357](https://github.com/bglid/adaptif/issues/357) to ask instead.
- **[obspy/obspy#3855](https://github.com/obspy/obspy/pull/3855)** (optimization): Fewer `pow` calls in `stalta` and `recstalta`, and a faster `X_corr`. **Status:** Withdrawn on 2026-12-22. It gave no speedup against the published ObsPy 1.5.2 Linux packages we checked, which already avoid the `pow` calls, and nothing in ObsPy calls `X_corr` except its test.
- **[jurihock/qdft#14](https://github.com/jurihock/qdft/pull/14)** (optimization): Mirrored delay line and AoSoA-4 recurrence for C++ QDFT and iQDFT. **Status:** Withdrawn on 2026-12-22. The maintainer said the code obfuscation outweighs the practical gain, and we agree.

## Declined or closed

- **[sp-nitech/SPTK#98](https://github.com/sp-nitech/SPTK/pull/98)** (optimization): Declined. Maintainers prioritize simple, readable code close to the textbook algorithms over manual loop blocking and fused FFT stages for modest end-to-end gains.
- **[quiet/libcorrect#52](https://github.com/quiet/libcorrect/pull/52)**, **[#53](https://github.com/quiet/libcorrect/pull/53)**, and **[#54](https://github.com/quiet/libcorrect/pull/54)** (optimizations): Closed. The maintainer is not accepting AI-generated work at this time.
- **[awxkee/libblur#117](https://github.com/awxkee/libblur/issues/117)** and **[#118](https://github.com/awxkee/libblur/issues/118)** (bug report and benchmark issue): Closed without comment.

*(Note: `HEnquist/rubato#155` and `jurihock/qdft#13` were also closed as PRs, with their optimization idea and bug fix carried forward directly by the maintainers as listed in "Merged or adopted" above.)*

## What maintainers taught us

- **Proofs on our Rattle code do not verify upstream patches.** As the `rubato` review pointed out, a proof over a separate Rattle file tells a maintainer nothing about the C, C++, or Rust diff in front of them. Upstream PRs have to stand on their own tests, clarity, and bit-exact checks.
- **Design fit and readability beat raw speed.** Duplicating a generic loop inside a SIMD backend (`rubato#155`), adding dense manual blocking (`SPTK#98`), or obscuring a short C++ kernel (`qdft#14`) creates maintenance debt. When an optimization idea is sound, a small primitive that fits the library's existing layout (`rubato#156`) is far more useful than a large rewrite.
- **x86-64 host numbers miss target-platform realities.** Reviewers caught bugs and constraints our x86-64 Linux setup missed: 16-bit `int` `__builtin_clz` truncation and 4 KB stack frames blowing past 4 KB SRAM on AVR (`libfixmath#64`), Cortex-M pipeline differences for CORDIC (`idsp#66`), Apple clang/arm64 FMA contraction breaking strict 0 ULP claims and LAPACK return codes (`MRTKLIB#817`), and GCC auto-vectorization quirks that inflated an 8-channel interleaved Hilbert baseline we subsequently retracted ([cycfi/q#111](https://github.com/cycfi/q/issues/111)).
- **Small, focused bug fixes land fastest.** Targeted fixes with clear regression tests (`cycfi/q#110`, `qdft#13`) are quick to verify. Large multi-kernel optimization PRs should be discussed in an issue first, split by topic (`libfixmath#66` through `#69`), and reviewed and written by a human before submission.
- **Respect project policies on AI-assisted contributions.** Some maintainers decline AI-generated PRs outright (`libcorrect`), and others rightly ask to speak with a human contributor who has read every line rather than an automated responder (`idsp`).
