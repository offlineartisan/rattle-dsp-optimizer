# Beyond Music: Non-Audio DSP Domains for Verified Rattle

Every verified primitive built in this repository started in an audio/music prototype, yet almost none of the underlying proofs are music-specific. In fact, many **non-music DSP domains have much stricter correctness, stability, and numerical-drift stakes than audio**: a glitch in a synth is an audible click; a `NaN`, runaway pole, or drifted integrator in a flight controller, medical monitor, power inverter, or radar receiver is a safety or mission failure.

This document maps what we have **already proved** onto five major non-audio DSP domains, and identifies the compact set of general-purpose primitives worth building next.

---

## 1. Domain Mapping: From Proved Building Blocks to Real Applications

| Non-Audio DSP Domain | Core Signal-Processing Workloads | Already-Proved Building Blocks in This Repo | Why Formal Proofs Matter Most Here |
|---|---|---|---|
| **Control Systems, Robotics & Cyber-Physical Loops** | Discrete PID / lead-lag / notch / biquad compensators, MIMO state-space controllers & observers, actuator clamping & anti-windup, servo / motor / drone inner loops | **State-space & DF-II realization** (`p10`), **Jury/Schur-Cohn stability & Lyapunov ellipsoids** (`p08`, `diff_dsp`), **passive magnitude truncation** (`p10`), **dyadic `IsFinite`/`NotNan` clamping** (`zmm_kernels`), **Traced Prop causality / zero algebraic loops** (`p01`) | Closed-loop instability, `NaN` propagation into actuator commands, or energy-creating quantization limit cycles can damage hardware or endanger people. Inductive stability + `#[total]` + zero-panic machine code directly target those failure modes. |
| **Software-Defined Radio (SDR), Comms, Radar & Sonar** | Multi-GSPS IIR/FIR channel filters, OFDM FFT/IFFT, matched filters & pulse compression, polyphase channelizers, adaptive channel equalizers, phased-array beamforming | **Sub-cycle Lookahead-$K$ IIR (`6.42 GSPS` 1-pole, `1.93 GSPS` biquad)** (`fast_dsp_math`), **verified `f32x8` whole-FFT & overlap-add** (`kissfft/opt_fft`), **zero-check bitmask circular/FIR buffers** (`p03`), **zero-spill AVX-512 `asm fn`** (`asm_fma_kernels`, `zmm_kernels`), **CCD-pinned deterministic DAGs** (`engine`), **live waveform slot swaps** (`live_router`) | Wideband RF/radar operates at tens of MSPS to multi-GSPS on x86 host servers/edge nodes, where scalar recurrence latency, memory bounds overhead, and cross-socket cache thrashing directly cap channel bandwidth — and silent numerical corruption breaks demodulation/detection. |
| **Biomedical, Industrial & Scientific Sensing** | ECG/EEG/EMG baseline-wander & 50/60 Hz notch filtering, IMU/MEMS sensor fusion, vibration / predictive-maintenance spectrograms, acoustic/seismic/ultrasound array imaging, rolling power/RMS detectors | **Zero-drift exact fixed-point sliding-window `FixedRms`** (`p03`), **verified BIBO & resonant biquad filters** (`p03`, `p10`), **verified FFT** (`kissfft/opt_fft`), **multi-channel SoA SIMD banks** (`p04`, `compiler`) | Continuous 24/7 sensing runs for billions of samples. Naive floating-point sliding integrators drift permanently and produce negative-variance `NaN`s (`p03` reproduced this directly at 10M samples). Fixed-point telescoping proofs guarantee 0 LSB drift indefinitely. |
| **Power Electronics, Grid Monitoring & High-Rate DAQ** | Harmonic & synchrophasor analysis, real-time RMS/THD/power metering, transient fault detection, multi-channel oscilloscope/DAQ front-ends, zero-downtime filter reconfiguration | **`FixedRms` exact window integrators** (`p03`), **verified FFT** (`kissfft/opt_fft`), **stable parameter slot preservation across live updates** (`p07`, `live_router`), **bounded-error reassociation** (`p10`) | Grid monitoring and industrial DAQ demand auditable measurement accuracy, bounded memory, zero silent overflow, and reproducible deterministic outputs across hardware thread counts. |
| **Adaptive Signal Processing, Online System ID & Differentiable Physics** | Adaptive noise/interference/echo cancellation, online plant/channel identification, adaptive beamforming, differentiable state-space/ODE layers with hard stability constraints | **SIMD-packed forward-mode AD (`Dual4`/`Dual8`/`Dual16`) + sparse cascaded Jacobians** (`p08`, `fast_dsp_math`), **proved online Jury projection + bounded Adam/SGD (`DiffEqOptimizer`)** (`diff_dsp`) | Online gradient updates on recursive systems routinely diverge in production. Packing exact forward sensitivities in SIMD lanes and enforcing a machine-checked stability projection on every update step makes online adaptation both fast (`150 MSPS` for 15 params) and provably bounded. |

