# Non-Audio DSP Conversion Tracker (`rattlecage`)

Tracks end-to-end execution of the 6-stage [`rattlecage`](../../skills/rattlecage/SKILL.md) pipeline across all 55 open-source DSP libraries cataloged in [`TARGETS.md`](TARGETS.md) plus 13 GitHub Wave 2 scouted audio/SIMD/fixed-point DSP libraries (68 total).

**Completion gate per library**:
1. Frozen deterministic oracle + SHA-256 digests (`dsp_flow/<slug>/oracle/`)
2. Pure-Rust GEDK workspace (`dsp_flow/<slug>/gedk_app/`, `--offline`, `gedk` pinned, `0` parity failures, pinned baseline floor + frozen `orig_snapshot`)
3. Proved `#![total]` 0-axiom Rattle kernels (`prototypes/<slug>/`, `bazel test --nocache_test_results`, `--features rattle`, `build.rs` building proofs + `.so`, `<SLUG>_RATTLE` selector)
4. Optimized proved `opt_*` kernels beating baseline floor + planted-bug rejection verified + `objdump -d` (`0` `%rsp` spills / `0` `ud2`) + drift audit
5. Pure-Rust Bucket-A backport + unified seeded-shuffled 3-way pinned benchmark (`gedk-rust-orig` vs `gedk-rattle-opt` vs `gedk-rust-backport`) + gap attribution in `FLOW_LEDGER.md`
6. Reproducible `dsp_flow/<slug>/check` script passing end-to-end + clean external `gedk` repo status

---

## Wave 1 — High-Leverage Quick Wins (6 Libraries)

| # | Slug | Upstream Repo | Domain | Regime | Status | Proved Crates / Axioms | 3-Way Headline (Orig → Rattle Opt → Backport) | Ledger & Check |
|---:|---|---|---|---|---|---|---|---|
| 1 | `sdr_rs` | `adamgreig/sdr-rs` | SDR / Multirate | A + B | **`done`** | **4 crates / 0 axioms** | `fir_f32` 9212→1646→1719 µs (`5.60×`, 99.0% cap); `fir_i16` 1786→380→1069 µs (`4.70×`); `cic` 205→94→53 µs (`3.88×`) | In the library fork |
| 2 | `pan_tompkins` | `hooman650/Pan-Tompkins-FixedPoint` | Biomedical ECG | A | **`done`** | **4 crates / 0 axioms** | `e2e_100k` 10.03→4.86→4.44 ns (`2.06×` / `2.26×`); `preproc` 5.29→2.09→1.83 ns (`2.90×`) | In the library fork |
| 3 | `libfixkalman` | `sunsided/libfixkalman` | Control / Kalman | A | **`done`** | **4 crates / 0 axioms** | `step_3x1` 352.5→82.9→85.8 ns (`4.25×`, 99.0% cap); `step_2x1` 255.6→49.1→50.4 ns (`5.21×`) | In the library fork |
| 4 | `fusion_ahrs` | `xioTechnologies/Fusion` | Robotics / AHRS | B + C | **`done`** | **4 crates / 0 axioms** | `bank8_core` 43.5→7.19→6.20 ns (`6.05×` / `7.01×`); `core_block` 47.4→45.8→46.8 ns | In the library fork |
| 5 | `libpower` | `shishir-dey/libpower` | Power / Grid | B + C | **`done`** | **5 crates / 0 axioms** | `iir` 6.21→4.87→5.68 ns (`1.28×`); `sogi_pll` 14.18→12.46→13.66 ns (`1.14×`); `65k` 36.8→30.4→28.4 ns (`1.30×`) | In the library fork |
| 6 | `kissfft` | `mborgerding/kissfft` | General Spectral | A + B | **`done`** | **4 crates / 0 axioms** | `batch_64x1024` 446.9→119.6→272.0 µs (`3.74×`); `q15_256` 2.79→0.83→1.98 µs (`3.35×`); `e2e` `3.49×` | In the library fork |

## Wave 2 — Benchmarkable Flagships (5 Libraries)

