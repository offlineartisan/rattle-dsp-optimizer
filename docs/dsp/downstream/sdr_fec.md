# Downstream dependents: SDR / RF / GNSS / FEC group

Scope: volk, liquid_dsp, csdr, sdr_rs, futuredsp, pocketsdr (ledgers exist), plus mrtklib, labrador_ldpc, libcorrect, ft8_lib, aff3ct, reed_solomon_simd (inventory only).
Date of survey: 2026-12-21. Star counts come from the GitHub API on that date.

The sources used were: the `dsp_flow/<slug>/FLOW_LEDGER.md` files, the upstream clones, temporary shallow clones of GNU Radio, SDR++, CubicSDR, inspectrum, LuaRadio, quiet, rustradio and jketterl/csdr, GitHub API raw files and trees, GitHub code search, the crates.io reverse-dependency API, Arch `pacman -Sii`, the Debian sources API, the Arch PKGBUILDs, Repology and PyPI.

**Read this first: the C ABI.** None of our ports expose the upstream C ABI. The Rattle `.so` files export `<lib>_rattle_*_opt` symbols, or `liquid_opt_*` / `sdr_opt_*` for liquid_dsp and sdr_rs. Slices are lowered to `(ptr, len)` pairs, so `volk_rattle_mul_32fc_x2_opt(a_ptr, a_len, b_ptr, b_len, out_ptr, out_len, n)` does not match VOLK's `volk_32fc_x2_multiply_32fc(c, a, b, num_points)`. The pure-Rust backports live in `dsp_flow/<slug>/gedk_app/src/dsp.rs` and have no C ABI at all. Every swap therefore needs either a thin C adapter that maps the upstream signature onto our `(ptr, len)` form, or a patch to the upstream source.

---

### volk

- **Baseline check (critical).** Our "orig" is `dsp_flow/volk/gedk_app/orig_snapshot/dsp.rs`, a port of VOLK's **generic** protokernels. It uses `f32::mul_add` without the FMA target feature, which makes one `fmaf@PLT` call per element. That is why the ledger shows 6–21× gains. Dependents never run the generic kernels on x86. libvolk's dynamic dispatcher (`tmpl/volk_dynamic_dispatch.tmpl.c`, `__init_<kernel>`) picks the best protokernel for the CPU, or the one named in `~/.volk/volk_config` written by `volk_profile`. The candidates upstream @a22b6de:
  - `volk_32fc_x2_multiply_32fc`: `u/a_avx2_fma`, `avx`, `sse3`.
  - `volk_32fc_32f_dot_prod_32fc`: `a/u_avx512f`, `avx2_fma`, `avx`, `sse`.
  - `volk_32fc_x2_dot_prod_32fc`: `a/u_avx_fma`, `avx`, `sse3`.
  - `volk_32fc_x2_conjugate_dot_prod_32fc`: `avx`, `sse3`, `block`.
  - `volk_32fc_magnitude_32f`: `a/u_avx512f`, `avx`, `sse3`.
  - `volk_32fc_magnitude_squared_32f`: `avx`, `sse3`.

  Our Rattle opt is AVX2+FMA `f32x8`, the same ISA as or narrower than production. **The real speedup over production libvolk is unknown and is probably about 1×.** On `dot_32fc_32f`, the kernel behind every real-tap FIR in GNU Radio and SDR++, our opt is already 0.63× of our *scalar* orig. Before any dependent-level demo, add our kernels as VOLK protokernels and compare them head to head with `volk_profile`.
- **1. Distribution.** System shared library: Arch `libvolk` 3.3.0 (soname `libvolk.so.3.3`), Debian `volk` (3.3.0 in sid/forky, 3.2.0 in trixie), conda-forge/radioconda. GNU Radio also builds it from a submodule. The Rust binding is crates.io `volk` 0.2.2 (ThomasHabets/volk-rs), which links the system `.so`. Arch "Required By": gnuradio, gnuradio-osmosdr, gqrx, python-gnuradio, sigutils, suscan.
- **2. Dependents.**
  - **GNU Radio**: https://github.com/gnuradio/gnuradio (6.4k★, GPL-3.0). Dynamically linked to `libvolk.so`.
  - **SDR++**: https://github.com/AlexandreRouma/SDRPlusPlus (6.75k★, GPL-3.0). Dynamic link.
  - **gnss-sdr**: https://github.com/gnss-sdr/gnss-sdr (2.35k★, GPL-3.0). Dynamic link to libvolk, plus its own bundled `volk_gnsssdr`.
  - **gqrx**: https://github.com/gqrx-sdr/gqrx (3.7k★, GPL-3.0). Uses libvolk through GNU Radio blocks.
  - **LuaRadio**: https://github.com/vsergeev/luaradio (644★, MIT). Loads `libvolk` at runtime through LuaJIT FFI `ffi.load` and reads the dispatcher function pointers.
  - **SatDump**: https://github.com/SatDump/SatDump (2.65k★, GPL-3.0). Dynamic link; `src-core/common/dsp/filter/fir.cpp` calls `volk_32f_x2_dot_prod_32f_a` and allocates with `volk_malloc`. I did not confirm the complex-path call.
  - **rustradio**: https://github.com/ThomasHabets/rustradio (86★, MIT). Optional `volk` crate feature.
