# Downstream dependents: speech/resampling, image/wavelet, scientific and columnar codecs

Date: 2026-12-21. Scope: speexdsp, sonora, rubato, fast_image_resize, osclet, wavelib, openjph, zfp, alp, pcodec, bitshuffle.

Sources used: the upstream clones in `dsp_flow/<slug>/upstream/`, the ledgers in `dsp_flow/<slug>/FLOW_LEDGER.md`, Arch `pacman -Sii` ("Required By"), the crates.io reverse-dependency API, pypistats.org, and the GitHub contents and code-search APIs. "Verified" means I read the dependent's source or its package metadata. Star counts and download counts are as of today.

## Status of our ports (cross-cutting)

| slug | Ledger stage | Recorded speedup vs our "orig" | Does "orig" match the production hot path? | ABI exposed |
|---|---|---|---|---|
| speexdsp | Stage 2 done; 3-6 pending (only `prototypes/speexdsp/base`) | none yet | **No.** The resampler port is the generic scalar `inner_product_single`; x86_64 builds take the SSE path (`resample_sse.h`). The oracle uses KISS FFT, but distro float builds use smallft. | Rust only, no C ABI |
| sonora | 6/6 done | FFT128 2.5x, AEC3+NS frame 1.19x | **No.** Upstream dispatches the Ooura FFT to SSE2 and the AEC3 complex MAC to AVX2+FMA (`sonora-simd`). Our orig is scalar. | Rust gedk crate plus a few `libsonora_rattle.so` kernel symbols |
| rubato | Stage 2 done; ledger says 3-6 pending, but `*_opt` bridge symbols exist | none recorded | **Sinc: yes.** The port reproduces upstream's AVX/FMA `get_sinc_interpolated`. **FFT: no.** The port has its own mixed-radix + Bluestein FFT; upstream uses `realfft`/`rustfft`. | Rust gedk crate (`rubato_gedk`), not the `rubato` crate API |
| osclet | 6/6 done | 4-87x | **No.** Upstream defaults to the AVX2+FMA/SSE4.2 paths (`factory.rs`, `src/avx/convolve1d_f32.rs`). Our orig is a scalar port, so the 60-87x DB4 numbers are against scalar code. | Rust gedk crate plus `osclet_rattle_*` symbols |
| wavelib | 6/6 done | 5.5-8.3x | **Yes.** Upstream is plain scalar C with no SIMD. | Rust plus `wavelib_rattle_*` symbols |
| zfp | 6/6 done | 1.4-2.0x per block | **Yes for 1D/2D.** The serial libzfp path is scalar C. 3D/4D blocks are **not ported**. | Rust plus per-block C-ABI kernels (`zfp_rattle_encode_ints_u32`, `*_xform_*`) |
| alp | Stage 2 done; ledger says 3-6 pending, but `alp_rattle_opt_*` symbols exist | none recorded | Roughly yes (auto-vectorized C++ against a Rust port). **But no production user runs cwida/ALP code** (see below). | Rust plus `alp_rattle_*` symbols |
| pcodec | Stage 2 done; ledger says 3-6 pending, but `pcodec_rattle_*_opt` symbols exist | none recorded | Yes: pco is pure Rust with no explicit SIMD. The ported kernels are only part of the hot path (no ANS decode or bit unpacking). | Rust gedk crate (`pcodec_gedk`), not the `pco` API |

None of our ports exposes the upstream's public API (no `speex_resampler_*`, `zfp_compress`, `pco::standalone`, or `rubato::Async`-compatible crate). Every injection below therefore means patching the upstream source to call our kernels, or writing a shim.

---

### speexdsp