| # | Slug | Upstream Repo | Domain | Regime | Status | Proved Crates / Axioms | 3-Way Headline | Ledger & Check |
|---:|---|---|---|---|---|---|---|---|
| 7 | `liquid_dsp` | `jgaeddert/liquid-dsp` | SDR / Comms | B + C | **`done`** | **5 crates / 0 axioms** | `dotprod128` 262.5→54.9→134.2 µs (`4.78×`); `firpfb` `3.68×`; `e2e` 1186→644→671 µs (`1.84×`, 95% cap) | In the library fork |
| 8 | `fluxkit` | `gmmyung/fluxkit` | Motor FOC | B + C | **`done`** | **4 crates / 0 axioms** | `soa8` 28.57→4.45→11.13 ns (`6.42×`, 72.3% cap); `foc_50k` 368.5→130.4→177.6 ns (`2.83×`, 80.2% cap) | In the library fork |
| 9 | `zfp` | `llnl/zfp` | Scientific DAQ Codec | A + B | **`done`** | **4 crates / 0 axioms** | `d1_rev_dec` 90.5→44.7→47.4 ns (`2.02×`); `d2_rev_dec` `1.95×`/`1.96×`; `d2_f64_dec` `1.64×`/`1.66×` | In the library fork |
| 10 | `brainflow` | `brainflow-dev/brainflow` | Biomedical EEG/ECG | B + C | **`done`** | **5 crates / 0 axioms** | `batch_8x4k` `8.25×`/`8.60×`; `fft512` `7.77×`; `roll_zd` `3.95×`; `notch` `3.14×` | In the library fork |
| 11 | `sonora` | `dignifiedquire/sonora` | Adaptive / Speech | B + C | **`done`** | **5 crates / 0 axioms** | `ooura_fwd` 155→102→61 ns (`1.52×`/`2.54×`); `fwd_inv` `2.69×`; `apm_200f` 49.9→45.6→42.0 µs (`1.19×`) | In the library fork |

## Wave 3 — Remaining Catalog Libraries (24 Libraries)

