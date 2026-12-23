# Downstream dependents: spectral and general-math kernels

Group: kissfft, rustfft, sleef, cmsis_dsp, libfixmath, sptk, savgol_filter, qdft, iir1, adaptif, idsp.
Researched 2026-12-21. Sources: the local upstream clones in `dsp_flow/<slug>/upstream`, the GitHub contents and code-search APIs, crates.io reverse-dependencies, the Debian sid amd64 `Packages` index (scanned for reverse Depends), Arch `pacman -Sii`, and pypistats.
Star counts come from the GitHub API on that date. Anything not checked against source is marked **unverified**.

## Cross-cutting caveats (read first)

1. **The "orig" baseline is never the C binary that dependents run.** Every ledger's `gedk-rust-orig` is a pure-Rust port compiled with `opt-level = 3` and no `target-cpu`. Two examples:
   - The kissfft oracle C (`oracle/gen_oracle.c`) is built with `gcc -O2 -fno-fast-math` and is never timed.
   - The upstream CMake build of kissfft always adds `-ffast-math -fomit-frame-pointer` (`CMakeLists.txt:99`). Debian adds `-O3` and LTO on top (`debian/rules`).

   Ledger speedups are therefore Rust-port vs Rust-port. A dependent demo has to re-baseline against the dependent's real C build. Expect smaller ratios.
2. **The 0-ULP contract does not carry over to production builds.** Distro and CMake builds of kissfft use `-ffast-math`, so they are not bit-exact with our `-fno-fast-math` oracle. Opus/rnnoise use a modified kissfft, so bit-exactness against them is also not guaranteed.
3. **The Rattle opt kernels use AVX2 (ymm).** Distro binaries target baseline x86-64. Any drop-in needs runtime CPU dispatch with a scalar fallback.
4. **No port exposes an upstream ABI.** The exports are our own, for example `kf_rattle_opt_fft_f32`, `cmsis_dsp_rattle_fir_f32_opt`, `iir1_opt_df2_cascade2_block`, `qdft_opt_windowed_block_f64` and `adaptif_opt_rls_adapt_f64`. Their signatures take Rust slices plus precomputed plan arrays (perm, stage twiddles). The plans are built in Rust (`dsp_flow/kissfft/gedk_app/src/plan_opt.rs`). Every injection therefore needs a shim layer:
   - a Rust `cdylib`/`staticlib` re-exporting the upstream C names (`kiss_fft_alloc`, `kiss_fftr`, `arm_fir_f32`, ...), or
   - a patched source file inside the dependent.
5. **The kissfft fast path has size limits.** It is limited to `nfft <= 1024` (`MAX_STACK_N`) and radices `<= 64` (`MAX_GENERIC_P`); larger sizes fall back.
6. **Port data types are narrower than upstream.**
   - kissfft: f32 (complex, real, 2D) and q15 complex only. There is no f64, no int32, and no q15 real-FFT pack/unpack.
   - cmsis_dsp: the `FLOW_LEDGER.md` still says Stages 3–6 are "pending", but `bench/run.json` holds a full 3-way result. The ledger is stale.

---

### kissfft

- **Distribution channels:**
  - **Heavily vendored** (copied `kiss_fft.c`/`kiss_fftr.c`, often renamed). Some forks are modified, for example the Opus/rnnoise variant with `opus_fft_c`/`rnn_fft_c`.
  - **Distro shared library**: Debian `libkissfft-float131`, a float build at `-O3` plus upstream `-ffast-math` and LTO. Arch `extra/kissfft` 131.2.0 links `libgomp`, so it is probably an OpenMP build (**unverified**; the PKGBUILD fetch was blocked).
  - **CMake FetchContent** (kaldi-native-fbank).
  - **Production hot path of upstream**: scalar C `kf_work` with `kf_bfly2/3/4/5/generic` (recursive), and `kiss_fftr` = N/2 complex FFT + twiddle unpack.
    - `USE_SIMD` (`kiss_fft_scalar=__m128`, which runs 4 independent FFTs in lockstep) exists, but no dependent found uses it.
    - The OpenMP variant parallelises only the top stage.
    - So, unusually, **our ported kernels do match the production algorithm** of the float/int16 dependents; only the compiler flags differ (see caveat 1).