- **3. Hot-path match (verified by grep).**
  - GNU Radio:
    - `gr-filter/lib/fir_filter.cc` calls `volk_32fc_32f_dot_prod_32fc_a` (fir_filter_ccf, also used inside the pfb/freq_xlating filters) and `volk_32fc_x2_dot_prod_32fc_a` (fir_filter_ccc).
    - `fft_filter.cc` calls `volk_32fc_x2_multiply_32fc_a`.
    - `gr-blocks` `multiply_impl.cc` uses `volk_32fc_x2_multiply_32fc`; `complex_to_mag_impl.cc` uses `volk_32fc_magnitude_32f_u`; `complex_to_mag_squared_impl.cc` and `gr-digital` `corr_est_cc_impl.cc` use `volk_32fc_magnitude_squared_32f`.
    - Conjugate dot appears only in `adaptive_algorithm_nlms.h`.
  - SDR++:
    - `core/src/dsp/filter/fir.h`, `decimating_fir.h` and `multirate/polyphase_resampler.h` call `volk_32fc_32f_dot_prod_32fc` (real taps) or `volk_32fc_x2_dot_prod_32fc`.
    - `math/multiply.h` uses the multiply kernel; `demod/am.h` and `fm_if.h` use magnitude.
  - gnss-sdr: `pcps_acquisition.cc` and the other `pcps_*` acquisition blocks use `volk_32fc_x2_multiply_32fc` and `volk_32fc_magnitude_squared_32f`. Tracking runs `volk_gnsssdr` kernels, which we have not ported.
  - LuaRadio: `firfilter.lua` uses both dot-product kernels and `multiply.lua` uses `volk_32fc_x2_multiply_32fc_a`.
  - rustradio: `fft_filter.rs` uses `volk_32fc_x2_multiply_32fc_inplace`.