| # | Slug | Upstream Repo | Domain | Status | Ledger |
|---:|---|---|---|---|---|
| 12 | `adaptif` | `bglid/adaptif` | Adaptive LMS/NLMS/RLS | **`done`** (4 crates / 0 axioms; `rls_f32` `4.03×`/`4.48×`, `rls_f64` `3.44×`, `e2e` `2.91×`/`2.71×`) | In the library fork |
| 13 | `osclet` | `awxkee/osclet` | Wavelet CDF 5/3 & 9/7 | **`done`** (3 crates / 0 axioms; `db4_inv` `60.4×`/`87.1×`, `cdf97` `19.2×`, `cdf53` `17.5×`) | In the library fork |
| 14 | `iir1` | `berndporr/iir1` | Biomedical/DAQ IIR | **`done`** (3 crates / 0 axioms; `bank4` 4.78→1.15→0.92 ns `4.17×`/`5.17×`) | In the library fork |
| 15 | `qdft` | `jurihock/qdft` | Sliding Constant-Q DFT | **`done`** (3 crates / 0 axioms; `hann_f32` `3.75×`/`3.60×`, `hann_f64` `2.71×`, `e2e` `2.31×`) | In the library fork |
| 16 | `wavelib` | `rafat/wavelib` | 1D/2D DWT / MODWT | **`done`** (4 crates / 0 axioms; `idwt_65k` `8.33×`/`8.20×`, `dwt_rt` `6.90×`/`8.10×`, `imodwt` `5.47×`) | In the library fork |
| 17 | `alp` | `cwida/ALP` | Lossless Float Codec | **`done`** (3 crates / 0 axioms; `rd_f32` `12.4×`/`15.9×`, `rd_f64` `6.05×`/`7.66×`, `unffor` `5.02×`, `e2e_64k` `3.03×`) | In the library fork |
| 18 | `futuredsp` | `FutureSDR/FutureSDR` (`futuredsp`) | SDR FIR/IIR/Polyphase | **`done`** (3 crates / 0 axioms; `resamp_3_2` `4.39×`, `iir_notch` `2.08×`, `fir_cx` `1.71×`, `e2e_all9` `1.74×`) | In the library fork |
| 19 | `csdr` | `ha7ilm/csdr` | Streaming SDR DSP | **`done`** (3 crates / 0 axioms; `fir` `3.11×`/`4.58×`, `dcblock` `1.38×`, `fmdemod` `1.35×`) | In the library fork |
| 20 | `radar_toolkit` | `abdulrahman-1212/Radar-Signal-Processing-Toolkit` | Radar CFAR / Doppler | **`done`** (3 crates / 0 axioms; `range_doppler` `7.60×`/`2.93×`, `ca_cfar` `5.37×`/`2.81×`, `mf` `2.37×`) | In the library fork |
| 21 | `silent_ear` | `neurabytelabs/silent-ear` | Bearing RMS / Anomaly | **`done`** (3 crates / 0 axioms; `scaled_rms` `2.61×`/`1.59×`, `train` `3.78×`, `infer` `2.02×`/`2.76×`) | In the library fork |
| 22 | `obspy_signal` | `obspy/obspy` (`stalta`/`arpicker`/`bbfk`) | Seismic Triggers | *excluded (LGPL-3.0)* | *(removed for permissive-only public release)* |
| 23 | `vqf` | `dlaidig/vqf` | 6D/9D Quaternion AHRS | **`done`** (3 crates / 0 axioms; `basic_50k` `1.04×`/`1.05×`, `basic_motion` `1.06×`, `0 ULP` 56k frames) | In the library fork |
| 24 | `uf_ahrs` | `jettify/uf-ahrs` | Rust Mahony/Madgwick/VQF | **`done`** (3 crates / 0 axioms; `mahony_6d` `1.58×`/`1.27×`, `mahony_9d` `1.11×`, `0 ULP` 24/24) | In the library fork |
| 25 | `rubato` | `HEnquist/rubato` | Sinc/Polyphase Resampler | **`done`** (3 crates / 0 axioms; `fft_65k` `1.85×`, `sinc_f32_65k` `1.84×`, `sinc_f64_65k` `1.79×`, `poly_65k` `1.40×`) | In the library fork |
| 26 | `speexdsp` | `xiph/speexdsp` | Resampler + MDF AEC | **`done`** (3 crates / 0 axioms; `resamp_48k` `3.55×`/`2.61×`, `resamp_16k` `3.17×`/`2.10×`, `e2e` `1.66×`/`1.46×`) | In the library fork |
| 27 | `cmsis_dsp` | `ARM-software/CMSIS-DSP` | Portable C DSP Kernels | **`done`** (3 crates / 0 axioms; `fir_f32` `3.73×`/`4.10×`, `fir_q15` `2.62×`/`3.84×`, `biquad` `1.99×`, `e2e` `1.62×`/`1.71×`) | In the library fork |
| 28 | `volk` | `gnuradio/volk` | SDR Complex SIMD | *excluded (LGPL-3.0)* | *(removed for permissive-only public release)* |
| 29 | `pocketsdr` | `tomojitakasu/PocketSDR` | GNSS Receiver DSP | **`done`** (3 crates / 0 axioms; `corr_std` `1.71×`/`1.16×`, `lpf` `1.35×`, `corr_fft` `1.16×`, `search` `1.11×`/`1.06×`) | In the library fork |
| 30 | `betaflight_filters` | `betaflight/betaflight` (filter subset) | Drone Gyro/RPM Notch | *excluded (GPL-3.0)* | *(removed for permissive-only public release)* |
| 31 | `tinympc` | `TinyMPC/TinyMPC` | Embedded ADMM MPC | **`done`** (3 crates / 0 axioms; `cartpole_box` `2.12×`/`1.72×`, `sum` `1.98×`/`1.90×`, `0 ULP`) | In the library fork |
| 32 | `pcodec` | `pcodec/pcodec` | Telemetry Codec | **`done`** (3 crates / 0 axioms; `conv1_dec` `1.52×`/`1.58×`, `i32_65k_comp` `1.13×`/`1.14×`, `27/27` wire-exact) | In the library fork |
| 33 | `wfdb_gqrs` | `bemoody/wfdb` (`app/gqrs.c`) | ECG Matched-Filter QRS | *excluded (GPL-2.0 / LGPL-2.0)* | *(removed for permissive-only public release)* |
| 34 | `scopehal_filters` | `ngscopeclient/scopehal` (CPU filters) | Oscilloscope DSP | **`done`** (3 crates / 0 axioms; `fir_lp63` `6.08×`/`7.16×`, `kahan_ma` `4.98×`/`5.99×`, `e2e` `4.36×`/`5.14×`) | In the library fork |
| 35 | `arrus_das` | `us4useu/arrus` (CPU DAS) | Ultrasound Beamforming | **`done`** (3 crates / 0 axioms; `e2e` `1.45×`/`2.22×`, `scanline` `1.47×`/`2.25×`) | In the library fork |

