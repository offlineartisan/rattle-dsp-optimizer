# Downstream dependents: biomedical, seismic, instrumentation, imaging, astronomy

Scope: pan_tompkins, wfdb_gqrs, brainflow, obspy_signal, scopehal_filters, arrus_das, radar_toolkit, silent_ear, tomopy_libtomo, dmt.
Date of survey: 2026-12-21. Popularity figures are GitHub stars and ecosyste.ms PyPI/conda-forge counts fetched that day.

## Cross-cutting findings

- **No port exports the upstream C ABI.** Every bridge `.so` exports renamed, block-oriented symbols (`obspy_rattle_stalta_sq_opt`, `brainflow_opt_tdf2_4ch_cascade4_simd`, `gqrs_rattle_sm_block_opt`, `pt_opt_process_block`, `sh_rattle_fir_filter_f32_opt`, ...). None matches upstream names or signatures such as `stalta(const headS*, const double*, double*)`, `perform_bandpass(double*, int, int, double, double, int, int, double)`, `PT_StateMachine(int16)` or `gqrs`'s lazy per-sample `sm()/qf()`. Every dependent-level demo needs a shim: a C-ABI wrapper with upstream names, built into a replacement library or monkeypatched in.
- **"orig" is a Rust port, not the shipped binary.** Example: ObsPy `stalta.c` calls `pow(x,2)` 7 times, and the Rust "orig" calls glibc `pow` for each. The published ObsPy 1.5.2 Linux packages (GCC 14.2 and 15.3, checked with `objdump` on 2026-12-22) fold every `pow` in `stalta.c` and `recstalta.c` to `x*x`, although GCC 16.2.1 at its default flags does not. The 3.0x `stalta` gain does not exist against the shipped library. Each ledger speedup must be re-measured against the upstream-compiled library before anyone claims an end-to-end number.
- **Ledger e2e can already be flat.** In `wfdb_gqrs`, `e2e_beats_only` is 0.98x because the per-sample state machine dominates. In `silent_ear`, `e2e_rms_plus_detector` is 1.26x.

---

### pan_tompkins

- **Distribution:** none. A single-file C library (`PanTompkins.c/.h`) in https://github.com/hooman650/Pan-Tompkins-FixedPoint (36 stars, 17 forks, last push 2022). Users copy the file into embedded or MCU projects. It is not on PyPI, conda-forge or crates.io.
- **Dependents:** none notable. The only consumers are vendored copies in forks and hobby firmware, and nothing has visible traction. The nearest real ecosystem users of the same algorithm:
  - **sleepecg**, https://github.com/cbrnr/sleepecg (144 stars, about 30k downloads/month): `sleepecg.detect_heartbeats(ecg, fs, backend="c")` is a Pan-Tompkins derivative. It does `scipy.signal.sosfiltfilt` bandpass, then a C extension `sleepecg._heartbeat_detection._squared_moving_integration` and `_thresholding`. It ships PyPI wheels.
  - **NeuroKit2**, https://github.com/neuropsychology/NeuroKit (2.5k stars, 130k downloads/month): `ecg_findpeaks(method="pantompkins1985")` → `_ecg_findpeaks_pantompkins`. It is pure NumPy: `np.diff`, squaring, `_ecg_findpeaks_MWA`, then a Python `_ecg_findpeaks_peakdetect` loop copied from py-ecg-detectors.
  - **py-ecg-detectors**, https://github.com/berndporr/py-ecg-detectors (392 stars): `Detectors.pan_tompkins_detector`, pure Python/NumPy. GPL-3.0.