---

## 2. Concrete Example Translations (Same Math, New Domain)

To make the transfer concrete, here are four direct translations from existing prototypes in this repo to non-audio systems:

1. **Audio `SchroederComb` / `BiQuadSS` + `JuryProject` $\longrightarrow$ Verified Drone/Robotics Notch & Lead-Lag Controller**
   - Same 2×2 state-space realization (`p10`), same discrete Lyapunov ellipsoid / Jury stability triangle (`p08`/`diff_dsp`), same dyadic `BoundedQ` input/output clamping (`zmm_kernels`).
   - Swap "audio sample $\in [-1, 1]$" for "normalized gyro/force error $\in [-1, 1]$" and "speaker clip guard" for "actuator command saturation". The stability, finiteness, zero-`NaN`, and zero-panic proofs carry over almost verbatim.
2. **Audio `FixedRms` (`rms.dsp`) $\longrightarrow$ Verified Zero-Drift RF Power / Grid RMS / ECG Energy Detector**
   - `p03`'s `FixedRms` already supports arbitrary non-power-of-2 window lengths $1 \le N \le 2^{20}$ (e.g., exact 50 Hz / 60 Hz power-line cycles or arbitrary symbol durations) with proved zero overflow, zero underflow, and 0 LSB drift over infinite streams.
3. **Audio `Lookahead-8 1-Pole` / `Lookahead-4 BiQuad` + `opt_fft` $\longrightarrow$ Verified High-Rate SDR / DAQ Front-End**
   - `fast_dsp_math`'s `0.78 cyc/sample` (`6.42 GSPS`) 1-pole and `2.49 cyc/sample` (`1.93 GSPS`) resonant biquad are pure scalar-to-SIMD algebraic recurrences — they do not know or care whether the input stream is 48 kHz audio or a 200 MSPS baseband radio / instrumentation channel.
4. **Audio `Dual16` Sparse EQ System ID $\longrightarrow$ Verified Adaptive Channel Equalizer / Online Plant Identifier**
   - `p08` + `diff_dsp` already identify a 5- to 15-parameter recursive IIR plant online with bit-exact SIMD gradients, bounded Adam moments, and proved Jury stability on every step. Replacing the target EQ audio stream with a training preamble or sensor-actuator telemetry pair turns it directly into an adaptive equalizer or online system identifier.

---

## 3. High-Leverage Domain-Agnostic Primitives to Build Next

Almost everything we need for general DSP is already proved in pieces, **except** a small set of foundational non-audio primitives that music didn't force us to build yet. Prioritizing these unlocks nearly every domain above:

1. **Complex / Baseband I/Q Arithmetic & SIMD Primitives (`Complex<f32/f64>`, `ComplexSimd`)**
   - *Unlocks*: SDR, radar/sonar, OFDM, MIMO comms, synchrophasors, analytic-signal sensing.
   - *Proofs to mechanize*: Complex ring/conjugate/norm-squared identities over $\mathbb{Z}/\mathbb{Q}$, dyadic IEEE-754 complex multiply/MAC finiteness (`BoundedQ`), complex FIR/matched-filter/correlator kernels, and AVX-512 `vfmaddsub`/`vfmsubadd` (if added to `rattle/logic/assembly/`).
2. **Multirate Signal Processing (Decimation, Interpolation, Polyphase FIR & CIC Filters)**
   - *Unlocks*: SDR DDC/DUC, ADC/DAC sample-rate conversion, sub-band sensor processing, ultrasound/radar decimation.
   - *Proofs to mechanize*: Exact integer CIC comb-integrator wrap-around equivalence (two's-complement Hogenauer bit-growth theorem — a *textbook* fit for AnTT!), polyphase Noble identity equivalence (`decimate(M) ∘ FIR ≡ polyphase`), and multirate arity/rate laws extending `p01`'s BDA.
3. **Verified Fixed-Point / Faithful Phase & Trig Oscillators (NCO, CORDIC, PLL)**
   - *Unlocks*: Carrier/timing recovery in SDR, motor FOC (`sin`/`cos` Park/Clarke transforms), grid PLLs, radar chirps.
   - *Proofs to mechanize*: Exact phase-accumulator wrap invariance, closed-form CORDIC/polynomial phase and amplitude error bounds, and linearized discrete PLL stability / capture bounds.
4. **Small-Dimension Verified Matrix & State-Estimation Primitives (Kalman / $\alpha$-$\beta$-$\gamma$ / Observer Updates)**
   - *Unlocks*: Robotics/IMU sensor fusion, target tracking, battery/process state estimation, MIMO control.
   - *Proofs to mechanize*: Symmetry and positive-semidefiniteness preservation of Joseph-form covariance updates $P^+ = (I - KH)P(I - KH)^T + K R K^T$ (or square-root / UD-factored updates), bounded innovation gains, and `NotNan`/invertibility guards on scalar/2×2/3×3 innovation denominators.
5. **Domain-Neutral Crate Decomposition (Extracting Core from Audio Prototypes)**
   - Right now, general math (`ZRing`, `FloatBounds`, `DelayLine`, `FixedRms`, `Lookahead`, `DualN`, `Jury`, `Partition`/`DagPlan`, `zmm_kernels`) lives inside audio-named directories under `prototypes/p01`–`p10` and `prototypes/router_floor/`.
   - When ready to build non-audio applications, extracting a clean, domain-agnostic **`dsp_core` / `dsp_proofs`** library layer (separating *math & proof lemmas*, *portable verified SIMD kernels*, *AVX-512 `asm fn` kernels*, and *domain adapters* like audio/control/SDR/sensing) will let every new domain reuse the entire verified foundation with zero copy-paste.

---

## 4. Practical Deployment Scope Today

Because Rattle currently targets **`x86_64-linux`**, the immediate sweet spots for running Tier 2 (0-axiom end-to-end machine-code verified) non-audio DSP directly in production/lab environments are:

- **x86 Linux SDR & RF host processing** (USRP / BladeRF / LimeSDR / PCIe FPGA-to-host wideband pipelines)
- **Robotics & autonomous systems onboard compute** (x86 IPCs / ROS 2 control & sensor-fusion nodes via Tier 1 FFI or standalone Tier 2 processes)
- **Industrial / laboratory DAQ, instrumentation & test equipment** (high-rate streaming acquisition, spectral monitoring, anomaly detection)
- **Server-side / edge time-series & telemetry analytics** (high-throughput deterministic filtering, rolling zero-drift statistics, online system ID)

For bare-metal ARM/RISC-V microcontrollers, the AnTT specifications, fixed-point bit-growth invariants, and stability theorems still provide machine-checked mathematical designs today while freestanding targets remain an upstream Rattle milestone.