## Wave 4 — Expansion Catalog Libraries (20 Libraries, Domains F–I)

| # | Slug | Upstream Repo | Domain | Status | Cloned Upstream (`HEAD`) |
|---:|---|---|---|---|---|
| 36 | `labrador_ldpc` | `adamgreig/labrador-ldpc` | FEC / CCSDS LDPC | **`done`** (3 crates / 0 axioms; `bf_8k` `67.8×`/`27.4×`, `ms_8k` `43.4×`, `sum` `36.2×`/`5.77×`) | In the library fork |
| 37 | `libcorrect` | `quiet/libcorrect` | FEC / Viterbi & RS | **`done`** (3 crates / 0 axioms; `k9_soft` `15.4×`/`25.3×`, `k7_r13` `14.7×`/`19.9×`, `e2e` `10.6×`/`15.8×`) | In the library fork |
| 38 | `ft8_lib` | `kgoba/ft8_lib` | Weak-Signal Modem / LDPC | **`done`** (3 crates / 0 axioms; `ft8_sync` `19.3×`/`10.3×`, `ft4_sync` `11.8×`/`7.56×`, `e2e` `5.38×`/`3.63×`) | In the library fork |
| 39 | `reed_solomon_simd` | `AndersTrier/reed-solomon-simd` | FEC / GF(2^16) Leopard-RS | **`done`** (3 crates / 0 axioms; `mul` `12.9×`/`14.7×`, `enc_128` `8.25×`/`8.46×`, `e2e` `5.51×`/`5.85×`) | In the library fork |
| 40 | `aff3ct` | `aff3ct/aff3ct` | FEC / Polar, LDPC, Viterbi | **`done`** (3 crates / 0 axioms; `bch255` `30.8×`/`27.3×`, `polar_f32` `10.1×`, `e2e` `4.04×`/`3.29×`) | In the library fork |
| 41 | `bitshuffle` | `kiyo-masui/bitshuffle` | Scientific 2D Bit-Transpose | **`done`** (3 crates / 0 axioms; `e2` `12.9×` 13.7 GB/s, `e4` `12.4×`, `e2e` `9.48×`/`7.35×`) | In the library fork |
| 42 | `tomopy_libtomo` | `tomopy/tomopy` (`source/libtomo`) | CT Radon / FBP Tomography | **`done`** (3 crates / 0 axioms; `art2` `3.44×`/`2.92×`, `fbp` `2.75×`/`2.16×`, `e2e` `2.96×`/`2.46×`) | In the library fork |
| 43 | `fast_image_resize` | `Cykooz/fast_image_resize` | 2D Polyphase Resampler | **`done`** (3 crates / 0 axioms; `rgba_down` `4.13×`/`4.48×`, `rgba_up` `3.51×`/`3.90×`, `e2e` `3.14×`/`3.10×`) | In the library fork |
| 44 | `openjph` | `aous72/OpenJPH` | HTJ2K 5/3 & 9/7 Lifting DWT | **`done`** (3 crates / 0 axioms; `rev53_fwd` `10.2×`/`8.25×`, `irv97_fwd` `6.78×`/`5.07×`, `e2e` `4.97×`/`3.85×`) | In the library fork |
| 45 | `dmt` | `pravirkr/dmt` | Radio-Astronomy FDMT Dedispersion | **`done`** (3 crates / 0 axioms; `ddmt_u8` `4.42×`/`2.69×`, `ddmt_f32` `1.73×`/`1.40×`, `e2e` `1.79×`/`1.48×`) | In the library fork |
| 46 | `idsp` | `quartiq/idsp` | Quantum Lab Lock-In / CIC / RPLL | **`done`** (3 crates / 0 axioms; `cordic_hyp` `28.1×`/`11.4×`, `cordic_circ` `24.1×`, `e2e` `5.31×`/`4.15×`) | In the library fork |
| 47 | `drifters` | `hewers/drifters` | UD-Factorized ESKF & Lie EqF | **`done`** (3 crates / 0 axioms; `lie_adj` `6.28×`/`8.94×`, `ud_full` `2.33×`, `e2e` `2.38×`/`1.42×`) | In the library fork |
| 48 | `ruckig` | `pantor/ruckig` | Jerk-Limited S-Curve Motion | **`done`** (3 crates / 0 axioms; `vel3` `4.27×`/`3.54×`, `pos2` `3.94×`, `e2e` `2.65×`/`1.93×`) | In the library fork |
| 49 | `sfwa_ukf` | `sfwa/ukf` | Square-Root UKF / Cholesky Update | **`done`** (3 crates / 0 axioms; `ukf12` `3.94×`/`3.45×`, `qr49` `2.37×`, `e2e` `3.90×`/`3.41×`) | In the library fork |
| 50 | `mrtklib` | `h-shiono/MRTKLIB` | GNSS RTK / LAMBDA ILS | **`done`** (3 crates / 0 axioms; `kf_32` `4.18×`/`3.61×`, `lsq` `3.19×`, `e2e` `3.03×`/`2.27×`) | In the library fork |
| 51 | `libfixmath` | `PetteriAimonen/libfixmath` | Q16.16 Fixed-Point Math & FFT | **`done`** (3 crates / 0 axioms; `sqrt_div` `3.32×`/`4.03×`, `trig` `2.85×`, `fft` `2.47×`, `e2e` `2.70×`/`2.82×`) | In the library fork |
| 52 | `savgol_filter` | `Tugbars/Savitzky-Golay-Filter` | Savitzky-Golay 1D/Stream/2D | **`done`** (3 crates / 0 axioms; `sg1d_w31` `10.7×`/`12.0×`, `sg2d` `11.0×`/`16.4×`, `e2e` `4.23×`/`9.25×`) | In the library fork |
| 53 | `sptk` | `sp-nitech/SPTK` (`src/math/`, `src/analysis/`) | Levinson-Durbin / Goertzel / DCT | **`done`** (3 crates / 0 axioms; `goertzel` `15.2×`/`3.25×`, `autocorr` `8.36×`/`4.53×`, `e2e` `5.32×`/`2.61×`) | In the library fork |
| 54 | `rustfft` | `ejmahler/RustFFT` | Arbitrary-Length SIMD FFT | **`done`** (3 crates / 0 axioms; `bluestein_f32` `3.29×`, `r4_f32` `3.20×`, `e2e` `2.56×`/`1.24×`) | In the library fork |
| 55 | `sleef` | `shibatch/sleef` | AVX2/AVX-512F Math & DFT | **`done`** (3 crates / 0 axioms; `cbrtf` `15.4×`/`6.61×`, `sinf` `9.03×`, `e2e` `8.02×`/`3.04×`) | In the library fork |