- **Main dependents:**
  1. **kaldi-native-fbank**: https://github.com/csukuangfj/kaldi-native-fbank (157★, Apache-2.0). It is the feature front-end of **sherpa-onnx**, https://github.com/k2-fsa/sherpa-onnx (16.7k★), which pins KNF v1.24.0 in `cmake/kaldi-native-fbank.cmake`.
     - Consumption: `cmake/kissfft.cmake` FetchContent of upstream mborgerding commit `febd4cae…`, `KISSFFT_STATIC=ON`, default float datatype (so upstream `-ffast-math`). All symbols are renamed with a `knf_` prefix.
     - Call sites: `csrc/rfft.cc` calls `kiss_fftr_alloc` / `kiss_fftr` / `kiss_fftri`. Fbank defaults to 25 ms frames with `round_to_power_of_two=true`, so 16 kHz gives a **512-point real FFT** (256 complex, pow2). The Whisper feature path in `whisper-feature.cc` (n_fft 400, mixed radix) is likely to use it too (**unverified**).
  2. **GStreamer `libgstfft-1.0`**: https://gitlab.freedesktop.org/gstreamer/gstreamer, mirror https://github.com/GStreamer/gstreamer (3.4k★).
     - Consumption: a vendored old kissfft (©2003-2010) copied 4×: `kiss_fft_{s16,s32,f32,f64}.c` plus `kiss_fftr_*`. `kiss_fft_f32_scalar = float`. Built with default meson flags (`-O2`, no fast-math) and the kiss symbols are hidden.
     - Library: `libgstfft-1.0.so` (local Arch: `gst-plugins-base-libs` 1.28.9).
     - Consumers: the `spectrum` element (gst-plugins-good) calls `gst_fft_f32_new(nfft)`, `gst_fft_f32_window(HAMMING)` and `gst_fft_f32_fft` → `kiss_fftr_f32`, with `nfft = 2*bands-2`. Audio visualisers (`spectrascope`, `synaescope` in -bad) are believed to use `gst_fft_s16` (**unverified**).
     - Through `libgstreamer-plugins-base1.0-0`, 135 Debian packages depend on the library, but only those using `spectrum` or the visualisers exercise the FFT.
  3. **rnnoise**: https://github.com/xiph/rnnoise (6.0k★, BSD-3).
     - Consumption: a vendored **Opus-modified** kissfft (`src/kiss_fft.c`, symbols `rnn_fft_c`, `rnn_fft_impl`, static precomputed state `rnn_kfft`). Float, scalar C (no x86 FFT SIMD; x86 RTCD covers only the NN, `nnet_sse4_1.c` / `nnet_avx2.c`).
     - Hot path: `forward_transform` runs a **960-point complex FFT** on real input (mixed radix, 960 = 4·4·4·3·5) twice per 10 ms frame (signal and pitch-delayed signal). `inverse_transform` runs it once.
     - Distro: Arch `extra/rnnoise` 0.2. `pacman -Sii` lists **easyeffects, mumble, obs-studio, telegram-desktop** as Required By, all linking `librnnoise.so` dynamically. Vendored copies also live in https://github.com/werman/noise-suppression-for-voice (7.0k★) and in OBS `plugins/obs-filters/rnnoise` (81k★).
     - The same FFT code family is in **Opus** (`celt/kiss_fft.c`, https://github.com/xiph/opus, 3.4k★; x86 has no FFT SIMD, only pitch/vq/lpc).
  4. **Distro `libkissfft-float` consumers** (Debian sid reverse Depends): `kodi-bin` plus `kodi-visualization-pictureit` / `-shadertoy`, `ovito`, `signal-estimator`, `sonic-pi`.
     - Arch Required By: `opentoonz`, `tauon-music-box`.
     - Kodi's `xbmc/utils/rfft.h` includes `kissfft/kiss_fftr.h` and holds a `kiss_fftr_cfg` (stereo RFFT for visualisation; per sources.debian.org; call frequency **unverified**).
     - Tauon vendors `src/phazor/kissfft` and calls `kiss_fftr_alloc(2048)` for its visualiser (`src/phazor/phazor.c:6554`).
     - OpenToonz vendors `thirdparty/kiss_fft`; Arch links the system library.
     - ovito, sonic-pi and signal-estimator call sites are **unverified**.
  5. **TensorFlow Lite Micro**:
     - Repos: https://github.com/tensorflow/tflite-micro (3.2k★). The TF microfrontend lives in https://github.com/tensorflow/tensorflow `tensorflow/lite/experimental/microfrontend/lib/fft.cc`.
     - Consumption: vendored `third_party/kissfft`. The microfrontend compiles it with `#define FIXED_POINT 16` and calls `kiss_fftr` (int16, 512-pt for a 30 ms/16 kHz window).
     - The TFLM `signal/src/kiss_fft_wrappers/kiss_fft_{int16,int32,float}.cc` wrappers rename symbols to `tflm_kiss_fft_*_fixed16`, etc.
  6. **Edge Impulse SDK**: https://github.com/edgeimpulse/inferencing-sdk-cpp (108★; its SDK is in thousands of exported projects).
     - Consumption: vendored `dsp/kissfft/kiss_fft.cpp`. On x86 Linux `EIDSP_USE_CMSIS_DSP=0` (`dsp/config.hpp`), so `numpy.hpp:1793` uses float `kiss_fftr`. On Cortex-M it uses CMSIS-DSP instead.
  - *Double-precision users (type mismatch):* qm-dsp, https://github.com/c4dm/qm-dsp (71★), is vendored in **Mixxx**, https://github.com/mixxxdj/mixxx (7.6k★). Mixxx's `CMakeLists.txt:4968` sets `kiss_fft_scalar=double`; qm-dsp's own linux Makefile uses `-O3 -msse2`. Rubber Band (https://github.com/breakfastquay/rubberband) ships kissfft only as an opt-in `-Dfft=kissfft`; its default is its built-in FFT. SpeexDSP vendors kissfft, but float builds default to `smallft` (`configure.ac:145`), so distro SpeexDSP does not run it. Kdenlive (`src/lib/external/kiss_fft`, 6.4k★) and PlotJuggler (6.4k★) vendor copies too; their call sites are **unverified**.
- **Do dependents call the ported kernels?**
  - **Yes:**
    - KNF uses `kiss_fftr` f32 at N=512. That maps to `kf_rattle_opt_fftr_forward` / `fast_fftr_forward` and matches the `real_256_fwd_inv` row (2.63× Rattle, 1.72× backport).
    - GStreamer `kiss_fftr_f32` maps to the same kernels. Size depends on `bands`: the default `bands=128` gives nfft=254 = 2·127, i.e. the **generic radix-127 path**, where our gain is smallest (`cpx_generic_210`: 1.12×). Use `bands=513` (nfft 1024) to reach the pow2 fast path. `bands>513` exceeds `MAX_STACK_N` and falls back.
    - rnnoise `rnn_fft_c` (960 complex) matches the `bfly2/3/4/5` mixed-radix kernels (`cpx_mixed_360`: 1.54×). Its butterfly code is the Opus rewrite, though, not upstream `kf_work`, so parity must be re-established. It could also be changed to a real FFT, which would be a code change in the dependent.
  - **Partly:** TFLM int16 `kiss_fftr` needs the q15 complex kernel (ported, `q15_pow2_256` 3.35×) **plus** q15 real unpack (not ported).
  - **No:** Mixxx and qm-dsp (double).
- **Offline x86_64 end-to-end workloads:**
  - KNF:
    - `pip install kaldi-native-fbank` or a CMake build. Its gtest suite includes `test-online-fbank.cc`, `test-rfft.cc`.
    - Script `knf.OnlineFbank(opts).accept_waveform(...)` over a long WAV.
    - Datasets: LibriSpeech `test-clean` (OpenSLR SLR12) or Mozilla Common Voice.
    - For a full app run, use sherpa-onnx's offline CLI (`sherpa-onnx-offline`) with a public zipformer/paraformer model.
  - GStreamer: `gst-launch-1.0 filesrc location=x.wav ! wavparse ! audioconvert ! audio/x-raw,format=F32LE ! spectrum bands=513 interval=1000000 post-messages=false ! fakesink sync=false`, timed with `time` or `perf stat`. Needs `pacman -S gst-plugins-good` (`spectrum` is not installed locally).
  - rnnoise: `examples/rnnoise_demo in.raw out.raw` (48 kHz s16 mono raw). Data: any long speech plus noise, e.g. DNS Challenge or VCTK/DEMAND.
  - TFLM: `make -f tensorflow/lite/micro/tools/make/Makefile test_micro_speech_test` or the signal-library kernel tests.
  - Edge Impulse: the standalone-inferencing Linux example needs an exported project.
- **Injection method:**
  - **KNF**: `cmake/kissfft.cmake` already accepts a local archive path. Point it at a kissfft tree whose `kiss_fftr` / `kiss_fft` bodies forward to a Rust staticlib (`plan_opt::fast_fftr_forward`, or the Rattle `.so`) through a C ABI shim. Rebuild KNF only; the `knf_` renames keep it isolated.
  - **GStreamer**: an `LD_PRELOAD` shim overriding the **exported** `gst_fft_f32_new` / `_fft` / `_inverse_fft` / `_free` (the `kiss_*` symbols are hidden, so they cannot be interposed). Alternatively, rebuild `libgstfft` with a patched `kiss_fftr_f32.c`.
  - **rnnoise**: replace `src/kiss_fft.c` (keep the `rnn_fft_*` names) and rebuild `librnnoise.so.0`. `LD_LIBRARY_PATH` then serves every dynamic consumer (OBS, Mumble, EasyEffects).
  - **Debian/Arch system lib**: an ABI-compatible `libkissfft-float.so.131` exporting `kiss_fft_alloc` / `kiss_fft` / `kiss_fft_stride` / `kiss_fftr_alloc` / `kiss_fftr` / `kiss_fftri` / `kiss_fft_free`. The shim must honour the caller-provided `mem` / `lenmem` contract; `kiss_fft_state` is opaque in the public header, so this is feasible.
  - **Current port state**: exposes only the `kf_rattle_*` slice-plus-plan API, so a shim is required in every case.
- **License:** kissfft is BSD-3-Clause (with an Unlicense alternative in `LICENSES/`), so patched copies can be redistributed with the notice. Dependents:
  - KNF and sherpa-onnx: Apache-2.0.
  - GStreamer: LGPL-2.1+. A modified `libgstfft` must ship source for LGPL parts; the shim .so can keep any licence if it is a separate preload.
  - rnnoise: BSD-3.
  - OBS and Mumble: GPL. Fine for a local demo; redistributing a modified OBS needs GPL source.
  - TFLM: Apache-2.0.
  - Edge Impulse SDK: mixed (Apache-2.0 plus BSD-3-Clause-Clear parts; **unverified** per file).
- **Feasibility:**
  - **High for kaldi-native-fbank.** Exact kernel match (f32 real 512 pow2), single-file injection, free datasets. The FFT is a large share of *fbank extraction* (needs profiling). It is a small share of full sherpa-onnx ASR, where NN inference dominates (unknown, needs profiling).
  - **High-Medium for GStreamer `spectrum`.** Clean preload point, headless CLI. The FFT share is plausibly large because the pipeline does little else, but the per-bin `log10` dB conversion competes (unknown, needs profiling). Default `bands` hits the generic path.
  - **Medium for rnnoise.** Most important real consumers, but a modified FFT variant. NN and pitch analysis likely dominate (unknown, needs profiling).
  - **Low-Medium for TFLM.** q15 real unpack missing; inference dominates.
  - **Low for Mixxx/qm-dsp.** Needs an f64 port.

### rustfft

- **Distribution channels:** crates.io (`rustfft` 6.4.1; 44.2M all-time downloads, 15.2M recent). 697 reverse deps.
  - **Production hot path**: `FftPlanner` runtime-detects `avx` + `fma` (`src/avx/*`, `is_x86_feature_detected!`) and uses hand-written AVX butterflies and mixed-radix/Bluestein/Rader. SSE4.1 is the fallback, and NEON/WASM paths exist.
  - Dependents therefore already run SIMD code. There is no ledger or port.
- **Main dependents (crates.io API, by version downloads):**
  - `realfft`, https://github.com/HEnquist/realfft (24.5M downloads). Real-to-complex wrapper over rustfft.
  - `rustdct` (8.7M).
  - **CamillaDSP**, https://github.com/HEnquist/camilladsp (1.2k★). Uses `realfft` 3.4 for FFT convolution; has a `fftconv_kernels` bench.
  - **rubato**, https://github.com/HEnquist/rubato (386★). The default `fft_resampler` feature uses realfft.
  - **DeepFilterNet** `libDF`, https://github.com/Rikorose/DeepFilterNet (5.3k★). Uses rustfft and realfft for STFT.
  - **Symphonia**, https://github.com/pdeljanov/Symphonia (3.5k★). rustfft is only an *optional* `opt-simd-*` dependency in `symphonia-core`.
  - Also `rusty-chromaprint` and `kaldi-native-fbank` (Rust crate; 33k downloads).
- **Do dependents call ported kernels?** No. Nothing from rustfft is ported. The nearest thing is our kissfft f32 opt kernel, which has a different API and is unlikely to beat rustfft's AVX planner (never measured).
- **Workloads:**
  - rustfft `benches/bench_rustfft.rs` (nightly `#[bench]`) and `bench_compare_scalar_sse_avx.rs`.
  - CamillaDSP `cargo bench --bench fftconv_kernels`.
  - rubato criterion benches.
- **Injection:** `[patch.crates-io] rustfft = { path = ... }` with a fork whose planner routes chosen sizes to our kernels while keeping the `Fft` trait.
- **License:** MIT OR Apache-2.0 (rustfft). CamillaDSP is GPL-3.0; rubato is MIT.
- **Feasibility: Low.** The production path is already tuned AVX/FMA; we have no rustfft-specific port, and the baseline we would beat is not scalar. Worth porting only if a targeted kernel (e.g. AVX-512 radix-4 butterflies) measurably beats rustfft's own. Kernel share in CamillaDSP convolution is probably large (unknown, needs profiling).

### sleef

- **Distribution channels:**
  - **Git submodule / vendored static**: PyTorch `third_party/sleef`; SSRC `submodules/sleef`.
  - **Distro shared library**: Debian `libsleef3`, built with `BUILD_DFT=OFF` using clang.
  - Pure-Rust re-implementations on crates.io (`sleef` 0.3.3, 49k downloads; the bindings crate `sleef-sys` 27k) are **not** the C library.
  - **Production hot path**: explicitly vectorised per-ISA variants (`Sleef_expf8_u10` for AVX2, `Sleef_*f16_u10` for AVX-512), chosen at compile time by the caller or through the `Sleef_*` dispatcher. It is SIMD by construction.
- **Main dependents:**
  - **PyTorch**, https://github.com/pytorch/pytorch (106k★).
    - Consumption: `.gitmodules` submodule, statically linked into `libtorch_cpu` (Debian `python3-torch` / `libtorch2.14` link `libsleef3` dynamically).
    - Kernels: `aten/src/ATen/cpu/vec/vec256/vec256_float.h` calls `Sleef_expf8_u10`, `logf8_u10`, `tanhf8_u10`, `erfcf8_u15`, `sinf8_u35`, `cosf8_u35`, `powf8_u10`, `expm1f8_u10`, `log1pf8_u10`, `lgammaf8_u10`, etc.
  - **vLLM**, https://github.com/vllm-project/vllm (99k★). The CPU backend `csrc/cpu/cpu_types_x86.hpp` calls `Sleef_tanhf16_u10`, `Sleef_erff16_u10`, `Sleef_expf8_u10` (GELU, softmax).
  - **heyoka**, https://github.com/bluescarni/heyoka (256★). LLVM-JIT ODE integrator that maps vector math to SLEEF wrappers.
  - **SSRC**, https://github.com/shibatch/SSRC (199★). Sample-rate converter by the SLEEF author; uses SleefDFT. It is a CLI over WAV.
  - **Rubber Band**: optional `-Dfft=sleef` (sleefdft).
  - **Fastor**: optional `sleef_backend_u10.h`.
- **Do dependents call ported kernels?** No. Nothing is ported. Candidates worth porting are `expf8_u10`, `erff8_u10` / `erfcf8_u15`, `tanhf8_u10`, `logf8_u10`, because GELU, SiLU and softmax in torch/vLLM use them.
- **Workloads:**
  - SLEEF's own `libm-tester`.
  - PyTorch microbench: `torch.exp` / `torch.nn.functional.gelu` on large CPU tensors (`torch.utils.benchmark`).
  - SSRC CLI converting a WAV (needs sleefdft, not libm).
- **Injection:** for Debian-style dynamic torch, an `LD_LIBRARY_PATH` drop-in `libsleef.so.3` re-exporting the same `Sleef_*` symbols. Pip and conda torch link statically, so they need a source rebuild with a patched submodule.
- **License:** SLEEF is BSL-1.0, very permissive. PyTorch is BSD-3; vLLM is Apache-2.0.
- **Feasibility: Low.** The baseline is already tuned SIMD with tight ULP bounds, so a win must come from beating SLEEF's own AVX2/AVX-512 code. Elementwise math is a small share of LLM or CNN runtime (unknown, needs profiling).

### cmsis_dsp

- **Distribution channels:**
  - Vendored source in MCU SDKs: Zephyr module, Arduino, STM32Cube, Nuvoton BSP, AliOS, and many firmware repos.
  - CMSIS-Pack (`ARM.CMSIS-DSP.pdsc`), vcpkg configs.
  - **PyPI wheel `cmsisdsp`** (about 1.6k downloads/month): a Python C extension. On Linux x86 `setup.py` sets only `-DCMSISDSP` (no NEON; compiler flags come from Python's sysconfig, typically `-O3` or `-O2`).
  - Rust bindings crate `cmsis-dsp` (17.9k downloads, 0 reverse deps; embedded).
  - **Production hot path**: on the real targets (Cortex-M, Cortex-A) the code uses `ARM_MATH_DSP` / MVE / Helium / NEON intrinsics. **On x86 it uses the generic C path** (loop-unrolled scalar). Our x86 port's baseline therefore matches *only* x86 dependents, and those are few.
- **Main dependents:**
  - **cmsisdsp Python package** (the same repo, `PythonWrapper/`). It is used by https://github.com/ARM-software/CMSIS-Stream examples (`Examples/example8/sched.py`, ~**unverified** stars) and by MFCC/KWS teaching material, e.g. https://github.com/EmbeddedML/Embedded-Machine-Learning-with-Microcontrollers-Applications-on-STM32-Development-Boards `mfcc_func.py`.
  - **Zephyr RTOS**, https://github.com/zephyrproject-rtos/zephyr (stars not fetched). CMSIS-DSP is a west module. Tests under `tests/lib/cmsis_dsp` can run on `native_sim` (x86) with the generic C path (**unverified** for current tree layout).
  - **Edge Impulse SDK** vendors CMSIS-DSP but uses it only on Arm (`EIDSP_USE_CMSIS_DSP`); on x86 it uses kissfft (see above).
- **Do dependents call ported kernels?** The Python wrapper exposes `arm_fir_f32`, `arm_fir_q15`, `arm_biquad_cascade_df2T_f32`, `arm_rfft_fast_f32`, `arm_cfft_f32`, `arm_lms_norm_f32`, `arm_pid_f32`, Clarke/Park. These are 1:1 with the ported set. Bench results from `bench/run.json` (backport):
  - `fir_f32` 4.10×
  - `fir_q15` 3.84×
  - `biquad_df2t` 1.93×
  - `rfft_fast` about 1.18×
  - `cfft_f32`, `cfft_q15`, `pid`: about 1.0×
  - `lms_norm` 1.20×
- **Workloads:** upstream `PythonWrapper/examples/testmfcc.py` and `testdsp*.py`; Zephyr `twister -p native_sim -T tests/lib/cmsis_dsp`; the CMSIS-DSP `Testing/` framework (heavy).
- **Injection:** rebuild the Python extension (`pip install .`) with patched `Source/FilteringFunctions/arm_fir_f32.c` etc. forwarding to a staticlib. Or provide a static `libCMSISDSP.a` with the same `arm_*` symbols (signatures take `arm_fir_instance_f32*`; the shim must map the instance struct).
- **License:** Apache-2.0 (patch notice required).
- **Feasibility: Low-Medium.** The baseline does match x86 production (generic C), and FIR gains are big. But there is no meaningful x86 *application* dependent: the real dependents run on Arm with Helium/NEON paths our AVX2 port does not touch. A Python `cmsisdsp` FIR/MFCC script is doable but is a library-level demo in disguise.

### libfixmath

- **Distribution channels:**
  - **Vendored copies** almost exclusively. GitHub code search for `fix16_mul` + libfixmath finds about 388 files.
  - RIOT OS package `pkg/libfixmath`.
  - PlatformIO library (`library.json`).
  - No Debian or Arch package.
  - **Production hot path**: portable C, `fix16_mul` / `fix16_div` with optional `FIXMATH_NO_64BIT`, `FIXMATH_NO_ROUNDING`, `FIXMATH_OPTIMIZE_8BIT` variants, and LUT or polynomial trig. It targets MCUs; there is no SIMD.
- **Main dependents (vendored):**
  - Arduino `ArduinoMotorCarrier`, https://github.com/arduino-libraries/ArduinoMotorCarrier.
  - monome `aleph` and `libavr32`, https://github.com/monome/libavr32.
  - Ploopy headphones firmware, https://github.com/ploopyco/headphones (`firmware/code/fix16.h`).
  - Microchip VectorBlox SDK (`example/postprocess/libfixmath`).
  - RIOT, https://github.com/RIOT-OS/RIOT (`pkg/libfixmath`).
  - A Sensirion VOC-algorithm derivative of fix16 sits in the NetBSD kernel (`sys/dev/i2c/sensirion_voc_algorithm.c`) and Tasmota. It is derived code, not a dependency.
  - None are x86 applications.
- **Do dependents call ported kernels?** No port exists. Worth porting: `fix16_mul`, `fix16_div`, `fix16_sqrt`, `fix16_sin` / `fix16_atan2`, `fix16_exp` (and `fix16_fft.c`), but only for MCU targets.
- **Workloads:** upstream `tests/` and `benchmarks/`. RIOT `tests/pkg/libfixmath` on `native` (x86 host build).
- **Injection:** vendored-file replacement (`fix16.c`).
- **License:** MIT.
- **Feasibility: Low.** There is no x86 application dependent. The value lies on MCUs, which our x86 AVX2 flow does not target.

### sptk

- **Distribution channels:**
  - SPTK4 (sp-nitech/SPTK, our clone, Apache-2.0) is a source build (`make`) of C++ CLI tools used in shell pipelines. No Debian or Arch package (AUR **unverified**).
  - The dominant *library* consumer is **pysptk** (PyPI, about 65k downloads/month). It wraps **SPTK 3.x C** through the git submodule `lib/SPTK` → https://github.com/r9y9/SPTK ("modified SPTK", 88★), not SPTK4. It is built with `-std=c99` and default setuptools optimisation.
  - **Production hot path** for dependents: SPTK3 C routines through pysptk (`mcep`, `mgcep`, `freqt`, `mc2b`, `mlsadf` / `Synthesizer(MLSADF)`, `swipe`, `rapt`), all scalar.
- **Main dependents:**
  - **pysptk**, https://github.com/r9y9/pysptk (450★). Python binding of SPTK3 C.
  - **ESPnet**, https://github.com/espnet/espnet (10k★). `import pysptk` in `egs2/TEMPLATE/asr1/pyscripts/utils/evaluate_f0.py`, `evaluate_vuv.py`, `utils/generate_wav_from_fbank.py` (MCD and F0 evaluation).
  - **NNSVS**, https://github.com/nnsvs/nnsvs (758★). `nnsvs/gen.py`, `data/data_source.py`, `bin/anasyn.py`.
  - **ParallelWaveGAN**, https://github.com/kan-bayashi/ParallelWaveGAN (1.6k★). `bin/evaluate_mcd.py`, `evaluate_f0.py`.
  - **nnmnkwii**, https://github.com/r9y9/nnmnkwii (398★).
  - **diffsptk**, https://github.com/sp-nitech/diffsptk (202★). A PyTorch re-implementation; it only *builds SPTK4 as a test oracle* (`tools/Makefile` clones and makes SPTK).
- **Do dependents call ported kernels?** No port exists. Port candidates, mapping to SPTK4 `src/filter/mlsa_digital_filter.cc`, `src/math/frequency_transform.cc` and the mgcep analysis:
  - MLSA filter (`mlsadf`)
  - mel-cepstral analysis (`mcep` / `mgcep`)
  - `freqt`
  - RAPT/SWIPE pitch

  To help real dependents, the port must target the **SPTK3 C** sources in r9y9/SPTK, which differ from SPTK4.
- **Workloads:** pysptk `tests/`; NNSVS `bin/anasyn.py` analysis-synthesis over a WAV; ESPnet MCD evaluation script over a VCTK or LJSpeech subset; SPTK4 `test/` (bats).
- **Injection:** rebuild pysptk with patched `lib/SPTK/src/*.c` (its submodule). For SPTK4 CLIs, swap binaries on `PATH`.
- **License:** SPTK4 is Apache-2.0; SPTK3 is modified BSD; pysptk is MIT.
- **Feasibility: Low-Medium.** Real Python users exist, but they run SPTK3 rather than our SPTK4 upstream. Kernel share in ESPnet or NNSVS end-to-end is small (evaluation or feature prep). It is large in a pure `anasyn` run (unknown, needs profiling).

### savgol_filter

- **Distribution channels:** source only (C, CMake), https://github.com/Tugbars/Savitzky-Golay-Filter (31★, 4 forks, MIT). Not packaged anywhere.
  - **Production hot path**: scalar C (`savgolFilter.c` batch convolution with precomputed weights, `savgol_stream.c`). No intrinsics or OpenMP in `src/`; the CMake file has no `-O3` or `-march` flags.
- **Main dependents:** none found (no packages, no reverse deps; GitHub search not exhaustive). Popular SG users (SciPy `savgol_filter`, MATLAB `sgolayfilt`) use their own implementations.
- **Do dependents call ported kernels?** No port, and no dependents. The kernel worth porting is the symmetric FIR apply in `savgolFilter.c` (weights × window).
- **Workloads:** upstream `test/` against MATLAB reference outputs.
- **Injection:** not applicable.
- **License:** MIT.
- **Feasibility: Low.** There is no dependent to demo.

### qdft

- **Distribution channels:**
  - Header-only C++ (`cpp/src`).
  - crates.io `qdft` 0.1.0 (1.8k all-time downloads, **0 reverse deps**).
  - PyPI `qdft` (about 39 downloads/month). The Python package is a **separate NumPy implementation**, not a binding, so it does not run the C++ or Rust kernels.
  - **Production hot path**: the C++ header compiled with the dependent's flags (`std::complex` sliding DFT; `-O3 -march=native` could auto-vectorise). The Rust crate uses scalar `num::Complex`.
  - Our ported kernels (`qdft_opt_windowed_block_f64` etc.) match the C++/Rust recursive-SDFT algorithm, cross-checked at 0 ULP against `g++ -O2 -fno-fast-math`. They do not match the NumPy package.
- **Main dependents:** none verified. GitHub code search for `from qdft import` was rate-limited; repo has 7 forks. Author's related projects (e.g. stftPitchShift) do not depend on it (**unverified**).
- **Do dependents call ported kernels?** No known dependents.
- **Workloads:** upstream `cpp/examples`, `rust/examples`, `rust/tests` (one could feed audio files).
- **Injection:** for Rust, `[patch.crates-io] qdft = { path = ... }`; for C++, header replacement.
- **License:** MIT.
- **Feasibility: Low.** The kernel speedup is strong (2.1–3.75×), but there is no dependent to show it in.

### iir1

- **Distribution channels:**
  - Distro shared library: Debian `libiir1` (sid reverse Depends: only `libiir-dev`), openSUSE `multimedia:libs/iir`, OpenBSD port `audio/iir1`, Ubuntu PPA.
  - vcpkg port (dosbox-staging `vcpkg.json` lists `iir1`); Conan **unverified**.
  - Vendored source (CMake `FetchContent`, e.g. MPEG Haptic `cmake/iir.cmake`).
  - **Production hot path**: `Iir::Cascade::filter(Sample)` and `State::filter` are **header-inline templates** (`iir/Cascade.h:168`). They are compiled into the dependent at its own flags; upstream CMake defaults to `RelWithDebInfo`.
  - The `.so` holds only design code (pole/zero and coefficient computation). **A drop-in `.so` cannot change the hot path.**
  - Dependents process one sample at a time per filter object.
- **Main dependents** (GitHub code search: 168 files for `Iir::Butterworth::LowPass`, 127 for `#include <Iir.h>`):
  - **DOSBox Staging**, https://github.com/dosbox-staging/dosbox-staging (1.9k★, GPL-2.0+). Gets iir1 via vcpkg/meson. `src/audio/mixer.h:476-483` holds `std::array<Iir::Butterworth::HighPass<N>,2>` and `LowPass` per mixer channel (stereo); `noise_gate.h` also uses it.
  - **CaribouLite**, https://github.com/cariboulabs/cariboulite (1.4k★). Soapy stream filtering (`CaribouliteStream.hpp`). Needs hardware.
  - **MPEG Haptic Reference Software**, https://github.com/MPEGGroup/HapticReferenceSoftware (10★, MPEG reference encoder). `source/FilterBank/src/Filterbank.cpp` runs Butterworth LP/HP **forward then reverse** (zero-phase) per band, single channel.
  - **attys-scope**, https://github.com/glasgowneuro/attys-scope. Biosignal DAQ GUI.
  - **Syntalos**, https://github.com/syntalos/syntalos (64★, GPL-3). `modules/signalfilter/filterpipeline.cpp`.
  - **ArrowVortex**, https://github.com/uvcat7/ArrowVortex (205★). Waveform filtering.
- **Do dependents call ported kernels?** Algorithmically yes: DF-II cascades are what `filter()` runs, and the ported kernels are `iir1_opt_df2_cascade2_block`, `iir1_opt_df2_cascade4_block` and `iir1_opt_df1_block`. The ledger shows **single-channel ports gain about 0.92–1.01×** (the latency floor of the recurrence). Only the **4-channel bank `opt_df2_4ch_cascade4_block` gains 4.2–5.2×**, and no dependent calls iir1 that way. They use one object per channel, per sample, interleaved with other work. A demo needs dependent-side restructuring into 4 independent same-order filters advanced in lockstep: DOSBox's L/R × HPF/LPF or many mixer channels, or MPEG's multiple filterbank bands over the same input.
- **Workloads:**
  - MPEG Haptic encoder CLI over `.wav` / `.ahap` / `.ivs` haptic test files in its repo (offline). Build with CMake.
  - DOSBox Staging headless benchmark: hard to run offline deterministically; it has a unit-test suite, but the mixer's share is small.
  - iir1 `test/` and `demo/`.
- **Injection:** patched `Iir.h` / `Cascade.h` (vendored-header replacement) plus a rebuild of the dependent. To capture the 4-lane win, the dependent's call site must be modified to batch filters.
- **License:** iir1 is MIT; DOSBox Staging is GPL-2.0+; MPEG HRS is licensed by its owner (NOASSERTION, **check**); CaribouLite has no detected licence.
- **Feasibility: Low-Medium.** Single-filter dependents see about 1.0×. A multi-band or multi-channel restructure (MPEG filterbank, DOSBox mixer) could show gains, but that is a dependent-side change, and the kernel's share of DOSBox runtime is small (unknown, needs profiling).

### adaptif

- **Distribution channels:**
  - crates.io `adaptif` 0.1.1 (38 downloads, **0 reverse deps**).
  - PyPI `adaptif` (about 1.1k downloads/month, likely mostly CI or mirrors). A maturin/pyo3 wheel; `python` feature in `Cargo.toml`.
  - **Production hot path**: plain scalar Rust generics (`src/algorithms/{lms,nlms,rls}.rs`, depending only on `num-traits`). No SIMD; built at the default release level with no `target-cpu`.
  - Our `orig` port is close to the real upstream path, so here **the baseline matches production**.
- **Main dependents:** none found (crates.io reverse deps 0; repo 5★, 1 fork; GitHub search rate-limited, not exhaustive).
- **Do dependents call ported kernels?** No dependents. The ports themselves are `adaptif_opt_{lms,nlms,rls}_adapt_{f32,f64}`, with 1.6–4.5× speedups.
- **Workloads:** upstream `examples/`, `integration/`, `python/tests`.
- **Injection:** for Rust, `[patch.crates-io]`; for Python, rebuild the wheel with the backport (the Bucket-A backport is pure Rust, so it could be upstreamed as a PR).
- **License:** MIT OR Apache-2.0.
- **Feasibility: Low** for a dependent demo (there are none). An upstream PR to adaptif itself is the realistic outlet.

### idsp

- **Distribution channels:** crates.io `idsp` 0.23.1 (121k all-time downloads, 7 reverse deps), `no_std`, MIT OR Apache-2.0.
  - **Production hot path**: fixed-point and float Rust on **Cortex-M7 (thumbv7em)** in Stabilizer firmware. The code includes `iir::Biquad` (i32/f32), `hbf` half-band FIR decimator/interpolator cascades, `cossin` / `atan2` / `cordic`, `lockin`, `pll` / `rpll`, `cic`.
  - On x86 it is used only by host tools.
- **Main dependents:**
  - **Stabilizer firmware**, https://github.com/quartiq/stabilizer (147★). `src/bin/dual-iir.rs`, `lockin.rs`, `fls.rs`, `mpll.rs`. Embedded only.
  - **stabilizer-stream**, https://github.com/quartiq/stabilizer-stream (8★, MIT). Host x86 PSD tool: `src/psd.rs` uses `idsp::hbf::HbfDec8` and `HBF_DEC_CASCADE` (`.block(...)`) plus rustfft `FftPlanner`.
  - **thermostat-eem**, https://github.com/quartiq/thermostat-eem (1.2k crate downloads). Embedded.
  - **uf-ahrs**, https://github.com/jettify/uf-ahrs (22★). Uses idsp 0.23 in `mean_init_lfp.rs`.
  - `ac-power`, `embedded-dsp` (dev-dep).
- **Do dependents call ported kernels?** No port exists. Worth porting for an x86 story: `hbf::HbfDecCascade` / `HbfDec8::block` (the polyphase half-band decimation that stabilizer-stream runs on every streamed sample block).
- **Workloads:** idsp `examples/` and `tests/`; stabilizer-stream `psd.rs` unit tests (can feed synthetic data without hardware).
- **Injection:** `[patch.crates-io] idsp = { path = ... }` (Stabilizer already uses a git `[patch]` for idsp).
- **License:** MIT OR Apache-2.0 (idsp and stabilizer).
- **Feasibility: Low.** Real production runs on MCU. The only x86 dependent (stabilizer-stream) is tiny, and nothing is ported yet.