- **Distribution channels:** a system shared library (`libspeexdsp.so.1`; Arch `extra/speexdsp 1.2.1`, Debian `libspeexdsp1`). Separately, `resample.c` is **vendored very widely** as a standalone resampler: Firefox/cubeb (`mozilla/cubeb/subprojects/speex`), Asterisk (`codecs/speex`), libopusenc/opus-tools, OpenMPT, dosbox-x, Wireshark, libmysofa, and others (GitHub code search). The installed Arch `.so` is the float build with **SSE** (`resampler_basic_direct_single` contains `mulps`/`addps`) and **smallft** FFT (symbols `dradf2`/`dradb4`, no kiss_fft). That is because `configure.ac` autodetects SSE on x86_64 and defaults to `FFT=smallft` for float builds.
- **Dependents (verified):**
  - PulseAudio, https://github.com/pulseaudio/pulseaudio (527 stars; Arch dep). Dynamic link. Its `src/pulsecore/resampler/speex.c` calls `speex_resampler_init`/`process_interleaved_float`/`process_interleaved_int`, and the default `resample-method = speex-float-1` (daemon.conf.in). `src/modules/echo-cancel/speex.c` uses `speex_echo_state_init_mc`, `speex_echo_cancellation`, and `speex_preprocess_ctl`.
  - OBS Studio, https://github.com/obsproject/obs-studio (81k stars). Dynamic link. `plugins/obs-filters/noise-suppress-filter.c` uses `speex_preprocess_state_init` and `speex_preprocess_run` (the "Speex" noise-suppression option).
  - Mumble, https://github.com/mumble-voip/mumble (8.5k stars). Dynamic link (Arch). `src/mumble/AudioInput.cpp` uses `speex_resampler_process_interleaved_float`, `speex_echo_cancellation`, and the preprocessor.
  - EasyEffects, https://github.com/wwmm/easyeffects (10.6k stars). Dynamic link. A Speex plugin (`Speex.qml`, `easyeffects_db_speex.kcfg`) drives the preprocessor (denoise/AGC/dereverb).
  - Asterisk, https://github.com/asterisk/asterisk (3.8k stars). Two paths: `codec_resample.c` uses a **vendored** `codecs/speex/resample.c` through `speex_resampler_process_int`, built with `-DOUTSIDE_SPEEX` and, as far as the Makefile shows, **no `USE_SSE`**, so it likely runs the generic scalar path. `funcs/func_speex.c` dynamically links the system `speex_preprocess`.
  - Also in Arch "Required By": jami-daemon, roc-toolkit, dolphin-emu, mupen64plus, openrct2, wireshark, vlc-plugin-speex, cardinal. I did not inspect their call sites.
  - **Not dependents:** PipeWire (its own `resample-native`; Arch `pipewire` does not depend on speexdsp) and FFmpeg (it depends on `speex`, the codec, not speexdsp; FFmpeg has no speexdsp resampler, so `-af aresample` is not speexdsp).
- **Hot path against our kernels:** resampling runs `resampler_basic_direct_single`/`_interpolate_single`, which call `inner_product_single`/`interpolate_product_single`. On distro x86_64 builds those are the **SSE intrinsics** in `resample_sse.h`; our port mirrors the generic C. `speex_echo_cancellation` (mdf.c) and `speex_preprocess_run` run through `spx_fft` → **smallft** on distros, while our port and oracle use **kiss_fft**. Our numerics therefore do not even match the distro binaries' output bit-for-bit. Vendored copies (Asterisk, and cubeb unless built with SSE) may run the generic path we ported.
- **Offline workload:** PulseAudio `src/tests/resampler-test.c` (`--seconds`, `-m speex-float-N`; built in the PA tree, not installed). Simplest is a tiny C harness that links `-lspeexdsp`, using `testresample.c`/`testecho.c` from the upstream clone. OBS and EasyEffects have no headless benchmark.
- **Injection:** there is no C ABI today. The best route is a Rust `cdylib` that exports the `speex_resampler_*` / `speex_echo_*` / `speex_preprocess_*` symbols with soname `libspeexdsp.so.1`, swapped in with `LD_LIBRARY_PATH`. The API is opaque-pointer and small, so this is feasible. Alternatively, rebuild speexdsp with patched `inner_product_single`.
- **License:** speexdsp is BSD-3-Clause, so a patched `.so` can be redistributed freely. Consumers: PulseAudio LGPL-2.1, OBS GPL-2.0, EasyEffects GPL-3.0, Asterisk GPL-2.0. Swapping a dynamically linked BSD library raises no issue.
- **Feasibility: Low (for now).** There is no optimized version yet (Stages 3-6 pending), the baseline is scalar while the distro path is SSE, and the FFT backend differs. Fraction of runtime: in PulseAudio the speex resampler is a meaningful share of daemon CPU when resampling is active; in OBS/EasyEffects the preprocessor is one filter among many. Unknown, needs profiling.

### sonora