## Wave 5 — GitHub Wave 2 Scouted Libraries + `dsp_core` v1.3 Reuse (13 Libraries)

Every library below depends directly on `//dsp_core` (v1.3, landed at `7ff44f2c1`) with `0` `dup_scan.py` hits, `#![total]`, `proved = True`, `0` axioms, planted-bug rejection verified, `0` `ud2` traps in `objdump -d`, and a 4-way pinned CPU-0 benchmark including `upstream-shipped`.

| # | Slug | Upstream Repo | Domain | Status & 4-Way Headline (Rattle Opt / Backport vs `upstream-shipped`) | Ledger & Check |
|---:|---|---|---|---|---|
| 56 | `biquad_rs` | `korken89/biquad-rs` | Audio Biquad (DF1/DF2T) | **`done`** (3 crates / 0 axioms; `e2e` `1.01×`/`1.00×` vs shipped, `bank8_df1_f32` `1.13×` shipped / `2.31×` orig, `98.8%` cap) | In the library fork |
| 57 | `miniaudio` | `mackron/miniaudio` | Audio Engine Filters & PCM | **`done`** (3 crates / 0 axioms; `e2e` `3.63×`/`1.52×`, `biquad_s16_8ch` `7.64×`, `biquad_f32_8ch` `2.69×`; fixed SSE2 clip wrap bug) | In the library fork |
| 58 | `signalsmith_dsp` | `Signalsmith-Audio/dsp` | Audio Biquad / FFT / Delay | **`done`** (3 crates / 0 axioms; `e2e` `2.02×`/`1.78×`, `biquad_bank8_f32` `6.90×`, `rfft_unpack` `6.17×`; fixed Hadamard bug) | In the library fork |
| 59 | `soundpipe` | `PaulBatchelor/Soundpipe` | Audio Filter Bank | *excluded (published as MIT, but contains code from Csound, LGPL-2.1-or-later)* | *(removed for permissive-only public release)* |
| 60 | `cycfi_q` | `cycfi/q` | C++20 Audio DSP / Hilbert | **`done`** (3 crates / 0 axioms; `biquad_bank8` `6.50×`; Hilbert and `e2e` baselines corrected, see ledger) | In the library fork |
| 61 | `fundsp` | `SamiPerttu/fundsp` | Rust Audio Graph DSP | **`done`** (3 crates / 0 axioms; `e2e` `2.88×`/`1.95×`, `79.3%` cap, `fir_32tap` `7.27×`, `biquad_df1_8ch` `4.76×`) | In the library fork |
| 62 | `pffft` | `marton78/pffft` | SIMD Complex / FFT | **`done`** (3 crates / 0 axioms; verified all 4 Jev `dsp_core` matches; `e2e` `0.70×` vs AVX2+FMA C99 shipped / `11.65×` port gain; beats shipped on `vcplxmul_f32x4` `1.22×`) | In the library fork |
| 63 | `libblur` | `awxkee/libblur` | SIMD Spectrum & 1D Blur | **`done`** (3 crates / 0 axioms; `mul_spectrum_f32` `1.10×` vs AVX2+FMA shipped / `16.91×` port gain; `e2e` `0.33×` vs shipped / `6.68×` port gain) | In the library fork |
| 64 | `rnnoise` | `xiph/rnnoise` | Speech Denoising DSP | **`done`** (3 crates / 0 axioms; `e2e_frame` `1.82×`/`1.52×`, `fft960` `2.37×`, `dct32` `5.05×`/`7.83×`; fixed 8 NaNs in AVX `tanh8`) | In the library fork |
| 65 | `daisysp` | `daisyaudio/DaisySP` | Embedded Synth DSP | **`done`** (3 crates / 0 axioms; `e2e` `2.84×`/`2.68×`, `94.6%` cap, `fir_4096` `10.00×`, `dcblock_bank8` `8.71×`/`9.41×`) | In the library fork |
| 66 | `stmlib_plaits` | `pichenettes/stmlib` + `eurorack/plaits` | Eurorack Synth / Downsampler | **`done`** (3 crates / 0 axioms; `e2e` `1.33×`/`1.34×`, `102.7%` cap, `clip16` `6.42×`, `rsqrt` `6.00×`, `downsampler_bank8` `5.37×`) | In the library fork |
| 67 | `teensy_audio` | `PaulStoffregen/Audio` | MCU Q15/Q31 Audio DSP | **`done`** (3 crates / 0 axioms; `e2e` `2.97×`/`1.76×`, `karplus` `5.82×`, `biquad_q15` `5.53×`, `dspinst_q31` `3.92×`) | In the library fork |
| 68 | `dasp` | `RustAudio/dasp` | Rust Audio Primitives & Ring | **`done`** (3 crates / 0 axioms; `e2e` `2.91×`/`2.36×`, `73.7%` cap, `hann_f64` `33.02×`, `rms_q20` `5.00×`; fixed `Bounded::get` & `sqrt(+inf)` bugs) | In the library fork |