- **4. Offline workloads.**
  - GNU Radio `gr-filter/examples/benchmark_filters.py` runs `fir_filter_ccc` (256 taps by default) and `fft_filter_ccc` from a null source through `head`. A custom headless flowgraph of file_source → fir_filter_ccf → complex_to_mag → null_sink is easy to add.
  - LuaRadio's `benchmarks/luaradio_benchmark.lua` (FIRFilter, Multiply and others; set `LUARADIO_DISABLE_FFTW3F=1` so the FIR does not take the FFT path) and `benchmarks/gnuradio_benchmark.py` (the same block set in GNU Radio).
  - gnss-sdr: `tests/benchmarks/benchmark_pcps_grid.cc`, and the file-source receiver on the public CTTC dataset `2013_04_04_GNSS_SIGNAL_at_CTTC_SPAIN` (SourceForge, used in gnss-sdr's "first position fix" guide).
  - `volk_profile` itself, for the kernel-level comparison.
- **5. Injection.** The best option is to rebuild libvolk with the same soname and new protokernels, for example `volk_32fc_x2_multiply_32fc_u_rattle` tagged `avx2 fma`, each a thin wrapper over our `(ptr, len)` exports. Select them per kernel through `volk_config` (`VOLK_CONFIGPATH`) without touching any dependent. An LD_PRELOAD shim also works: `volk_<k>`, `volk_<k>_a` and `volk_<k>_u` are writable global function pointers in libvolk, so a constructor can overwrite them. Our port has no VOLK ABI today.
- **6. License.** VOLK is LGPL-3.0, so a patched libvolk must ship with its modified source under LGPL. A separate preload shim is cleaner. GNU Radio, SDR++, gnss-sdr, gqrx and SatDump are GPL-3.0; LuaRadio and rustradio are MIT.
- **7. Feasibility: Medium.** The injection is easy and the offline workloads already exist. The expected gain over production AVX/AVX-512 protokernels is about 1×, and likely below 1× for `dot_32fc_32f`. The kernels' share of dependent runtime is unknown and needs profiling; FIR dot products usually dominate in GNU Radio and SDR++ channel filters.

### liquid_dsp

- **Baseline check.** Our "orig" (`orig_snapshot/dsp.rs`) is a scalar, strictly ordered Rust port, comparable to liquid's `dotprod_*_execute_port`. Production depends on how the library was built:
  - The upstream default (CMake `ENABLE_SIMD=ON`, `FIND_SIMD=ON`) on 1.8.x selects `_execute_avx512`, `_avx` or `_sse` at runtime. The oracle manifest records `dotprod_detect: AVX512` on this machine.
  - **Debian liquid-dsp 1.8.4 builds with `-DENABLE_SIMD=OFF -DFIND_SIMD=OFF`**, so Debian and Ubuntu dependents run the portable scalar dotprod. That matches our baseline.
  - Arch 1.7.0 ships two builds, a generic `liquid-dsp` and a `liquid-dsp-sse4.1` package.

  NCO/VCO mixing and the PLL have no SIMD path in any build, so their baseline matches everywhere. We never benchmarked against libliquid's AVX-512 dotprod; it was checked for correctness only, to ≤1.67e-6.
- **1. Distribution.** System shared library: Debian `libliquid` 1.8.4 in sid/forky and 1.7.0 in trixie; Arch `liquid-dsp` 1.7.0, whose only "Required By" entry is inspectrum. Also a PyPI wheel, `liquid-dsp` 1.8.4 (I did not check its SIMD flags). Vendored copies exist too: quiet uses its own fork, and CubicSDR vendors a build for Windows.
- **2. Dependents.**
  - **CubicSDR**: https://github.com/cjcliffe/CubicSDR (2.3k★, GPL-2.0). Dynamic link.
  - **inspectrum**: https://github.com/miek/inspectrum (2.57k★, GPL-3.0). Dynamic link.
  - **LuaRadio**: https://github.com/vsergeev/luaradio (644★, MIT). LuaJIT FFI `ffi.load("liquid" | "libliquid.so.2d" | "libliquid.so.1d")`.
  - **quiet**: https://github.com/quiet/quiet (C library). Requires the `quiet/liquid-dsp` devel-branch fork, so it is not a drop-in target.
- **3. Hot-path match.**
  - CubicSDR: `nco_crcf_mix_down`/`mix_up`/`step` (our `nco_mix_*`), `nco_crcf_pll_step` (our `nco_pll`), `msresamp_crcf`/`msresamp_rrrf` (internally `resamp2` halfband stages plus `resamp_*` on `firpfb`, which uses `dotprod_*`), `firfilt_rrrf`, `freqdem`, `firhilbf` and `iirfilt_crcf`. Coverage is good.
  - inspectrum: `firfilt_crcf_execute` (uses `dotprod_crcf`) and `nco_crcf_mix_block_down`. Both are covered.
  - LuaRadio: `firfilt_crcf_execute_block` (uses `dotprod_crcf`) when VOLK is disabled, and `nco_crcf_mix_block_up` with `LIQUID_VCO` in `frequencytranslator.lua` (our `vco_mix_up`, only 1.05–1.14×).
- **4. Offline workloads.** The best is LuaRadio's `benchmarks/luaradio_benchmark.lua` with `LUARADIO_DISABLE_VOLK=1 LUARADIO_DISABLE_FFTW3F=1` (FIRFilterBlock with complex input and real taps, FrequencyTranslatorBlock). It needs no hardware and no dataset. CubicSDR and inspectrum are GUI-only and have no headless benchmark. liquid's own `benchmark/` suite is useful as a sanity check but is not a dependent.
- **5. Injection.** Rebuild libliquid from patched source with the same soname, routing `dotprod_crcf_execute_*`, `dotprod_cccf_execute_*`, `nco_crcf_mix_block_*` and the resamp2/firpfb inner loops to our kernels. A new `_execute_rattle` runtime method in `dotprod.proto.c` fits naturally. LD_PRELOAD of `dotprod_crcf_execute` is possible, because intra-library calls go through the PLT by default, but the opaque `struct dotprod_crcf_s` layout (`h`, `n`, `execute`) is version-specific. Our ABI (`liquid_opt_dotprod_crcf_batch(h, x_flat, y)` with slice pairs) does not match.
- **6. License.** liquid-dsp is MIT, so there is no redistribution issue for a patched library. LuaRadio is MIT; inspectrum is GPL-3.0; CubicSDR is GPL-2.0.
- **7. Feasibility: High** for LuaRadio against a scalar-built libliquid, which reproduces the Debian configuration. It is Medium against a SIMD-built libliquid, where our 3–4× dotprod gain would shrink, possibly to about 1×. The kernels' share of runtime in the LuaRadio FIR benchmark is likely large, because that benchmark is a chain of FIR blocks, but this needs profiling.

### csdr

- **Baseline check.** Two separate projects share the name:
  - **ha7ilm/csdr**, now redirected to https://github.com/simonyiszk/csdr (582★, last push 2024). This is our upstream @6ef2a74 from 2019. Its production build is `-O3 -ffast-math` plus `-msse*` (Makefile `PARAMS_LOOPVECT`/`PARAMS_SSE`), so gcc auto-vectorizes and reassociates the `fir_decimate_cc` tap loops. Our "orig" is strictly ordered, 0-ULP scalar Rust, which makes the ledger's 3–4.6× `fir_decim4` gain larger than it would be against a real `-ffast-math` build.
  - **jketterl/csdr**: https://github.com/jketterl/csdr (70★, GPL-3.0, C++ rewrite, version 0.18.2). This is what every distro packages today (Repology: AUR, Guix, Nix 0.18.2) and what OpenWebRX 1.x/OpenWebRX+ use, through `pycsdr`. Its algorithms differ from ours:
    - `FmDemod::process` uses `std::arg` (atan2), not the quadri discriminator.
    - `DcBlock` is a different IIR from `fastdcblock_ff`.
    - `FirDecimate` uses `SparseView` over `FirFilter`.
    - It compiles with `-ffast-math -mfpmath=sse` and has ifunc detection.

    Only `WfmDeemphasis` matches our kernel algorithmically, and we measured no gain on it (0.98×).
- **1. Distribution.** ha7ilm: built from source as `libcsdr.so.0.15` plus the `csdr` CLI (openSUSE and SlackBuilds still ship 0.15). jketterl: distro packages and `pycsdr` Python bindings.
- **2. Dependents.**
  - **OpenWebRX (legacy)**: https://github.com/ha7ilm/openwebrx (1,065★, AGPL-3.0, **archived**). It runs `csdr` CLI pipes from `csdr.py`.
  - **qtcsdr**: https://github.com/ha7ilm/qtcsdr (321★, last push 2018). Uses CLI pipes.
  - **OpenWebRX / OpenWebRX+** (jketterl/openwebrx 1,355★; luarvique/openwebrx 674★, AGPL-3.0, active). These use jketterl csdr through pycsdr, so they are **not a match**.
- **3. Hot-path match.** The legacy OpenWebRX chain is `csdr shift_addition_cc | csdr fir_decimate_cc … HAMMING | csdr bandpass_fir_fft_cc | … | csdr fmdemod_quadri_cf | … | csdr fastdcblock_ff`. It matches 3 of our 4 kernels exactly. The csdr README's WFM example adds `deemphasis_wfm_ff`. Modern OpenWebRX does not call our kernels.
- **4. Offline workload.** A csdr CLI pipeline over a recorded `u8` IQ file, for example `cat rec.u8 | csdr convert_u8_f | csdr shift_addition_cc -0.085 | csdr fir_decimate_cc 10 0.05 HAMMING | csdr fmdemod_quadri_cf | csdr fractional_decimator_ff 5 | csdr deemphasis_wfm_ff 48000 50e-6 | csdr convert_f_s16 > /dev/null` (README lines 66–95). It needs any RTL-SDR FM capture; I did not identify a specific public file. jketterl csdr has a `csdr benchmark` subcommand (`src/lib/benchmark.cpp`) that runs `FirDecimate`.
- **5. Injection.** Rebuild `libcsdr.so.0.15` from patched `libcsdr.c`, keeping the same soname. The `csdr` CLI links it dynamically, so the swap is drop-in at the `.so` level. Our ABI (`csdr_rattle_fir_decimate_cc_opt` with slice pairs) does not match.
- **6. License.** `libcsdr.c`, which holds all 4 kernels, is BSD-3; `libcsdr_gpl.c` is GPL-3. jketterl csdr is GPL-3 and OpenWebRX is AGPL-3.
- **7. Feasibility: Medium-Low.** The mechanics are easy (CLI plus a `.so` swap), but the only matching dependents are archived or legacy, and the baseline should be rebuilt with upstream's `-O3 -ffast-math` flags before claiming any gain. In WFM pipelines, `fir_decimate_cc` is likely the dominant stage; this needs profiling.

### sdr_rs

- **Baseline check.** Upstream is pure Rust with no SIMD and no target-cpu flags, so our orig matches what dependents run. The ledger's 5.6× on `fir_f32_63t_65k` is therefore a genuine improvement over production. The orig p99 numbers are very noisy (9.2 ms median against 53 ms p99).
- **1. Distribution.** crates.io `sdr` 0.7.0 (33k total downloads, 183 recent). The upstream repo was last pushed in 2020.
- **2. Dependents.** crates.io lists **0** reverse dependencies. GitHub code search found:
  - **decodfm**: https://github.com/lesha108/decodfm (7★, last push 2024-05). Uses `sdr = "0.7.0"`. Verified.
  - **SignalProcessingTool**: https://github.com/ghazalfa/SignalProcessingTool (1★). Uses `sdr = "0.7.0"`. Verified, but trivial.

  The other hits were false positives (for example `rtl-sdr = …`).
- **3. Hot-path match.** decodfm's `src/main.rs` builds `FIR::<f32>::lowpass(89, 0.12)` twice and `FIR::<f32>::lowpass(60, 0.25)`, which matches our `opt_fir_f32_linear`. It does not use CIC, FMDemod or AGC.
- **4. Offline workload.** None. decodfm processes live 12 kHz IF audio from an ICOM radio. A workload would have to be a recorded WAV run through a small harness.
- **5. Injection.** `[patch.crates-io] sdr = { path = "<fork with backported FIR>" }`. The pure-Rust backport needs no C ABI.
- **6. License.** MIT.
- **7. Feasibility: Low.** Effectively no real dependents. The kernel gain is real, but the FIR's share of decodfm's runtime is unknown and probably high.

### futuredsp

- **Baseline check.** Upstream `crates/futuredsp` is pure Rust. `fir_kernel_core` uses BATCH-output register blocking and relies on autovectorization. FutureSDR builds with nightly and sets no x86 `target-cpu` (`.cargo/config.toml` has only wasm flags), so production code is SSE2 x86-64. Our orig is a 0-ULP port of that code (Stage 2: 49/49 goldens), so **the baseline matches production**. The ledger shows Stages 3–6 as `pending`, and `docs/dsp/CONVERSION_TRACKER.md` says `stages3_6_in_progress`. `prototypes/futuredsp/opt` already exports `futuredsp_rattle_*_opt`, but **no speedup has been measured yet**. Compare against a `RUSTFLAGS=-Ctarget-cpu=native` build as well, because AVX2 autovectorization may close much of the gap.
- **1. Distribution.** crates.io `futuredsp` 0.10.0 (45k downloads, 6.3k recent). Inside the FutureSDR workspace it is a path dependency (`futuredsp = { path = "crates/futuredsp" }`).
- **2. Dependents.**
  - **FutureSDR**: https://github.com/FutureSDR/FutureSDR (497★, Apache-2.0). Its blocks in `src/blocks/fir.rs`, `xlating_fir.rs`, `iir.rs`, `pfb/{channelizer,synthesizer,arb_resampler}.rs` use futuredsp. crates.io lists `futuresdr` as the only reverse dependency.
  - **fsdr-blocks**: https://github.com/FutureSDR/fsdr-blocks (13★). Uses futuredsp through futuresdr.
  - FutureSDR's examples (adsb, ssb, fm-receiver, lora, m17, keyfob) use `FirBuilder` and `Fir`.
- **3. Hot-path match.** FutureSDR's `perf/fir/fir.rs` builds `Fir::new(FirFilter::<f32,f32,Vec<f32>>::new(taps))` with 64 random taps, which is exactly our `futuredsp_rattle_fir_real_opt`. `examples/ssb/receive.rs` uses `FirBuilder::resampling::<Complex32,Complex32>` (our `resamp_*`). `examples/adsb` uses `FirBuilder` with decimation (our `decim_*`).
- **4. Offline workloads.**
  - `perf/fir`: N pipes × M stages of a 64-tap FIR from `NullSource` to `NullSink`, under the flow, smol and local schedulers. It also includes `fir_rand_flowgraph.cpp`, a GNU Radio counterpart, so FutureSDR+our FIR can be compared against GNU Radio+VOLK.
  - `examples/ssb/receive.rs` and `examples/adsb` take a `FileSource` and a file argument; they need an IQ recording, and I did not identify a public file.
- **5. Injection.** Replace `crates/futuredsp/src/fir.rs` (and the decimating and polyphase files) with the backport, or use `[patch.crates-io] futuredsp = { path = … }` for external users of `futuresdr`. The pure-Rust backport needs no ABI.
- **6. License.** Apache-2.0, with no copyleft concerns.
- **7. Feasibility: High** for the mechanics and the baseline match. The expected gain is unknown until Stage 4/5 runs. In `perf/fir` the FIR kernel should be most of the runtime, since there are no other blocks, though scheduler overhead matters at small buffers.

### pocketsdr

- **Baseline check (critical).** Our oracle was built with `simd_mode: scalar` and our FFT is a self-written Stockham. Production upstream differs:
  - `lib/build/libsdr.mk` defaults to **`USE_AVX2 ?= 1`** (`-DAVX2 -mavx2 -mfma`), with optional `USE_AVX512=1` adding VNNI.
  - `src/sdr_func.c` has hand-written AVX2/AVX-512 paths: `mix16_avx2`, `corr_fused`, `dot_IQ_code_acc` with `dot_u8s8` VNNI, and `sdr_cpx_mul`.
  - FFTs go through PocketFFT or FFTW.

  Our gains of 1.1–1.7× over a scalar baseline will likely be **below 1×** against the default AVX2 build. The current upstream also uses fused, LUT-based mixing and correlation on packed `cpx8`/`cpx16` data, which is structurally different from our separate `dot_iq_code` and `cpx_mul_scale`.
- **1. Distribution.** Standalone repo with no packages. It builds `libsdr.so`/`.a`, which the C apps (`app/pocket_trk`, `pocket_acq`, …) link and the Python scripts in `python/` load through ctypes.
- **2. Dependents.** I verified no external library dependents. The consumers are PocketSDR's own apps: https://github.com/tomojitakasu/PocketSDR (554★, active).
- **3. Hot-path match.** `src/sdr_ch.c` calls `sdr_corr_std`, `sdr_corr_std2`, `sdr_mix_carr`, `sdr_search_code`/`sdr_search_code_dft` and `sdr_res_code`. The names match our ports, but production uses the SIMD-fused variants.
- **4. Offline workload.** `python3 python/pocket_acq.py sample/L1_20211125_004000_12MHz_I.bin -f 12 -fi 3 -sig L1CA -prn 1-32 -np` (README line 567). Sample IQ files are in the repo's `sample/` directory (`L1_20211202_084700_4MHz_IQ.bin` and others). `pocket_trk` can also read a file; I did not check its exact flags.
- **5. Injection.** Rebuild `libsdr.so` with patched `sdr_func.c`; the Python scripts pick it up through ctypes. Our ABI does not match.
- **6. License.** BSD-2-clause in the RTKLIB style.
- **7. Feasibility: Low.** There are no third-party dependents, and the scalar-vs-AVX2 baseline mismatch probably erases the gain. Correlation and mixing do dominate tracking time.

### mrtklib

- No ledger, so this is an inventory only. It is a GNSS PPP/RTK positioning library (C11), not DSP.
- **1. Distribution.** CMake library plus the `mrtk` CLI (`packaging/` exists). No distro packages were found.
- **2. Dependents.** None verified. The only consumer is its own app: https://github.com/h-shiono/MRTKLIB (111★, BSD-2, active).
- **3. Worth porting.** `matmul`, `matinv` and `filter()` (Kalman update) in `src/core/mrtk_mat.c`, and `lambda()` (ambiguity search) in `src/pos/mrtk_lambda*`. **Caveat:** when a system LAPACK/BLAS is found (`-DLAPACK`, CMakeLists line 175), `matmul` and `matinv` go to `dgemm`/`dgetrf`. The scalar internal path is only the fallback. The matrices are small (tens to hundreds of states).
- **4. Offline workload.** ctest regression suites with in-repo data (`tests/data`, 117 MB: claslib, has, igs, …) run `mrtk post` offline.
- **5. Injection.** Rebuild with patched source.
- **6. License.** BSD-2.
- **7. Feasibility: Low**, with no external dependents. The Kalman and LAMBDA share of `mrtk post` runtime is unknown and needs profiling.

### labrador_ldpc

- No ledger, so this is an inventory only.
- **1. Distribution.** crates.io `labrador-ldpc` 1.2.1 (31.5k downloads, 15.7k recent), plus a C API under `capi/`. Pure scalar Rust, `no_std`.
- **2. Dependents.**
  - **ham-cats** (crates.io, normal dependency): https://gitlab.scd31.com/cats/ham_cats. This is the CATS packet-radio protocol; 5.6k downloads, 0 reverse dependencies of its own.
  - **dnacodec-core** (dev-dependency only): https://github.com/wowinter13/dnacodec-rs.

  I could not identify the source of the high recent download count.
- **3. Worth porting.** `LDPCCode::decode_ms` (normalized min-sum, generic over i8/i16/f32 LLRs) in `src/decoder.rs:347`, and `decode_bf` at line 243. Check-node min-sum is SIMD-friendly.
- **4. Offline workload.** The crate's own `benches/decode.rs`. The ham-cats test suite exercises encode and decode.
- **5. Injection.** `[patch.crates-io]`.
- **6. License.** MIT.
- **7. Feasibility: Low.** The dependent base is tiny and mostly embedded.

### libcorrect

- No ledger, so this is an inventory only.
- **Production path.** The generic `correct_convolutional_*` Viterbi is scalar (`src/convolutional/decode.c`). An SSE4.1 variant, `correct_convolutional_sse_*`, is a separate API that callers have to opt into; goestools does. Reed-Solomon (`src/reed-solomon/{decode,polynomial}.c`) is scalar log/antilog table code with no SIMD.
- **1. Distribution.** Mostly vendored copies or git submodules; there is no Debian or Arch package. The upstream is https://github.com/quiet/libcorrect (446★, BSD-3).
- **2. Dependents.**
  - **libcimbar**: https://github.com/sz3/libcimbar (6.6k★, MPL-2.0). Vendored at `src/third_party_lib/libcorrect`; `src/lib/encoder/ReedSolomon.h` calls `correct_reed_solomon_encode`/`_decode`.
  - **SatDump**: https://github.com/SatDump/SatDump (2.65k★, GPL-3.0). Vendors only the RS part (`src-core/libs/correct/reed-solomon/*`); `src-core/common/codings/reedsolomon/reedsolomon.cpp` calls `correct_reed_solomon_decode`. Its Viterbi is its own code.
  - **goestools**: https://github.com/pietern/goestools (427★, BSD-2). Git submodule of `pietern/libcorrect`. `src/decoder/viterbi.h` uses `correct_convolutional_sse_decode_soft` (r=1/2, K=7) when SSE is available, and `reed_solomon.cc` uses `correct_reed_solomon_decode` (CCSDS).
  - **SDR++**: https://github.com/AlexandreRouma/SDRPlusPlus. Vendored at `core/libcorrect`; used by the RyFi, M17 and falcon9 decoder modules.
- **3. Worth porting.** RS decode (syndrome computation, Berlekamp–Massey and Chien search in `reed-solomon/decode.c` and `polynomial.c`; split-table GF(2^8) multiplies with pshufb would help), and the Viterbi add-compare-select inner loop (`convolutional_decode_inner` / `metric.c`, already covered by the SSE variant for goestools).
- **4. Offline workloads.**
  - libcimbar's `cimbar` CLI encodes and decodes image files offline, but the RS share is likely small next to OpenCV image work.
  - SatDump's CLI offline pipelines over recorded baseband or soft symbols (CCSDS RS for Metop, FengYun and others). A public recording is needed; I did not verify one.
  - goestools `src/decoder/packetdump.cc` and related tools work on recorded data, but I did not verify that path.
- **5. Injection.** Vendored-file replacement and rebuild in each dependent; no shared library exists to swap.
- **6. License.** libcorrect is BSD-3. SatDump and SDR++ are GPL-3, libcimbar is MPL-2.0, goestools is BSD-2.
- **7. Feasibility: Medium** for SatDump RS once a dataset is found. The RS share of runtime is unknown.

### ft8_lib

- No ledger, so this is an inventory only. Production is the same scalar C at `-O3` everywhere, so a port's baseline would match production.
- **1. Distribution.** Vendored source copies and git submodules; there are no packages. Upstream is https://github.com/kgoba/ft8_lib (309★, MIT).
- **2. Dependents.**
  - **KiwiSDR**: https://github.com/jks-prv/KiwiSDR (103★). Vendored at `extensions/FT8/ft8_lib`.
  - **PortaPack Mayhem**: https://github.com/portapack-mayhem/mayhem-firmware (5.6k★, GPL-3.0). Vendored at `firmware/baseband/ft8_lib`. This is ARM Cortex-M firmware, so x86 results do not apply.
  - **rtlsdr-ft8d**: https://github.com/Guenael/rtlsdr-ft8d (47★). Git submodule; a Linux CLI.
  - **AetherSDR**: https://github.com/aethersdr/AetherSDR (280★, GPL-3.0). Vendored at `tools/ft8-agent/ft8_lib`; desktop.
  - **UA3REO-DDC-Transceiver**: https://github.com/XGudron/UA3REO-DDC-Transceiver (208★). STM32 firmware, vendored.
  - Code search also found sbitx/zbitx, pico_ft8_xcvr and x6100_gui, all embedded ARM.
- **3. Worth porting.** `monitor_process` (Hann window, `kiss_fftr` and magnitude-to-dB waterfall in `common/monitor.c`), `ft8_sync_score`/`ftx_find_candidates` (in `ft8/decode.c`), `ft8_extract_likelihood`, and `bp_decode`/`ldpc_decode` with `fast_tanh`/`fast_atanh` (in `ft8/ldpc.c`).
- **4. Offline workload.** `decode_ft8` over the 27 WAV files in `test/wav/` that ship with the upstream (each has a reference `.txt`). No hardware is needed.
- **5. Injection.** Vendored-file replacement.
- **6. License.** MIT, with kiss_fft BSD-3. Dependents carry their own licenses (GPL-3 for Mayhem and AetherSDR).
- **7. Feasibility: Medium-Low.** The offline workload is easy and the baseline matches, but most dependents are ARM microcontrollers where an x86 port does not apply. The LDPC versus FFT split is unknown and needs profiling.

### aff3ct

- No ledger, so this is an inventory only. **Production is already SIMD** through MIPP (SSE/AVX2/AVX-512/NEON, intra- and inter-frame) when built with `-march=native`, so headroom for a port is limited.
- **1. Distribution.** CMake static or shared library, usually pulled in as a git submodule. No distro package was found. Upstream is https://github.com/aff3ct/aff3ct (621★, MIT).
- **2. Dependents.**
  - **py_aff3ct**: https://github.com/aff3ct/py_aff3ct (17★). Python bindings.
  - **dvbs2**: https://github.com/aff3ct/dvbs2 (40★). DVB-S2 transceiver.
  - **streampu**: https://github.com/aff3ct/streampu (22★). The runtime, which is a dependency of aff3ct rather than a dependent.
  - **my_project_with_aff3ct**: https://github.com/aff3ct/my_project_with_aff3ct (19★). Template project.

  All four are from the aff3ct organization; I verified no independent third-party dependent.
- **3. Worth porting.** The LDPC horizontal-layered decoders (`Decoder_LDPC_BP_horizontal_layered` with the MS/NMS/SPA update rules), polar `Decoder_polar_SC_fast_sys`, and turbo `Decoder_RSC_BCJR_*`.
- **4. Offline workload.** The `aff3ct` simulator CLI (BER/FER Monte Carlo, for example `aff3ct -C LDPC …`) is a self-contained benchmark. dvbs2 has transmit and receive simulation, though I did not verify its offline mode.
- **5. Injection.** Rebuild with patched source.
- **6. License.** MIT.
- **7. Feasibility: Low.** There are no independent dependents and the production path is already SIMD.

### reed_solomon_simd

- No ledger, so this is an inventory only. **Production is already SIMD.** `engine_default.rs` detects at runtime and dispatches to `engine_avx2.rs`, `engine_ssse3.rs` or `engine_neon.rs`, all built on the Leopard GF(2^16) FFT. There is **no AVX-512, GFNI or VBMI engine**, which is the only obvious headroom on this CPU.
- **1. Distribution.** crates.io `reed-solomon-simd` 3.1.0 (2.89M downloads, 833k recent). 14 published reverse dependencies on crates.io. Upstream is https://github.com/AndersTrier/reed-solomon-simd (102★, MIT AND BSD-3-Clause).
- **2. Dependents.**
  - **rustfs**: https://github.com/rustfs/rustfs (37.4k★, Apache-2.0). `reed-solomon-simd = "3.1.0"` in the workspace; used by `crates/ecstore` erasure coding.
  - **Walrus**: https://github.com/MystenLabs/walrus (456★, Apache-2.0). `reed-solomon-simd = "3.1.0"`; used by `walrus-core/src/encoding`.
  - **espresso-network**: https://github.com/EspressoSystems/espresso-network (198★). Uses a git fork pinned to a revision.
  - **celestia-rs**: https://github.com/celestiaorg/celestia-rs. Has a profile override for the crate; I did not confirm the call site.
  - **saorsa-fec** (crates.io, 10.7k downloads).
- **3. Worth porting.** `engine_avx2.rs`: the FFT/IFFT butterflies (`fft_butterfly_partial` and the two-layer variants), `mul_add` via `_mm256_shuffle_epi8` table lookups, `formal_derivative`, `eval_poly`, and the Walsh–Hadamard transform `fwht.rs` (decoder error locator). An AVX-512BW or GFNI engine is the realistic optimization target; a scalar-baseline port would show nothing.
- **4. Offline workloads.** rustfs `crates/ecstore/benches/erasure_benchmark.rs` and `comparison_benchmark.rs` (criterion). Walrus `crates/walrus-core/benches/basic_encoding.rs` and `blob_encoding.rs` (criterion). The upstream `benches/benchmarks.rs`. No dataset is needed.
- **5. Injection.** `[patch.crates-io] reed-solomon-simd = { path = "<fork with new engine>" }` with no change to the dependents. The `Engine` trait is a clean place to plug in.
- **6. License.** MIT AND BSD-3-Clause; dependents are Apache-2.0.
- **7. Feasibility: High for injection and workloads, but there is no port yet.** The gain depends on beating a hand-written AVX2 engine. In rustfs and Walrus encoding benchmarks the RS share is unknown; Walrus also hashes (blake2b/Merkle), so it needs profiling.
