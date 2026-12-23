# Downstream Impact: Inventory and Demonstration Plan

This document covers what depends on each of the 55 libraries in [`CONVERSION_TRACKER.md`](CONVERSION_TRACKER.md), and how we plan to show speedups inside those dependents, not only in isolated kernel benchmarks.

The inventory was surveyed on 2026-12-21. Sources were crates.io reverse dependencies, Arch `pacman -Sii`, Debian package indexes, PyPI statistics, GitHub code search, and reading the dependents' source. The full per-library findings are in [`downstream/`](downstream/):

| File | Libraries |
|---|---|
| [`downstream/sdr_fec.md`](downstream/sdr_fec.md) | volk, liquid_dsp, csdr, sdr_rs, futuredsp, pocketsdr, mrtklib, labrador_ldpc, libcorrect, ft8_lib, aff3ct, reed_solomon_simd |
| [`downstream/spectral_math.md`](downstream/spectral_math.md) | kissfft, rustfft, sleef, cmsis_dsp, libfixmath, sptk, savgol_filter, qdft, iir1, adaptif, idsp |
| [`downstream/codecs_resample.md`](downstream/codecs_resample.md) | speexdsp, sonora, rubato, fast_image_resize, osclet, wavelib, openjph, zfp, alp, pcodec, bitshuffle |
| [`downstream/control_robotics.md`](downstream/control_robotics.md) | fusion_ahrs, vqf, uf_ahrs, libfixkalman, betaflight_filters, tinympc, fluxkit, libpower, ruckig, drifters, sfwa_ukf |
| [`downstream/bio_science.md`](downstream/bio_science.md) | pan_tompkins, wfdb_gqrs, brainflow, obspy_signal, scopehal_filters, arrus_das, radar_toolkit, silent_ear, tomopy_libtomo, dmt |

Each entry lists distribution channels, verified dependents with URLs, whether the dependent's hot path calls our kernels, an offline workload, an injection method, license notes, and a feasibility rating.

---

## 1. What the inventory found

### 1.1 The ledger speedups are not yet dependent speedups

Every `FLOW_LEDGER.md` three-way benchmark compares against `gedk-rust-orig`, which is our pure-Rust port of the upstream code. No ledger times the upstream build that dependents actually run. For many libraries those differ a lot:

| Gap | Libraries | Example |
|---|---|---|
| **Upstream ships hand-tuned SIMD; we ported the generic path** | volk, osclet, sonora, speexdsp, pocketsdr, liquid_dsp (SIMD builds) | VOLK's `orig` is the generic protokernel with one `fmaf@PLT` call per element. GNU Radio runs VOLK's AVX/AVX-512 protokernels. The 6–21× VOLK result is against code no dependent runs. Against production expect about 1×, and `dot_32fc_32f` is already 0.63× of our scalar port. |
| **Compiler flags change the C baseline** | csdr (`-O3 -ffast-math`), kissfft (upstream CMake forces `-ffast-math`; Debian adds `-O3`+LTO), betaflight (`-Ofast` SITL, `-Os` H7), obspy_signal | The published ObsPy 1.5.2 Linux packages (GCC 14.2 and 15.3) fold every `pow(x,2)` in `stalta.c` to `x*x`, but our Rust `orig` calls glibc `pow`, and so does GCC 16.2.1 at its default flags. Against the shipped library the `stalta` gain disappears ([obspy#3855](https://github.com/obspy/obspy/pull/3855)). |
| **Production runs on another processor** | scopehal_filters (Vulkan), arrus_das (CUDA), betaflight_filters, libfixkalman, fluxkit, libpower, cmsis_dsp (Arm NEON/Helium), ft8_lib (mostly ARM firmware) | ngscopeclient's FIR, moving average and EMA are GPU shaders. Our CPU kernels replace a path it does not execute. |
| **Batch wins with no batch caller** | fusion_ahrs (`bank8`), fluxkit (`soa8`), iir1 (4-channel bank), uf_ahrs, brainflow (`batch_8x4k`) | No verified dependent runs 8 IMUs in lockstep. Single-stream Fusion is 1.00–1.04×. |
| **Baseline genuinely matches production** | zfp (1D/2D), wavelib, sdr_rs, futuredsp, adaptif, pcodec, rubato (sinc path), fluxkit, qdft, liquid_dsp (Debian's scalar build), cmsis_dsp (x86 generic C) | These ledger ratios should mostly carry over, apart from FFI and call-granularity costs. |

### 1.2 No port exposes the upstream interface

The Rattle `.so` files export our own block-oriented names (`volk_rattle_mul_32fc_x2_opt(a_ptr, a_len, …)`, `obspy_rattle_stalta_sq_opt`, `kf_rattle_opt_fft_f32`, …). The pure-Rust backports use our own crate APIs. None of them matches `volk_32fc_x2_multiply_32fc`, `zfp_compress`, `kiss_fftr`, `stalta(headS*, …)`, `rubato::Async`, or any other upstream entry point. Every dependent-level demo first needs an **adapter**: a C shim with the upstream symbols and soname, or a Rust crate with the upstream public API.

### 1.3 Most libraries have no meaningful dependents

About a third of the catalog has no external users at all (sdr_rs, pan_tompkins, radar_toolkit, silent_ear, libfixkalman, fluxkit, libpower, qdft, adaptif, savgol_filter, labrador_ldpc, mrtklib, dmt, drifters). For these, the honest outlets are upstream pull requests and library-level results, not dependent demos.

### 1.4 Corrections to earlier claims

The previous progress summary named some dependents incorrectly:

- **speexdsp:** PipeWire and FFmpeg are not speexdsp users. PulseAudio, OBS, Mumble, EasyEffects and Asterisk are.
- **csdr:** current OpenWebRX uses jketterl's C++ rewrite of csdr through `pycsdr`, with different FM-demodulator and DC-block algorithms. Only the archived legacy OpenWebRX runs the code we ported.
- **wfdb_gqrs:** wfdb-python, and so the MIMIC tooling, uses its own pure-Python `GQRS` class, not the C `gqrs`.
- **scopehal_filters and arrus_das:** production paths are GPU-only.
- **obspy_signal:** `X_corr` is test-only. `obspy.signal.cross_correlation.correlate` uses SciPy, so the 3.5× `xcorr` result has no dependent.

Ledger fixes found along the way (not yet applied):

- **arrus:** licensed MIT, not Apache-2.0 (fixed 2026-12-22).
- **radar_toolkit:** has no `LICENSE` file; only its README says MIT.
- **sonora:** upstream reports 5.7 µs per 10 ms frame, while our `apm_aec3_ns_200f` measures 42–50 µs per frame for both orig and opt. Reconcile this before citing sonora.
- **Stale ledgers:** cmsis_dsp, rubato, alp, pcodec and speexdsp say Stages 3–6 are pending, although opt bridge symbols or `bench/run.json` results exist.

---

## 2. Per-library summary

**Baseline** compares our `orig` with what dependents run: **match**, **weaker** (production is faster than our `orig`), **other HW** (production runs on GPU or MCU), or **n/a** (no port yet).

### Waves 1–3 (ported)

| Slug | Notable dependents | How consumed | Baseline | Dependent demo path | Feasibility |
|---|---|---|---|---|---|
| kissfft | kaldi-native-fbank (front end of sherpa-onnx, 16.7k★), GStreamer `spectrum`, rnnoise (→ OBS, Mumble, EasyEffects, Telegram), TFLM, Kodi | vendored, FetchContent, distro `.so` | match (algorithm); dependents build with `-ffast-math`/`-O3` | KNF fbank over LibriSpeech with a shimmed kissfft | **High** |
| liquid_dsp | CubicSDR, inspectrum, LuaRadio | distro `.so` | match for Debian (scalar build); weaker for upstream default (AVX-512 dispatch) | LuaRadio benchmark with a swapped `libliquid` | **High** (scalar) / Medium (SIMD) |
| zfp | H5Z-ZFP, ADIOS2, c-blosc2, hdf5plugin, TTK | distro `.so`, vendored | match; 1D/2D only | `libzfp.so.1` drop-in under H5Z-ZFP / ADIOS2 on 2D SDRBench fields | **Medium-High** |
| obspy_signal | REDPy, EQcorrscan (STA/LTA side paths), ObsPy trigger workflows | PyPI/conda; `libsignal` via ctypes | weaker (`pow` folding) | Replace `libsignal`; `coincidence_trigger` over FDSN day files | **High** (after re-baseline) |
| futuredsp | FutureSDR and its examples, fsdr-blocks | crates.io / path | match | FutureSDR `perf/fir`, which has a GNU Radio counterpart | **High** (needs Stage 4–5) |
| rubato | CamillaDSP (1.x), moq-audio (5.1), rusty-chromaprint | crates.io | match (sinc AVX path); FFT path differs | CamillaDSP `resample_file.yml` via `[patch.crates-io]` | Medium-High (needs Stage 4–5, Quadratic kernel) |
| brainflow | OpenBCI GUI, EEG-ExPy | PyPI wheel bundling `libDataHandler.so` | weaker (C++ DSPFilters untimed); GUI calls one channel at a time | Rebuilt `libDataHandler.so` in a Python DataFilter pipeline (synthetic board) | Medium |
| wavelib | BrainFlow, DolphinDB plugin | vendored | match | Through the same BrainFlow `libDataHandler.so` rebuild | Medium |
| tinympc | tinympc-python; Crazyflie/PX4 (12×4 f32 on MCU) | git submodule | weaker (Eigen untimed); dimensions 4×1 only | Rebuilt `tinympc` wheel, cartpole examples | Medium |
| pcodec | Lance, numcodecs/Zarr, Vortex, zarrs | crates.io / PyPI | match; ANS decode not ported | `[patch.crates-io]` in Lance; `pco_cli bench` | Medium |
| uf_ahrs | copper-rs `cu-ahrs` | crates.io | match; per-sample calls vs our batch API | Copper resim, per-task latency | Medium |
| volk | GNU Radio, SDR++, gnss-sdr, gqrx, SatDump, LuaRadio | distro `.so` | **weaker** (generic vs AVX/AVX-512 protokernels) | Add as VOLK protokernels and compare with `volk_profile` first | Medium (expect ~1×) |
| sonora | moq-audio | crates.io | weaker (SSE2/AVX2 upstream) | Reconcile frame-time gap first | Medium-Low |
| csdr | archived OpenWebRX, qtcsdr | source build | weaker (`-ffast-math`) | CLI pipeline over a recorded IQ file | Medium-Low |
| iir1 | DOSBox Staging, MPEG Haptic RS, Syntalos | distro `.so`, vcpkg; hot path inlined from headers | match per channel, but single channel is ~1.0× | Needs the caller restructured into 4-lane banks | Low-Medium |
| cmsis_dsp | `cmsisdsp` Python wheel, Zephyr `native_sim` | vendored, PyPI | match on x86; real users are Arm | Library-level only | Low-Medium |
| alp | none run cwida/ALP (DuckDB, Arrow, Lance, Vortex have their own) | — | FFOR/FALP layout unused in production | Re-target to DuckDB `alp.hpp` (heavy C++ build) | Low-Medium |
| speexdsp | PulseAudio, OBS, Mumble, EasyEffects, Asterisk (vendored) | distro `.so`, vendored | weaker (distro uses SSE + smallft) | `libspeexdsp.so.1` shim after Stages 3–6 | Low (now) |
| fusion_ahrs | RPCS3, HDMapping, GRIL-Calib, ZSWatch, `imufusion` | vendored, PyPI | single stream ~1.0×; `bank8` has no user | Batch post-processing of many IMU logs | Low |
| osclet | bpm-analyzer (tiny) | crates.io | **weaker** (upstream AVX2+FMA) | Re-baseline against osclet's own SIMD | Low |
| pocketsdr | its own apps only | standalone | **weaker** (AVX2 default) | — | Low |
| wfdb_gqrs | WFDB MATLAB toolbox | source | ledger e2e already 0.98× | — | Low |
| betaflight_filters | Betaflight (MCU); partial overlap with INAV/EmuFlight | firmware | other HW | MCU cycle track (section 5) | Low (x86) |
| scopehal_filters | ngscopeclient | submodule | other HW (Vulkan) | — | Low |
| arrus_das | us4us examples | wheel | other HW (CUDA) | — | Low |
| sdr_rs, pan_tompkins, libfixkalman, fluxkit, libpower, adaptif, qdft, radar_toolkit, silent_ear | none of note | — | mostly match | Upstream PRs and library-level results; MCU track for libfixkalman, fluxkit, libpower | Low |

### Wave 4 (not yet ported)

| Slug | Notable dependents | Production path | Port priority for a dependent demo |
|---|---|---|---|
| ruckig | MoveIt 2 (Servo, smoothing), franky, tesseract, CoppeliaSim; PyPI ~440k/month | scalar f64 on x86/ARM64 robot PCs | **High.** Worst-case `update()` latency at 1 kHz is a compelling metric, and `benchmark_target.cpp` is ready. |
| tomopy_libtomo | tomopy-cli, Tomviz, HTTomo, Savu | scalar C; `.so` loaded through ctypes `find_library` | **High.** SIRT/MLEM ray tracing is long-running CPU C; a synthetic Shepp-Logan phantom needs no dataset. |
| reed_solomon_simd | rustfs (37k★), Walrus, espresso-network | hand-written AVX2 engine; no AVX-512/GFNI | Medium-High. Only an AVX-512/GFNI engine can win; dependents have criterion benches and swap with `[patch.crates-io]`. |
| libcorrect | libcimbar, SatDump (Reed-Solomon), goestools, SDR++ | scalar RS | Medium. SatDump RS needs a public recording. |
| ft8_lib | KiwiSDR, rtlsdr-ft8d, AetherSDR; Mayhem and others on ARM | scalar `-O3` | Medium-Low. `decode_ft8` over the 27 bundled test WAVs. |
| sptk | pysptk → ESPnet, NNSVS, ParallelWaveGAN | **SPTK3** C (not the SPTK4 we cloned) | Low-Medium. Retarget to SPTK3 first. |
| rustfft, sleef, fast_image_resize, openjph, aff3ct, bitshuffle | large ecosystems (CamillaDSP, PyTorch, vLLM, OpenEXR, hdf5plugin, …) | already hand-tuned SIMD | Low. Pursue only with a concrete AVX-512 idea that beats their own kernels. |
| idsp, libfixmath, sfwa_ukf, drifters, dmt, mrtklib, labrador_ldpc, savgol_filter | MCU or few users | — | Low for dependents; drifters and sfwa_ukf have good library-level harnesses. |

---

## 3. Demonstration method

Every dependent demo passes four gates in order. A library that fails a gate stops there, and the failure is recorded as a result.

### Gate R: Re-baseline against what ships

Add a fourth column, `upstream-as-shipped`, to each `dsp_flow/<slug>/bench/run_3way.py`:

- **Which build:** compile the upstream with **its own default build flags**, or use the distro `.so` where dependents link one. Examples: VOLK's dispatcher with a `volk_profile`-tuned config, kissfft with upstream CMake's `-ffast-math`, liquid-dsp both scalar (as Debian builds it) and with SIMD on.
- **How to call it:** from the same harness, on the same seeded inputs, pinned to the same core (`taskset -c 0`), interleaved with the other three arms.
- **What to report:** `rattle-opt / upstream-as-shipped` and `backport / upstream-as-shipped` next to the existing ratios.

This gate costs little, because the oracles already compile the upstream, and it makes every later number defensible. If a library comes out at or below 1.0× here, it gets no dependent demo. Its value is then verification (0 axioms, bugs found), and the docs say so.

### Gate A: Adapter with the upstream interface

Pick the cheapest injection the inventory found for that dependent:

| Injection | Used for | Notes |
|---|---|---|
| Drop-in `.so` with the same soname via `LD_LIBRARY_PATH` | zfp, liquid_dsp, speexdsp, rnnoise, tomopy | Rebuild the upstream with hot function bodies forwarding to our kernels; all other exports stay unchanged. |
| File replacement of a ctypes-loaded library | obspy_signal (`obspy/lib/libsignal*.so`), brainflow (`brainflow/lib/libDataHandler.so`) | LD_PRELOAD does **not** work for ctypes handles. |
| VOLK protokernel plus `volk_config` | volk | No change to GNU Radio or SDR++; `volk_profile` arbitrates. |
| `LD_PRELOAD` of exported wrappers | GStreamer `gst_fft_f32_*` | Only where the inner symbols are hidden but an outer API is exported. |
| `[patch.crates-io]` with a patched upstream clone | futuredsp, rubato, pcodec, uf_ahrs, reed_solomon_simd | Patch the upstream's inner loop to call the backport. Do not swap in our gedk crate, which has a different API. |
| Vendored-file replacement and rebuild | kaldi-native-fbank (kissfft), BrainFlow (wavelib), tinympc-python | KNF's CMake already accepts a local kissfft source. |

Adapter rules:

1. **Runtime CPU dispatch.** Our kernels assume AVX2. Distro binaries target baseline x86-64, so every shim needs a scalar fallback chosen through `is_x86_feature_detected!` or `__builtin_cpu_supports`.
2. **Whole calls, not per-sample FFI.** The ledgers already show per-call FFI erasing small-kernel wins (tinympc per-iteration FFI gave 0.89×). Shims forward whole blocks, frames or solves.
3. **Parity through the upstream's own tests.** Run the upstream's own test suite against the adapter: liquid `xautotest`, zfp `testzfp`, ObsPy `obspy.signal` tests, kissfft `test/`, and so on. Then run the dependent's tests. The ledgers' 0-ULP contract is against a `-fno-fast-math` oracle. Against `-ffast-math` production builds the right contract is "dependent tests pass, and the output differs by at most a stated tolerance". Report the measured maximum difference.
4. **The Rattle and backport arms each get their own adapter build,** so both are reported.

### Gate P: Profile and predict

Run the dependent's workload unmodified under `perf record -g`:

- Measure `f`, the share of cycles spent in the symbols we replace.
- Take `s`, the Gate R kernel speedup against upstream-as-shipped.
- Write the Amdahl prediction `1 / ((1 - f) + f / s)` into the demo README **before** measuring.
- Proceed if the predicted gain is at least 1.10×, or if the dependent cares about tail latency (ruckig, uf_ahrs and MoveIt Servo-style loops), where p99 per-call latency is the metric instead.

Writing the prediction down before measuring keeps the demos honest, and it explains the gap whenever a 5× kernel becomes a 1.2× application.

### Gate M: Measure A/B in the dependent

- **Same dependent binary,** with only the library swapped; capture `ldd` / `cargo tree` to prove which copy loaded.
- **Run order:** interleave A and B (ABAB…) on a pinned core with fixed CPU frequency, at least 15 rounds, and report median and 95% CI.
- **Counters:** `perf stat -e cycles,instructions,…`, to show where the time went.
- **Correctness:** the dependent's test suite passes on B, and an output diff against A is within tolerance.
- **Metric:** the dependent's own figure of merit (MB/s compressed, MS/s through a flowgraph, fbank frames/s, solves/s, trigger-run wall time, p99 `update()` latency), not ours.
- **Prediction check:** compare against the Gate P prediction and explain any gap.

### Layout

Each demo lives in `dsp_flow/<slug>/downstream/<dependent>/`:

```
fetch        # pinned dependent commit + dataset download with SHA-256
build        # builds A (stock) and B (adapter) variants
run          # Gate M A/B harness; writes results.json
README.md    # injection, Gate P prediction, results table, caveats
```

`docs/dsp/CONVERSION_TRACKER.md` gains a "Dependent demo" column linking each README.

---

## 4. Execution order

**Phase 0: re-baseline everything (all 27 done libraries).**
This is mechanical and parallel. Close the ledger fixes in section 1.4 at the same time. The output is a revised headline table where each speedup is stated against upstream-as-shipped.

**Phase 1: first three dependent demos.** These are picked because the baseline matches production, the swap is clean, and the workload runs offline:

1. **zfp → H5Z-ZFP and ADIOS2** on 2D SDRBench fields (CESM-ATM). Swap `libzfp.so.1`. Metric: compress and decompress MB/s, and `h5repack` wall time.
2. **liquid_dsp → LuaRadio** benchmark (`LUARADIO_DISABLE_VOLK=1 LUARADIO_DISABLE_FFTW3F=1`). Swap `libliquid`. Report two baselines: the Debian-style scalar build and the SIMD build. Metric: MS/s per block.
3. **kissfft → kaldi-native-fbank** on LibriSpeech `test-clean` (512-point real FFT, our best case). Report KNF fbank throughput, and separately sherpa-onnx real-time factor, which will show a small effect because neural-network inference dominates there.

**Phase 2: next wave.**

- **obspy_signal → ObsPy `coincidence_trigger` and REDPy** (after Gate R; drop the `X_corr` claim).
- **brainflow + wavelib → BrainFlow Python pipeline** (one `libDataHandler.so` covers both).
- **futuredsp → FutureSDR `perf/fir`** (after Stages 4–5; also compare against a `-Ctarget-cpu=native` build).
- **rubato → CamillaDSP** (after Stages 4–5 and a Quadratic kernel).
- **tinympc → tinympc-python cartpole.**
- **volk:** protokernel head-to-head only. Go on to GNU Radio `benchmark_filters.py` or gnss-sdr acquisition only if a protokernel wins in `volk_profile`.

**Phase 3: steer Wave 4 toward dependents.**
Reorder Wave 4 so the next ports are the ones with real downstream stories:

1. ruckig
2. tomopy_libtomo
3. reed_solomon_simd (AVX-512/GFNI engine)
4. zfp 3D blocks, which most scientific users need
5. VQF Stages 3–6, using the BROAD dataset through the sfwa/ukf attitude benchmark

Deprioritize Wave 4 libraries that are already hand-tuned SIMD and have no concrete AVX-512 idea.

**Phase 4: upstream.**

- **Pure-Rust backports as PRs:** futuredsp, rubato, pcodec, sdr_rs, adaptif, uf_ahrs.
- **C translations of backports:** zfp, wavelib, liquid-dsp `dotprod`.
- **Bug reports:**
  - libpower: Butterworth poles outside the unit circle.
  - ALP: out-of-bounds reads at `rd.hpp:166` and `constants.hpp:63`.
  - pan_tompkins: the signature mismatch, the negative shift and the divide-by-zero.
  - floating-point moving averages that drift (betaflight, brainflow).
  - qdft: the silence residual.

A merged upstream change is itself a dependent-level result: every dependent picks it up without an adapter.

---

## 5. Microcontroller track (separate)

Betaflight, libfixkalman, fluxkit, libpower, the Fusion/ZSWatch and VQF/SlimeVR firmware, TinyMPC on Crazyflie, and cu-ahrs flight control all run on Cortex-M, ESP32 or Xtensa. x86 AVX2 results do not transfer there. Rattle currently targets `x86_64-linux` only, so this track applies to the **pure-Rust Bucket-A backports** compiled for `thumbv7em-none-eabihf` (and to the proofs, which still hold for the algorithm). The metric is cycles or instructions per control step under QEMU or Renode. drifters' `cargo xtask measure` is a working template for exact QEMU instruction counts. Report the result as loop headroom: for example, the share of the 8 kHz gyro-loop budget the Betaflight filters use, before and after the change. Keep this separate from the x86 demos so the two kinds of claim are never mixed.

---

## 6. What we will claim, and what we won't

- **Claim:** a dependent-level speedup only with a Gate M result: same dependent binary, the dependent's own metric, the dependent's tests passing, and the baseline being the library build that dependent normally uses.
- **Claim:** verification results (0 axioms, rejected planted bugs, upstream bugs found) independently of speed. These hold even where Gate R comes out at or below 1.0×.
- **Do not claim** a ledger ratio as the speedup "for" a dependent. Do not list a project as a beneficiary unless its hot path is shown to call the swapped symbol. Do not attribute a Python-to-native gain (for example against wfdb-python's pure-Python `GQRS`) to our optimization.