- **Distribution channels:** crates.io only (`sonora` 0.3.0, about 2.17M total downloads, mostly v0.2.0 via an unidentified transitive path), plus `sonora-ffi` (a C API, 119 downloads). It is a pure-Rust port of the WebRTC APM.
- **Dependents (crates.io reverse deps; 13 total, all small):**
  - moq-audio (moq-dev/moq, https://github.com/moq-dev/moq, 1.7k stars, Apache-2.0). crates.io dep `sonora = "0.3"`, verified. `rs/moq-audio/src/aec/processor.rs` calls `AudioProcessing::process_render_f32_with_config` / `process_capture_f32_with_config`. It is the most notable dependent. It also uses `rubato = "5.1"`.
  - kessel-audio (https://github.com/Alakazam-211/K2, 505 downloads), voice-filter, mumcord-codec, rtci-audio, parlard: tiny.
- **Hot path against our kernels:** we ported Ooura 128-pt (`ooura_fft::forward`/`inverse`), the AEC3 partitioned FIR (`adaptive_fir_filter::apply_filter`/`adapt_partitions`/`compute_frequency_response`), and the Wiener gain. These are called from AEC3 every 4 ms block. Upstream x86_64 runs `forward_sse2` (`is_x86_feature_detected!("sse2")`, always true) and `SimdBackend::Avx2` for `complex_multiply_accumulate_standard`. NS does **not** use the 128-pt FFT; it uses `fft4g` (`sonora-ns/src/ns_fft.rs`), which we did not port. Upstream's own BENCHMARKS.md reports **5.7 us per 10 ms frame** for 16 kHz mono with everything on (Ryzen 5950X). Our ledger's `apm_aec3_ns_200f` is **42-50 us/frame for orig and optimized alike**. That points to a very different configuration, or an orig much slower than upstream; **reconcile this before claiming anything**.
- **Offline workload:** `crates/sonora-bench` (criterion, `benches/cpp_comparison.rs`) and `crates/sonora/benches/pipeline.rs` in the upstream clone. moq-audio has `benches/{batches,bus,capture}.rs`.
- **Injection:** `[patch.crates-io] sonora-fft = { path = ... }` / `sonora-aec3`, with the Ooura/MAC bodies replaced by our backport (pure Rust, so no FFI). Feasible because the crates are split finely.
- **License:** BSD-3-Clause (sonora; WebRTC-derived). moq is Apache-2.0.
- **Feasibility: Medium-Low.** Injection is easy, but our speedups are against a scalar baseline while upstream already runs SSE2/AVX2. The real end-to-end gain is likely small: the FFT and MAC are only part of AEC3, and AEC3 is part of the frame. Unknown, needs profiling.

### rubato

- **Distribution channels:** crates.io (`rubato` 5.1.1; 19.3M downloads, 308 reverse deps). Note the fast major-version churn: 1.0 (Dec 2025) to 5.1.1 (Dec 2026).
- **Dependents (verified versions and APIs):**
  - CamillaDSP, https://github.com/HEnquist/camilladsp (1.15k stars, GPL-3.0). crates.io dep `rubato = "1.0"`. `src/utils/resampling.rs` uses `Async::new_sinc` with profiles VeryFast/Fast = Linear (64/128 taps, 1024x oversampling), Balanced = **Quadratic** 192/512 (the default), and Accurate = **Cubic** 256/256. It also uses `Async::new_poly` and `Fft::new`. `PrcFmt` is f64 by default.
  - moq-audio (moq-dev/moq, 1.7k stars). `rubato = "5.1"` with `default-features=false`, i.e. no FFT. `src/resample.rs` uses `Async::<f32>::new_sinc` with Linear interpolation, plus `Slip`.
  - rusty-chromaprint, https://github.com/darksv/rusty-chromaprint (354k crate downloads). `rubato = "0.16"`, `SincFixedIn<f64>` with **Nearest** interpolation (one sinc dot product per output sample).
  - DeepFilterNet libDF, https://github.com/Rikorose/DeepFilterNet (5.3k stars). Optional `rubato = "0.14"` (transforms feature).
  - Also, with high download counts but not inspected: mistralrs-core, pocket-tts, songbird, qwen3-asr, fixed-resample, earshot.
- **Hot path against our kernels:** `Async` sinc resampling runs `AnyInterpolator::Avx` (`sinc_interpolator_avx.rs`, AVX+FMA dot product) inside `process_into_buffer`, with Linear/Quadratic/Cubic blending across 2/3/4 sinc phases. Our `rubato_rattle_sinc_cubic_{1,2}ch_block_*`, `sinc_linear_2ch_block_f64`, and `sinc_dot_*` correspond to this, and **the orig port reproduces the AVX path** (`dot_avx_f64_dyn`). Coverage gaps: there is no Quadratic block kernel (CamillaDSP's default) and no Linear f32 block kernel (moq-audio), so those fall back to the generic dot. The `Fft` resampler upstream uses `realfft`→`rustfft` (AVX planner); our port uses its own FFT, so FFT-path comparisons are not like-for-like. Old API versions (0.14/0.16/1.0) differ from the 5.1.1 we ported.
- **Offline workload:** CamillaDSP `exampleconfigs/resample_file.yml` (RawFile capture → File playback, 44.1k→96k, `profile: Fast`; switch to `Accurate` to hit Cubic). Run `camilladsp resample_file.yml` over a long raw f64 file and time it. rubato also has its own `benches/resamplers.rs` (criterion).
- **Injection:** `[patch.crates-io] rubato = { path = "<upstream clone with inner loop calling our backport>" }`. The patched crate must satisfy the dependent's version requirement (CamillaDSP needs 1.x; moq-audio needs 5.1, which matches our port). Our `rubato_gedk` crate is not API-compatible (no `audioadapter`), so patch upstream's `sinc_interpolator_avx.rs` and `asynchro_sinc.rs` rather than swapping crates.
- **License:** rubato MIT/Apache-2.0. CamillaDSP GPL-3.0 (fine for a local demo; a redistributed patched build must be GPL-3.0).
- **Feasibility: Medium-High** once Stage 4/5 numbers exist. The baseline matches production and injection is just a Cargo patch. In CamillaDSP, resampling is likely a large share of CPU in pure resample configs (no FIR filters); otherwise FIR `fftconv` dominates. Unknown, needs profiling.

### fast_image_resize (inventory only)

- **Distribution channels:** crates.io (`fast_image_resize` 6.2.0; 28.9M downloads, 198 reverse deps). MIT/Apache-2.0.
- **Dependents (crates.io reverse deps):** pdf_oxide (341k), orbclient (Redox; 238k), vid_dup_finder_common, wallust (https://codeberg.org/explosion-mental/wallust), kreuzberg (document extraction), ezk-image, fyrox-texture (Fyrox game engine), kornia-rs (https://github.com/kornia/kornia-rs), czkawka_core (https://github.com/qarmin/czkawka). All are crates.io deps. I did not inspect their call sites; they presumably call `Resizer::resize`.
- **Hot path:** `convolution/u8x4/{avx2,sse4,native,neon,wasm32}.rs` horizontal/vertical passes, plus `alpha` mul/div. Runtime dispatch (`cpu_extensions.rs`) picks **AVX2** on x86_64. Upstream is already hand-tuned SIMD.
- **Worth porting:** u8x4 horizontal/vertical convolution, and possibly the AVX-512 variants (upstream tops out at AVX2). The expected margin is small because the baseline is already AVX2.
- **Offline workload:** upstream `benches/bench_compare_rgba.rs` etc. czkawka similar-image scan over a local photo directory is a real end-to-end run.
- **Injection:** `[patch.crates-io]`.
- **Feasibility: Low.** The upstream is already SIMD-optimized and there is no port yet.

### osclet

- **Distribution channels:** crates.io only (`osclet` 0.4.4; 3.5k total downloads).
- **Dependents:** bpm-analyzer (https://github.com/not-jan/bpm-analyzer, 550 downloads) and bioleptic (https://github.com/awxkee/bioleptic, same author, 827 downloads). That is the whole list; there are no meaningful dependents.
- **Hot path:** `factory.rs` selects AVX2+FMA (`is_x86_feature_detected!("avx2") && "fma"`) or SSE4.2. DB4 runs through `src/avx/convolve1d_f32.rs`. Our "orig" is a scalar port, so the **60-87x DB4 speedups are against scalar code, not against what osclet actually runs**.
- **Workload:** bpm-analyzer over a WAV file, if it uses DB4 DWT (not checked).
- **Injection:** `[patch.crates-io] osclet`.
- **License:** Apache-2.0 / BSD-3-Clause.
- **Feasibility: Low.** There are no real dependents, and the headline speedup is against the wrong baseline. Benchmark against osclet's own AVX2 path first.

### wavelib

- **Distribution channels:** no distro package and no package registry. It is **vendored C source** (git copy or submodule) in every case.
- **Dependents (GitHub code search for `#include "wavelib.h"`):**
  - BrainFlow, https://github.com/brainflow-dev/brainflow (1.8k stars; PyPI `brainflow` about 31k downloads/month). Vendored `third_party/wavelib`, compiled statically into `libDataHandler.so`. `src/data_handler/decomposition.cpp` calls `wt_init(wave, "dwt", n, level)`, `setDWTExtension(...)` ("sym" or user-chosen), `setWTConv(..., "direct")`, `dwt()`/`idwt()`, and `denoise_init`. This is **exactly our ported path** (direct-convolution `dwt_per`/`dwt_sym`/`idwt_per`/`idwt_sym`).
  - DolphinDB plugin, https://github.com/dolphindb/DolphinDBPlugin (`signal` plugin; 57 stars). Vendored.
  - Research code: cwDTW (https://github.com/realbigws/cwDTW), DeepSimulator (https://github.com/liyu95/DeepSimulator), poriscope (TCossaLab), and Dolby SATS (https://github.com/DolbyLaboratories/SATS-software-audio-test-suite). Flatiron's `wasmlets` (WebAssembly) is reported in web results but I did not verify it.
- **Hot path:** `dwt()` → `dwt_per`/`dwt_sym` → `dwt1` (direct convolution); `idwt()` → `idwt_per`/`idwt_sym` → `idwt1`; `modwt_direct`/`imodwt_direct` (`modwt_per`/`imodwt_per`). Upstream is scalar C, so **the baseline matches**. Note that MODWT defaults to the FFT path unless `setWTConv(wt,"direct")`.
- **Offline workload:** BrainFlow `DataFilter.perform_wavelet_transform` / `perform_wavelet_denoising` on synthetic board data (`BoardIds.SYNTHETIC_BOARD`, fully offline). Upstream `test/dwttest.c` / `modwttest.c`.
- **Injection:** rebuild BrainFlow from source with `third_party/wavelib/src/wavelib.c`'s `dwt_per`/`dwt_sym`/`idwt_per`/`idwt_sym` replaced by calls into `libwavelib_rattle.so` (C-ABI `wavelib_rattle_dwt_per_opt` etc.), or by a C transliteration of the backport. Then swap `libDataHandler.so` inside an installed wheel. The function boundary is clean.
- **License:** wavelib BSD-3-Clause; BrainFlow MIT (GitHub reports NOASSERTION; check the LICENSE file).
- **Feasibility: Medium.** The path match is exact and the baseline is correct. But BrainFlow signals are short (EEG epochs of hundreds to thousands of samples), so the DWT is a small absolute cost. A per-call end-to-end speedup of `perform_wavelet_transform` is plausible; whole-app impact is unknown.

### openjph (inventory only)

- **Distribution channels:** system shared library (Arch `extra/openjph 0.33.0`), vendored copies (hdf5plugin `lib/h5z-htj2k/vendored/OpenJPH`), and WebAssembly (openjphjs → cornerstonejs/codecs).
- **Dependents:**
  - OpenEXR, https://github.com/AcademySoftwareFoundation/openexr (1.9k stars; Arch dep, verified). Dynamic link. `src/lib/OpenEXRCore/internal_ht.cpp` uses `ojph::codestream`, `param_cod`, and `param_qcd` (HTJ2K compression).
  - OpenImageIO (Arch dep; code-search hit). libheif `plugins/encoder_openjph.cc`, https://github.com/strukturag/libheif (verified). hdf5plugin htj2k filter (vendored, verified in setup.py). ITKIOOpenJPH, fo-dicom.Codecs, cornerstonejs/codecs, Natron, xpra, tinyexr (code-search hits).
  - **Not dependents:** FFmpeg (its own HTJ2K decoder, `jpeg2000htdec.c`) and Grok (an independent implementation). OpenCV: the code search returned no hits (unverified).
- **Hot path:** HT block coder (`coding/ojph_block_{en,de}coder*` with AVX2/AVX-512/SSSE3 variants) and wavelet lifting (`transform/ojph_transform_{avx512,avx2,sse2}.cpp`), dispatched at runtime. It is already heavily SIMD-tuned.
- **Worth porting:** the 5/3 and 9/7 reversible/irreversible lifting (`rev_vert_step`/`irv_vert_step`/`*_horz_*`, which our osclet CDF 5/3/9/7 work is close to) and the HT block decoder. A margin over the existing AVX-512 code is uncertain.
- **Workload:** `ojph_compress`/`ojph_expand` CLI on large TIFF/PPM inputs; OpenEXR `exrmetrics` with HTJ2K compression.
- **Injection:** drop-in `libopenjph.so` (C++ ABI, so the same version is required) via `LD_LIBRARY_PATH`.
- **License:** BSD-2-Clause.
- **Feasibility: Low.** There is no port, and upstream is already AVX-512.

### zfp

- **Distribution channels:** system shared library (Arch `extra/zfp` → Required By `adios2`, `blosc2`, `topology-toolkit`; Debian `libzfp1`). Vendored static copy in hdf5plugin (`lib/zfp`, wheel about 1M downloads/month). PyPI `zfpy` (Cython wheel, about 22k/month; used by `numcodecs.zfpy`). Rust `zfp-sys` (bundles and builds C; used by hdf5-metno, zarrs, numcodecs-zfp). CUDA/HIP/SYCL backends exist but are separate.
- **Dependents (verified):**
  - H5Z-ZFP, https://github.com/LLNL/H5Z-ZFP (HDF5 filter plugin). `src/H5Zzfp.c` calls `zfp_compress`/`zfp_decompress` and `zfp_field_{1,2,3,4}d`. Links libzfp, dynamically or statically depending on build.
  - ADIOS2, https://github.com/ornladios/ADIOS2 (335 stars; Arch dep). `source/adios2/operator/compress/CompressZFP.cpp` calls `zfp_compress`/`zfp_decompress` and `zfp_stream_set_{accuracy,precision,rate}`, and can select `zfp_exec_omp`/`zfp_exec_cuda`. Dynamic link.
  - c-blosc2 `plugins/codecs/zfp/blosc2-zfp.c`, https://github.com/Blosc/c-blosc2 (593 stars; Arch `blosc2` depends on `zfp`). Rate/precision/accuracy codecs.
  - hdf5plugin, https://github.com/silx-kit/hdf5plugin. Vendored H5Z-ZFP plus zfp sources, compiled into the wheel.
  - TTK (Topology ToolKit), https://github.com/topology-tool-kit/ttk (Arch dep; call sites not inspected). numcodecs `zfpy` codec (Python). VTK: **not verified** as a zfp dependent.
- **Hot path against our kernels:** `zfp_compress` → `compress_float_{1,2,3}` → `encode_block_float_N` → `fwd_cast`, `_t2(fwd_xform,Int,DIMS)` (`fwd_lift`), `fwd_order` + `int2uint` (negabinary), then `encode_ints`/`encode_few_ints`/`encode_many_ints` (bit-plane coder); decode is the mirror image. Our C-ABI kernels (`zfp_rattle_{fwd,inv}_xform_{1d,2d}_{i32,i64}`, `zfp_rattle_{fwd,inv}_order_2d_*`, `zfp_rattle_encode_ints_u32`/`decode_ints_u32`) map one-to-one onto these, and **serial libzfp is scalar C, so the baseline is right**. Biggest gap: **scientific users (ADIOS2, H5Z-ZFP, VTK-style meshes) mostly compress 3D fields, and we only ported 1D/2D** (no `fwd_xform` for 3D, no `PERM_3`, no 64-value `encode_many_ints`). Our ledger also measures against our Rust orig, not against `libzfp` C at `-O3`. Measure that directly.
- **Offline workloads:** zfp's own `utils/zfp.c` CLI (`zfp -f -2 nx ny -r 8 -i in.raw -z out.zfp`) and `tests/testzfp.cpp`. H5Z-ZFP `test/test_write.c` / `test_read.c` plus `h5repack -f UD=32013,...` (`h5repack-filesizes.cmake`). Python: `hdf5plugin.Zfp()` with h5py on 2D arrays. Public data: SDRBench (https://sdrbench.github.io; e.g. CESM-ATM 2D 1800x3600 float fields). Use 2D datasets to stay within our coverage.
- **Injection:** rebuild upstream `libzfp.so.1` with `src/template/encode.c`/`decode.c`'s `encode_ints`/`decode_ints` and the 1D/2D `fwd_xform`/`inv_xform` bodies calling `libzfp_rattle.so` (or the pure-Rust backport compiled as a staticlib with C ABI). Then `LD_LIBRARY_PATH` for ADIOS2, blosc2, and an H5Z-ZFP built against the shared lib. The bitstream state (`bitstream{bits,buffer,ptr,begin,end}` with 64-bit words, the default `BIT_STREAM_WORD_TYPE`) matches the `word_idx/buffer/bits` arguments of `zfp_rattle_encode_ints_u32`. Watch out for per-block FFI cost: the ledger already shows PLT overhead on small blocks, so the in-process Rust backport may beat the `.so` path.
- **License:** zfp BSD-3-Clause; H5Z-ZFP BSD-style; ADIOS2 Apache-2.0. A patched libzfp can be redistributed.
- **Feasibility: Medium-High for a 2D demo.** The baseline is right, the API boundary is clean, and it is a drop-in `.so` for several dependents. A 3D demo needs a 3D port first. In H5Z-ZFP/ADIOS2 write paths, zfp compression is likely the dominant CPU cost once I/O is cached, but how dominant is unknown and needs profiling.

### alp

- **Distribution channels:** cwida/ALP (https://github.com/cwida/ALP, MIT, 240 stars) is a **research header-only C++ library with essentially no direct library consumers**. Production ALP implementations are **independent re-implementations**:
  - DuckDB in-tree: `src/include/duckdb/storage/compression/alp/{algorithm/alp.hpp,alp_compress.hpp,alp_scan.hpp}`, with `AlpCompression<T>::FindBestFactorAndExponent`, `EncodeValue`/`DecodeValue`, `Compress`. Bit-packing goes through DuckDB's `BitpackingPrimitives::PackBuffer`, **not FastLanes FFOR**.
  - Apache Arrow C++ Parquet `Encoding::ALP` ("ALPpd", apache/arrow PR #48345, merged): `cpp/src/arrow/util/alp/alp_compression.cc` with `EncodeVector`, `BitPackIntegers` (Arrow `BitWriter`), `arrow::internal::unpack`, `PatchExceptions`, `Decompress`. arrow-rs (PR #9372) and parquet-java (PR #3397) are also merged.
  - Lance `rust/lance-encoding/src/encodings/physical/alp.rs` (own implementation).
  - Vortex `vortex-alp` uses the spiraldb `alp` Rust crate (https://github.com/spiraldb/alp) plus the `fastlanes` crate. On crates.io, `alp` 0.0.6 is the spiraldb crate, not cwida.
- **Dependents (verified):** DuckDB (https://github.com/duckdb/duckdb, 44k stars; in-tree source); Arrow C++/Parquet (https://github.com/apache/arrow, 17k stars; in-tree); Lance (https://github.com/lancedb/lance, 7.5k stars; in-tree); Vortex (https://github.com/vortex-data/vortex, 3.4k stars; crates.io `alp`).
- **Hot path against our kernels:** our `alp_rattle_*_{encode_vector,decode,patch_exceptions,rd_encode,rd_decode}` correspond conceptually to DuckDB's and Arrow's encode/decode/patch loops. Our `ffor`/`unffor`/`falp` (FastLanes 1024-value interleaved layout) **do not correspond to anything production uses**, because DuckDB and Arrow use sequential bit-packing. A real swap therefore covers only the scalar encode/decode/patch arithmetic, not the bit-unpacking, and it means re-targeting kernels to each engine's data layout.
- **Offline workload:** DuckDB `benchmark/micro/compression/alp/{alp_read,alp_store}*.benchmark` via `build/release/benchmark/benchmark_runner` (it downloads `city_temperature.parquet` over httpfs; pre-download it to run offline). Arrow C++ `parquet-encoding-benchmark` (`BM_AlpEncodingFloat`/`BM_AlpDecodingFloat` in `cpp/src/parquet/encoding_benchmark.cc`). Data: the ALP repo's `data/` and the public "city_temperature" set.
- **Injection:** rebuild DuckDB (or Arrow C++) with `alp.hpp`'s decode/encode loops replaced by calls into our kernels. These are heavy C++ builds, but feasible offline. LD_PRELOAD is not possible because the code is header-inlined.
- **License:** DuckDB MIT, Arrow Apache-2.0, cwida/ALP MIT. No redistribution problems.
- **Feasibility: Low-Medium.** There is no optimized result yet, and FFOR/FALP (likely our biggest wins) do not exist in any production consumer. DuckDB's scan time includes bit-unpacking, vector materialization, and aggregation. The ALP decode arithmetic is a minor share of total time; unknown, needs profiling.

### pcodec

- **Distribution channels:** crates.io `pco` 1.1.0 (3.1M downloads, 29 reverse deps); PyPI `pcodec` (maturin wheel with pco statically linked, about 129k downloads/month); `pco_c` and `pco_java` bindings in the repo.
- **Dependents (verified):**
  - Lance, https://github.com/lancedb/lance (7.5k stars). `lance-encoding` has `pco = "~1.0.4"` as a **default feature** (`pcodec`); `encodings/physical/pcodec.rs` uses `pco::standalone::{simple_compress_into, FileDecompressor}`.
  - numcodecs, https://github.com/zarr-developers/numcodecs (7.7M downloads/month). `src/numcodecs/pcodec.py` imports `pcodec` (`standalone.simple_compress` / `simple_decompress_into`), used by Zarr.
  - Vortex `vortex-pco` (crates.io, `pco ^1.1.0`); zarrs (https://github.com/zarrs/zarrs, optional `pco`); LocustDB; tparquet.
- **Hot path against our kernels:** decompression runs `page_latent_decompressor.rs::read_full_ans_symbols` + `read_offsets` (ANS plus bit unpacking; **not ported to Rattle**), then `delta::decode` (consecutive, lookback, `conv1::decode_in_place_order_6`), then the mode join (`float_mult`/`int_mult`) and `from_latent_ordered`. Our kernels cover `toggle_center`, delta encode/decode (u32/u64), `float_to_ordered`/`ordered_to_float`, `conv1_decode_order6`, and `autocov_dots` (compress-side Conv1 config selection). That is part of decompression; ANS/offset reading is probably the larger share. Compression is dominated by binning/histograms (`bin_optimization`, `histograms`), which we did not port. Upstream has no explicit SIMD, so **the baseline matches**.
- **Offline workload:** `pco_cli bench` (in the upstream clone, `pco_cli/src/bench`) over `.npy`/Parquet/CSV inputs; `pco/benches/micro.rs`. Lance: write and read a dataset with float columns using the pcodec encoding. Data: the pcodec repo's benchmark datasets (e.g. the Taxi / Reddit / airline sets referenced in `docs`).
- **Injection:** `[patch.crates-io] pco = { path = "<patched upstream>" }`, with `delta/consecutive.rs` and `data_types/float.rs` latent conversions calling our backport. For Lance the patched pco must stay at 1.0.x (the `~1.0.4` pin). For Python, rebuild the `pcodec` wheel with maturin from patched `pco_python`.
- **License:** Apache-2.0 (pco, Lance, Vortex); numcodecs MIT.
- **Feasibility: Medium.** Injection is easy and the baseline is right, but no optimized numbers are recorded, and the uncovered ANS/bit-unpack stages likely dominate decompression. Unknown, needs profiling.

### bitshuffle (inventory only)

- **Distribution channels:** PyPI `bitshuffle` (Cython plus C, about 7.5k downloads/month); vendored in hdf5plugin (`libh5bshuf`, wheel about 1M/month); HDF5 filter plugin id 32008 (DECTRIS EIGER `bslz4` data). c-blosc and c-blosc2 carry **derived copies** (`blosc/bitshuffle-{generic,sse2,avx2,avx512,neon}.c`, header credits Kiyoshi Masui/bitshuffle) with **runtime** CPU dispatch. Not on crates.io.
- **Dependents (verified):** hdf5plugin, https://github.com/silx-kit/hdf5plugin (vendored sources `bitshuffle.c`/`bitshuffle_core.c`; `-msse2`/`-mavx2` compile flags driven by `HDF5PLUGIN_SSE2`/`HDF5PLUGIN_AVX2`). c-blosc2, https://github.com/Blosc/c-blosc2, and c-blosc, https://github.com/Blosc/c-blosc (derived code, used via numcodecs Blosc, PyTables, Zarr). h5py does **not** bundle bitshuffle; it reaches it through hdf5plugin.
- **Hot path:** `bshuf_trans_bit_elem` / `bshuf_untrans_bit_elem` selected at **compile time** (`#if defined(__AVX2__)` → `USEAVX2`, else SSE2, else `_scal`). A generic x86_64 build without `-mavx2` runs the SSE2 path. Whether the PyPI hdf5plugin wheels enable AVX2 needs checking.
- **Worth porting:** `bshuf_trans_bit_elem`/`untrans` (an 8x8 bit transpose; a good AVX-512 `vpshufbitqmb`/GF2P8AFFINE target) with runtime dispatch.
- **Workload:** `python -m bitshuffle` tests; h5py read of an EIGER-style `bslz4` dataset (DECTRIS sample data, or a synthetic dataset written with `hdf5plugin.Bitshuffle(cname='lz4')`).
- **Injection:** rebuild hdf5plugin or the bitshuffle wheel from patched sources, or drop in a plugin `.so` via `HDF5_PLUGIN_PATH`.
- **License:** MIT-style (bitshuffle LICENSE; GitHub reports NOASSERTION).
- **Feasibility: Low (no port).** LZ4/zstd usually dominates `bslz4` decode time; the transpose share is unknown.

---

## Ranked demo candidates

1. **zfp → H5Z-ZFP / ADIOS2 / blosc2 (2D data).** The baseline matches serial libzfp, the kernels map one-to-one, and it is a drop-in `libzfp.so.1` rebuild. Caveat: only 1D/2D are ported, while most real users compress 3D.
2. **rubato → CamillaDSP (and moq-audio).** The orig matches upstream's AVX sinc path, and the swap is a `[patch.crates-io]` of a patched upstream clone. Caveats: no recorded opt numbers yet, CamillaDSP pins rubato 1.x and defaults to Quadratic (not specialized), and the FFT path is not like-for-like.
3. **wavelib → BrainFlow.** An exact path match (`setWTConv("direct")`, `dwt_per`/`dwt_sym`), a scalar-C baseline, vendored source, and a clean function boundary. Caveat: short signals give a small absolute end-to-end impact.

Not recommended yet: speexdsp (no optimized port, SSE and smallft mismatch); osclet and sonora (speedups are against scalar ports, while the upstreams already run AVX2/SSE2); alp (production engines do not use cwida's FFOR/FALP layout); fast_image_resize, openjph, and bitshuffle (no port, and upstreams are already SIMD-tuned).