- **Hot-path match:** none of these uses the fixed-point Q-format LP/HP/derivative/MVA chain or the integer threshold machine we ported. sleepecg's `_squared_moving_integration` plus `_thresholding` is closest in structure (moving-window integrator plus adaptive threshold), but it runs on f64 after scipy filtering, so our exact-integer kernels would need a float re-port.
- **Offline workload:** MIT-BIH Arrhythmia DB (https://physionet.org/content/mitdb/, about 100 MB). Note that the upstream filter coefficients assume Fs=200 Hz and mitdb is 360 Hz, so resampling or a coefficient change is needed. sleepecg ships its own detector benchmark on mitdb, ltdb and GUDB (`sleepecg` repo, `examples/benchmark`), which is the most credible end-to-end harness.
- **Injection:** for upstream, recompile the vendored `PanTompkins.c` with `PT_StateMachine` replaced by a per-sample wrapper. That forfeits our block/tile gains, because upstream's API takes one sample per call. For sleepecg, add a backend or replace `_heartbeat_detection` (a Python C extension) with a module that exports the same two functions. Monkeypatching `sleepecg.heartbeats._squared_moving_integration` is the simplest route. Our port exposes neither ABI.
- **License:** upstream MIT. sleepecg BSD-3-Clause, NeuroKit2 MIT, py-ecg-detectors GPL-3.0.
- **Feasibility: Low.** The upstream has no dependents. The ecosystem detectors are float-based, so our integer kernels don't map 1:1. In sleepecg, the C detector part is probably a minority next to `sosfiltfilt`, but that is unknown and needs profiling.

### wfdb_gqrs

- **Distribution:** WFDB Software Package (C, GPL-2.0 apps / LGPL-2.0 lib), source tarball from PhysioNet (https://physionet.org/content/wfdb/) and https://github.com/bemoody/wfdb (70 stars). Repology lists only `rpmsphere` (10.5.24), so it is essentially build-from-source. It is not on conda-forge as C (conda-forge `wfdb` is the Python package). The MATLAB/Octave toolbox bundles native WFDB binaries.
- **Dependents of the C `gqrs`:**
  - **WFDB Toolbox for MATLAB/Octave**, https://github.com/ikarosilva/wfdb-app-toolbox and https://physionet.org/content/wfdb-matlab/0.10.0/: `gqrs.m` wraps the native `gqrs` binary through a Java/JVM system call with stdin/stdout pipes. It needs MATLAB or Octave.
  - **ECG-kit** (MATLAB, https://physionet.org/content/ecgkit/): can invoke the WFDB `gqrs` binary as one QRS detector.
  - PhysioNet Challenge baselines and scripts shell out to `gqrs -r rec`.
- **wfdb-python (`wfdb` on PyPI) does NOT use the C gqrs.** https://github.com/MIT-LCP/wfdb-python (869 stars, about 525k downloads/month, MIT). `src/wfdb/processing/qrs.py` has `class GQRS` with `sm()`, `qf()`, `gqrs()`, `peaktype()` and `find_missing()`, a pure-Python, per-sample port of `gqrs.c` called through `wfdb.processing.gqrs_detect`. The wheel is `py3-none-any`. Its top dependents (braindecode, sleepecg, PyHealth, torch-ecg, vitaldb) use wfdb-python for record I/O, not for `gqrs_detect`.
- **Hot-path match:** C `gqrs` evaluates `sm()`/`qf()` lazily per sample through `at()`/ring buffers driven by `getvec`, and the ledger shows e2e is dominated by the `run_pass` state machine (0.98x). Our block kernels `gqrs_rattle_sm_block_opt`/`qf_block_opt` don't map onto the lazy per-sample structure without restructuring `gqrs.c`. Against wfdb-python's pure-Python `GQRS.sm/qf`, any native kernel would win by orders of magnitude. That speedup comes from Python → native, not from our optimization.
- **Offline workload:** `gqrs -r 100 -a gqrs` over all 48 MIT-BIH records (https://physionet.org/content/mitdb/1.0.0/), plus `bxb` for accuracy. Alternatively, `wfdb.processing.gqrs_detect` on `wfdb.rdrecord('100')`.
- **Injection:** rebuild `app/gqrs.c` with patched `sm()`/`qf()` (static functions, so the binary must be recompiled; LD_PRELOAD is impossible). For wfdb-python, monkeypatch `wfdb.processing.qrs.GQRS` or `gqrs_detect` with a native implementation, which requires porting the whole state machine, not just the two kernels.
- **License:** WFDB library LGPL-2.0+, `gqrs.c` app GPL-2.0+, so a patched binary must stay GPL. wfdb-python is MIT.
- **Feasibility: Low.** Our own ledger shows ~1.0x end-to-end for C gqrs. A wfdb-python demo would be dramatic but misattributed (interpreter removal).

### brainflow

- **Distribution:** PyPI `brainflow` 5.24.0 is a single `py3-none-any` wheel that bundles prebuilt native libraries in `brainflow/lib/` (`libDataHandler.so`, `libBoardController.so`, ...). Also Maven/JAR (Java binding through JNA, with the library unpacked from the jar), NuGet, Julia, R, Rust and Node bindings. Nix and xrepo package it, conda-forge does not. ~1.8k stars, about 34k downloads/month, 23 dependent PyPI packages.
- **Dependents:**
  - **OpenBCI GUI**, https://github.com/OpenBCI/OpenBCI_GUI (993 stars, Processing/Java). `DataProcessing.pde::processChannel` calls `DataFilter.perform_bandstop`, `DataFilter.perform_bandpass` and `DataFilter.remove_environmental_noise` (50 and/or 60 Hz) per channel per refresh. `W_Focus.pde` calls `DataFilter.get_avg_band_powers`. The FFT widget uses **Minim's `ddf.minim.analysis.FFT`**, not BrainFlow's kissfft. This is the strongest DataFilter consumer.
  - **EEG-ExPy / eeg-notebooks**, https://github.com/NeuroTechX/EEG-ExPy (582 stars): BrainFlow for acquisition (`BoardShim`), with analysis in MNE/SciPy. The DataHandler is not on its hot path.
  - **MyoGestic**, https://github.com/NsquaredLab/MyoGestic (34 stars), **octopus-sensing**, https://github.com/octopus-sensing/octopus-sensing (18 stars), and **emg-gui**, https://github.com/pareeknikhil/emg-gui: these use BrainFlow mainly for streaming. Their filtering is SciPy or their own code (a sample of file names suggests this; DataFilter use was not confirmed).
- **Hot-path match:** our oracle was generated from the real `libDataHandler.so` C API (`perform_bandpass` BW4 1–45 Hz, `remove_environmental_noise` 50/60, `perform_rolling_filter` MEAN, `get_psd_welch` Hanning 512/256), and the Rust port reproduces DSPFilters plus kissfft. The functions match the OpenBCI GUI's calls exactly. The catch is that the GUI calls one channel at a time on a ~display-window buffer (a few seconds × 250 Hz), so the batched `eeg_pipeline_batch_8x4096` 8.25x (4-channel AVX2 batching) does not apply. The relevant figures are the single-channel IIR and notch gains (~2.5–3.1x) against a Rust port, not against the C++ DSPFilters build.
- **Offline workload:** `BoardShim(BoardIds.SYNTHETIC_BOARD)` generates 16-channel EEG offline. Record with `DataFilter.write_file`, then replay a pipeline of `perform_bandpass`, `remove_environmental_noise` and `get_psd_welch`/`get_band_power` per channel, as in the BrainFlow docs examples. OpenBCI GUI has a Synthetic data source and playback files (`DataSourcePlayback`) for a GUI-level run, but its frame time is dominated by Processing rendering.
- **Injection:** drop-in replacement of `site-packages/brainflow/lib/libDataHandler.so` (Python loads it with `ctypes.cdll.LoadLibrary` in `DataHandlerDLL`). For Java, replace the library inside the jar or the unpacked path (`JarHelper.unpack_from_jar` then `Native.loadLibrary`). The cleanest route is to rebuild upstream `src/data_handler` with CMake, swapping the bodies of `perform_bandpass`/`remove_environmental_noise`/`perform_rolling_filter`/`get_psd_welch` for calls into our kernels. Our `.so` exports `brainflow_*`/`brainflow_opt_*` names only, so a shim is required. The ~55 other exports must stay intact.
- **License:** MIT (BrainFlow and bundled DSPFilters/kissfft are permissive). OpenBCI GUI MIT.
- **Feasibility: Medium.** The swap mechanism is easy (file replacement, MIT). A Python-script "EEG preprocessing pipeline" demo is credible. In the OpenBCI GUI, filtering is probably a small slice of frame time (unknown, needs profiling). In Python, ctypes and NumPy overhead per call matters for short windows.

### obspy_signal

- **Distribution:** PyPI manylinux, macOS and Windows wheels (1.5.2, about 930k downloads/month, 240 dependent packages); conda-forge (`obspy`, 23 dependents, about 1.3M total downloads); Fedora, FreeBSD, Nix, Guix, MacPorts, pkgsrc and AUR. C code ships as `obspy/lib/libsignal<EXT_SUFFIX>.so`, loaded by `obspy.core.util.libnames._load_cdll("signal")` through `ctypes.CDLL(path)`. Prototypes are declared in `obspy/signal/headers.py`.
- **Dependents and how they reach our kernels:**
  - **REDPy** (Repeating Earthquake Detector), https://github.com/ahotovec/REDPy (90 stars). `redpy/trigger.py` calls `obspy.signal.trigger.coincidence_trigger(opt.trigalg, ...)` with default `trigalg='classicstalta'`, which goes `Trace.trigger('classicstalta')` → `classic_sta_lta` → `clibsignal.stalta`, our **`stalta`** kernel, over continuous multi-station data. Its own correlation uses `scipy.fftpack` FFT and does not touch X_corr.
  - **EQcorrscan**, https://github.com/eqcorrscan/EQcorrscan (191 stars, LGPL). `eqcorrscan/utils/trigger.py::network_trigger` → `recursive_sta_lta` → **`clibsignal.recstalta`**. `utils/picker.py::stalta_pick` → `classic_sta_lta` → **`stalta`**. The main matched-filter hot path is its **own** C (`utils/src/multi_corr.c::multi_normxcorr_fftw`, `time_corr.c::normxcorr_time`), not ObsPy's `X_corr`. Our STA/LTA kernels are side paths there.
  - **QuakeMigrate**, https://github.com/QuakeMigrate/QuakeMigrate (175 stars). It has its **own** `quakemigrate/core/src/onsetlib.c` (`overlapping_sta_lta`, `centred_sta_lta`, `recursive_sta_lta`) and uses ObsPy only for I/O and filtering. It is an adjacent re-target for our STA/LTA kernels, not a dependency swap.
  - **SeisBench**, https://github.com/seisbench/seisbench (435 stars, 190k downloads/month), **PhaseNet**, https://github.com/AI4EPS/PhaseNet, and **EQTransformer**, https://github.com/smousavi05/EQTransformer: ObsPy for Stream I/O, resampling and filtering. Their hot path is DNN inference, and none calls `stalta`/`recstalta`/`X_corr`.
  - **ObsPy itself:** `Stream.trigger('recstalta'|'classicstalta')` and `coincidence_trigger` are the canonical network-trigger workflow.
- **Hot-path match:** `stalta` → `obspy_rattle_stalta_sq_opt` and `recstalta` → `obspy_rattle_recstalta_sq_opt` match. **`X_corr` is dead in production:** `obspy.signal.cross_correlation.correlate` uses `scipy.signal.correlate`/`np.correlate`, and `clibsignal.X_corr` is referenced only in `headers.py` and `tests/test_cross_correlation.py`. The `x_corr_1024_lag64` 3.5x has no dependent. `aic_simple` is used by `obspy.signal.trigger.aic_simple`, but was not in our benchmarks. Baseline caveat: shipped `stalta.c` compiled with gcc -O2 has 0 `pow` calls (folded to `x*x`), while our Rust "orig" calls glibc `pow`, so the 3.0x `stalta` gain is likely inflated against real ObsPy. `recstalta.o` does keep 2 `pow` calls, so its comparison is fairer. Re-baseline against `libsignal` itself.
- **Offline workload:** one or more 24 h miniSEED day files fetched once via `obspy.clients.fdsn.Client("IRIS").get_waveforms(...)` (for example IU.ANMO.00.BHZ at 40 Hz ≈ 3.5M samples per channel, or a 10–20 station network for coincidence triggering), then offline `coincidence_trigger('classicstalta' / 'recstalta', ...)`. REDPy's backfill run on the same files is the realistic end-to-end harness. Check that REDPy's config supports local files, or feed it through a local FDSN or SeedLink server.
- **Injection:** (a) build a replacement `libsignal` from upstream `obspy/signal/src/*.c`, with `stalta`/`recstalta` bodies forwarding to our C-ABI kernels while keeping `headS` and the other exports (`ppick`, `ar_picker`, `lanczos_resample`, `generalizedBeamformer`, ...), and copy it over `obspy/lib/libsignal.cpython-3XX-x86_64-linux-gnu.so`; or (b) monkeypatch `obspy.signal.trigger.clibsignal` before use. LD_PRELOAD will **not** work, because ctypes resolves through `dlsym(handle, ...)` on the RTLD_LOCAL handle. Our `.so` does not export `stalta`/`recstalta`, so a wrapper with upstream signatures is needed.
- **License:** ObsPy LGPL-3.0. A modified `libsignal` stays LGPL; a dynamically linked Rust shim is fine. REDPy GPL-3.0, EQcorrscan LGPL-3.0, QuakeMigrate GPL-3.0.
- **Feasibility: High** for an ObsPy/REDPy STA/LTA demo: clean file or monkeypatch injection, a public dataset, and kernels that map 1:1. How much of a `coincidence_trigger` run the kernels account for is unknown and needs profiling. miniSEED decoding, `Stream.filter` (scipy) and Python per-trace overhead are the competitors, and the true kernel gain against gcc-compiled `stalta` may be well below 3x.

### scopehal_filters

- **Distribution:** `scopehal` is a library submodule of https://github.com/ngscopeclient/scopehal-apps (948 stars, BSD-3). The app ships as CI-built .deb/.msi/macOS packages, a Debian NEW-queue package (ngscopeclient 0.1+dfsg, 2025) and ALT/T2 packages. No pip or conda.
- **Dependents:** **ngscopeclient** (the only significant consumer, https://github.com/ngscopeclient/scopehal-apps). Small forks embed `libscopehal` for instrument drivers.
- **Hot-path match:** **poor.** In upstream `scopeprotocols/FIRFilter.cpp` the FIR is GPU-only (`m_computePipeline("shaders/FIRFilter.spv")`, `Refresh(vk::raii::CommandBuffer&, ...)`). `MovingAverageFilter` uniform runs on GPU (`MovingAverageFilter_Uniform.spv`) and has only a scalar "CPU fallback" for the sparse path. EMA uses a GPU shader, and CTLE uses VkFFT. Our oracle (`gen_oracle.cpp`) is a CPU translation of the GLSL shaders, so the 4.4–6x gains are against a CPU path that ngscopeclient does not run in production.
- **Offline workload:** ngscopeclient with the built-in `DemoOscilloscope` driver (`scopehal/DemoOscilloscope.cpp`, synthetic waveforms) or a saved `.scopesession` with waveform data, running on Mesa **lavapipe** (`VK_DRIVER_FILES=.../lvp_icd.x86_64.json`) to stay CPU-only. On lavapipe the shader is JIT-compiled by llvmpipe, so the comparison would be llvmpipe-compiled GLSL against our AVX2 kernels, which is an odd benchmark.
- **Injection:** patch `FIRFilter::Refresh` (and the others) to add a CPU path calling `sh_rattle_fir_filter_f32_opt`, then rebuild ngscopeclient. No ABI swap is possible.
- **License:** BSD-3-Clause.
- **Feasibility: Low.** The production hot path is Vulkan compute. A CPU swap means inventing a code path upstream removed. Only a "lavapipe/no-GPU users" story exists.

### arrus_das

- **Distribution:** `arrus` wheels from us4us release bundles (`pip install arrus-x.y.z-py3-none-any.whl` from the release's `python/` directory, https://us4useu.github.io/arrus-public/). PyPI has only an old 0.7.0 Windows cp38 wheel (about 20 downloads/month). Repo https://github.com/us4useu/arrus (35 stars).
- **Dependents:** none notable outside us4us. Users are us4R/us4OEM hardware owners. The us4us `arrus-toolkit` docs and examples (`api/python/examples/classical_beamforming.py`, `phased_array_scanning.py`, ...) are the consumers.
- **Hot-path match:** `arrus.utils.imaging.RxBeamforming.prepare` does `import cupy as cp` and `RawModule(rx_beamforming.cu).get_function("beamform")`. `ReconstructLri` is also cupy-based. Production is **CUDA only**, with no NumPy/CPU path for these ops. Our port is a CPU translation of the CUDA kernel, so no dependent runs what we optimized.
- **Offline workload:** example pipelines need a us4R or a recorded RF dataset plus an NVIDIA GPU. PICMUS plane-wave datasets (https://www.creatis.insa-lyon.fr/EvaluationPlatform/picmus/) are a public DAS benchmark, but they don't flow through arrus's pipeline without adapters.
- **Injection:** add a NumPy/CPU `Operation` subclass that calls `arrus_rattle_accum_dense_opt` via ctypes. This is new code, not a swap.
- **License:** the repo `LICENSE` is **MIT** (GitHub also reports MIT). The ledger says Apache-2.0, which should be corrected.
- **Feasibility: Low.** The production path is GPU, the ecosystem is hardware-locked, and there are no open dependents.

### radar_toolkit

- **Distribution:** none. https://github.com/abdulrahman-1212/Radar-Signal-Processing-Toolkit (1 star, 0 forks). C++ CMake project, not packaged anywhere (not on crates.io, PyPI or conda). The README says MIT, but there is no `LICENSE` file and GitHub reports no license.
- **Dependents:** none. Nearest real consumers of the same algorithms (CA/GO/SO-CFAR, matched filter, range-Doppler FFT):
  - **OpenRadar**, https://github.com/PreSenseRadar/OpenRadar: `mmwave/dsp/cfar.py` (`ca`, `caso`, `cago`, `os`) and `mmwave/dsp/doppler_processing.py`, in NumPy, for TI mmWave data.
  - **gr-radar**, https://github.com/kit-cel/gr-radar (GNU Radio OOT, C++): `lib/os_cfar_c_impl.cc` (OS-CFAR, not CA), with FFTW-based range-Doppler blocks.
- **Hot-path match:** no dependent calls the toolkit. OpenRadar's CFAR is NumPy convolution and gr-radar's is OS-CFAR, so our CA/GO/SO kernels would need re-targeting.
- **Offline workload:** OpenRadar sample captures (TI IWR1443/1843 `.bin` ADC dumps from its docs and demos), or gr-radar flowgraphs with its simulator blocks.
- **Injection:** none for the upstream. Monkeypatching `mmwave.dsp.cfar.ca_` in OpenRadar is possible.
- **License:** unclear (MIT claimed in the README, no license file). gr-radar GPL-3.0. OpenRadar Apache-2.0.
- **Feasibility: Low.** There are no dependents, and the nearest consumers use different CFAR variants or NumPy.

### silent_ear

- **Distribution:** none. https://github.com/neurabytelabs/silent-ear (0 stars). A Rust app (Cargo, not on crates.io) with Docker and a web frontend. MIT.
- **Dependents:** none. The kernels (8-channel RMS, z-score anomaly score) are generic. There is no meaningful "nearest ecosystem" consumer with a swappable dependency; condition-monitoring stacks compute these in NumPy/pandas inline.
- **Hot-path match:** our `rms_block_8ch_*` / `detector_*` match `FileDataSource::calculate_rms` and `AnomalyDetector` in the app itself.
- **Offline workload:** a public bearing dataset (CWRU Bearing Data Center, NASA/IMS bearing run-to-failure) fed through the app's `FileDataSource`.
- **Injection:** vendor the Rust kernels into the app's crate (same language). No ABI step is needed, but the app is the only "dependent".
- **License:** MIT.
- **Feasibility: Low.** There are no users, and our own e2e is 1.26x (Rattle) / 1.04x (backport).

### tomopy_libtomo (inventory only, no ledger)

- **Distribution:** conda-forge only. `tomopy` 1.12.2 (about 1.6M downloads, 6 dependent packages) plus a split `libtomo` package (about 330k downloads), with `libtomo-{misc,prep,recon,gridrec,accel}.so` in `$CONDA_PREFIX/lib`. Not on PyPI. Repo https://github.com/tomopy/tomopy (397 stars), BSD-3 (Argonne). Python loads each library with `ctypes.util.find_library("tomo-recon")` etc. (`tomopy/util/extern/__init__.py::c_shared_lib`).
- **Dependents:**
  - **tomopy-cli**, https://github.com/tomography/tomopy-cli (APS 2-BM/32-ID beamline CLI, 5 stars), with `tomopy.recon(algorithm='gridrec')`, `tomopy.prep.stripe.*` and `normalize`.
  - **Tomviz**, https://github.com/OpenChemistry/tomviz (371 stars). The `Recon_tomopy` operator defaults to gridrec, with FBP and MLEM options.
  - **HTTomo** (Diamond), https://github.com/DiamondLightSource/httomo plus `httomo-backends`. It exposes TomoPy **CPU** methods in YAML pipelines (prep, alignment, misc); GPU work goes to `httomolibgpu`.
  - **Savu** (Diamond, legacy), https://github.com/DiamondLightSource/Savu (43 stars), with TomoPy recon plugins.
  - **tomocupy**, https://github.com/tomography/tomocupy, is a separate GPU reimplementation and does not call libtomo. It is relevant only as the GPU competitor.
- **Kernels worth porting (ranked):** (1) `recon/utils.c` + `project.c` Siddon ray-tracing projector/backprojector used by `art`, `sirt`, `mlem`, `osem`, `ospml_*`, `tv`, `grad` and `tikh` (iterative, pure C, CPU-bound; the slowest user-facing algorithms); (2) `gridrec/gridrec.c` gridding/convolution and interpolation loops around the FFTW/MKL calls (the FFTs themselves are already FFTW/MKL); (3) `prep/stripe.c::remove_stripe_sf`, `prep/stripes_detect3d.c`, and `misc/median_filt3d.c` (3D median); (4) `prep/prep.c::normalize_bg`. `accel/cxx/{mlem,sirt}.cc` is an optional C++ path, sometimes built with CUDA.
- **Offline workload:** `tomopy.misc.phantom.shepp3d(256..512)` → `tomopy.project` → `tomopy.recon(algorithm='sirt'|'mlem'|'gridrec')`, fully synthetic. A real dataset is `tooth.h5` from the TomoPy docs or TomoBank (https://tomobank.readthedocs.io).
- **Injection:** replace `$CONDA_PREFIX/lib/libtomo-recon.so` (etc.) with a build of upstream sources whose hot functions forward to our kernels, keeping the exported names (`art`, `sirt`, `mlem`, `project`, `gridrec`, `remove_stripe_sf`, `median_filt3d_float32`, ...). `find_library` returns a soname that the loader resolves, so file replacement works.
- **License:** BSD-3-Clause (UChicago Argonne). Permissive.
- **Feasibility: Medium–High once ported.** The ctypes-by-name loading makes swaps easy, a synthetic workload exists, and the iterative algorithms are long-running C loops where the kernels likely dominate (likely large fraction for SIRT/MLEM, but unknown, needs profiling). Gridrec is FFT-bound, and TomoPy already parallelizes over slices (`ncore`).

### dmt (inventory only, no ledger)

- **Distribution:** source only. https://github.com/pravirkr/dmt (4 stars, MIT), C++20 with pybind11 (`dmtlib`, scikit-build-core). Not on PyPI or conda-forge; install with `pip install git+...`. CPU, CUDA and HIP backends.
- **Dependents:** none found (ecosyste.ms and PyPI have no record of `dmtlib`). Nearest FRB/pulsar consumers of the same transforms: chime-sps/FDMT (Python FDMT), PRESTO `prepsubband`, and heimdall/dedisp (GPU). None depends on dmt.
- **Kernels worth porting:** `lib/cpu/fdmt_cpu_execute.cpp` (FDMT merge iterations, 2.2k lines) and `fdmt_boxcar_cpu_{prefix,kadane}.cpp` (boxcar search). Upstream already uses `#pragma omp simd`, OpenMP, cache-blocked 64-byte output tiling and `-march=native` by default (`DMT_ENABLE_NATIVE_ARCH=ON`), so headroom is likely small. It is a verification target more than a speedup target.
- **Offline workload:** the in-repo benches (`bench/fdmt_cpu_b.cpp`, `bench/results/meerkat_lband`), or a synthetic dispersed-pulse waterfall via `dmtlib.compute_fdmt`.
- **Injection:** none for third parties. The library is the only consumer, so changes would go upstream as a PR.
- **License:** MIT.
- **Feasibility: Low** for a dependent demo (no dependents, already tuned).

---

## Ranking for a dependent-level demo (this group)

1. **obspy_signal → ObsPy `coincidence_trigger` / REDPy / EQcorrscan `network_trigger`**: High. Clean ctypes swap or monkeypatch, public FDSN data, 1:1 kernel mapping for `stalta`/`recstalta`. Re-baseline against gcc-built `libsignal` first, and drop the X_corr claim.
2. **brainflow → BrainFlow Python DataFilter pipeline (synthetic board) / OpenBCI GUI**: Medium. Drop-in `libDataHandler.so` rebuild (MIT), with exact API correspondence. The real gain is single-channel IIR (~2.5–3x against a Rust port, not against C++). GUI impact is probably small.
3. **tomopy_libtomo → TomoPy SIRT/MLEM via tomopy-cli/Tomviz**: Medium–High after porting. Easiest swap mechanics (ctypes `find_library`, BSD), long-running pure-C CPU kernels, synthetic phantom workload. Not yet ported.
