# Downstream dependents: control / robotics / estimation / power

Researched 2026-12-21. Sources: crates.io API (reverse_dependencies), PyPI and pypistats, the GitHub API (repo metadata, contents, code search), GitHub "network/dependents" pages, index.ros.org, the PlatformIO registry, the Arduino library index, and the `dsp_flow/<slug>/FLOW_LEDGER.md` files and upstream clones in this repo.

**Verified** means I opened the dependent's source (GitHub contents or code search) and saw the call or dependency. Everything else is marked *unverified*.

**Our ports do not expose any upstream API.** None of the `gedk_app` crates depends on, or re-exports, the upstream crate or C ABI. The Rattle bridges export block-oriented C symbols under our own names (`fusion_opt_process_bank8_core`, `bf_rpm_notch_3axis_block`, `tinympc_rattle_backward_nx4_nu1_opt`, `fk_kalman_correct_joseph`, ...). The pure-Rust backports live in `gedk_app/src/dsp.rs` and use our own block APIs. Every injection below therefore needs an adapter layer first: a C shim that matches the upstream header, or a Rust crate that matches the upstream crate's API.

---

### fusion_ahrs

- **1. Distribution:** Mostly vendored source: users copy `Fusion/*.c,*.h`, so GitHub's dependents graph shows **0**. Also shipped as the PyPI wheel `imufusion` (1.3.4, about 6.3k downloads/month) and as a PlatformIO package (`nut-code-monkey/Fusion AHRS` 1.0.1, a third-party repackaging). Ports exist in other languages: the Rust crate `fusion-ahrs` (wboayue, about 27.7k downloads, one revdep `fusion-altitude`) and Go (`soypat/ahrs`). It is not an Arduino-index library. Upstream has 1.8k★.
- **2. Dependents (verified by code search for `FusionAhrsUpdateNoMagnetometer` / `imufusion.Ahrs`):**
  - RPCS3 (PS3 emulator, 20.7k★, GPL-2.0): https://github.com/RPCS3/rpcs3. Vendored; called from `rpcs3/Emu/Io/PadHandler.cpp` to fuse controller (DualShock/DualSense) gyro and accel into pad motion. Runs on x86_64/ARM64 desktops.
  - MapsHD/HDMapping (LiDAR mapping, 496★, MIT): https://github.com/MapsHD/HDMapping. Vendored; called offline over whole recorded Livox IMU streams in `apps/lidar_odometry_step_1/lidar_odometry.cpp` and `core/src/imu_preintegration.cpp`. Runs on x86_64 desktops.
  - GRIL-Calib (LiDAR-IMU calibration, ROS 1, 463★): https://github.com/Taeyoung96/GRIL-Calib. Vendored in `include/Fusion/`; `FusionAhrsUpdate` is called in `src/laserMapping.cpp`. Runs on an x86 ROS host.
  - ZSWatch (Zephyr smartwatch, 3.5k★, GPL-3.0): https://github.com/ZSWatch/ZSWatch. Called in `app/src/sensor_fusion/zsw_sensor_fusion.c`. Runs on an nRF5340 (Cortex-M33) MCU.
  - xioTechnologies/Gait-Tracking (249★, MIT): https://github.com/xioTechnologies/Gait-Tracking. Python, uses `imufusion` per sample.
  - About 136 C++ and 233 Python code-search hits in total, mostly student and robot projects.
  - *Not dependents:* ROS `imu_filter_madgwick` (CCNY imu_tools) has its own Madgwick code and only links to Fusion. I could not confirm that the x-IMU3 GUI/API repo vendors Fusion; the x-IMU3 device firmware is closed.
- **3. Hot-path match:** Dependents call `FusionAhrsUpdateNoMagnetometer` / `FusionAhrsUpdate` once per sample, often `FusionBiasUpdate` too, then `FusionAhrsGetQuaternion` and `FusionQuaternionToEuler`. Our kernels `fusion_opt_process_core_block` and `fusion_opt_process_telemetry_alg_block` (backport: register-hoisted `FusionAhrs::update` with NWU specialization) cover the same math, but in block form. The ledger shows only **1.00–1.04×** on single-IMU `core_block` and `full_pipeline`; `full_pipeline` is about 75% libm `atan2f`/`asinf` in the Euler output. The only large win is `opt_process_bank8_core`, which is **6.05× Rattle / 7.01× backport**, but only for 8 independent IMUs in SoA. None of the verified dependents runs 8 IMU streams in lockstep.
- **4. Offline x86 workload:** HDMapping `lidar_odometry_step_1` on one of its public sample datasets (dataset not verified; see the HDMapping README). Fusion is a tiny part of that run. Alternatively, `imufusion` examples (`Examples/Python/advanced_example.py`, `sensor_data.csv` in the upstream clone) or Gait-Tracking's sample CSVs. For bank8, a synthetic "post-process N recordings or N body-worn IMUs" batch is the only fit.
- **5. Injection:** Replace the vendored `FusionAhrs.c` with a C shim that implements `FusionAhrsUpdate*` on top of our Rust code, then rebuild the dependent. For `imufusion`, rebuild the wheel from patched `Python/` plus the shim. No upstream-compatible C ABI exists today, and the bank8 path needs the caller to restructure its loop.
- **6. License:** Fusion is MIT. RPCS3 is GPL-2.0, ZSWatch GPL-3.0, HDMapping MIT.
- **7. Feasibility: Low.** Single-stream speedup is about 1.04×, which is noise next to the compiler difference between gcc C and rustc. The AHRS update is a tiny fraction of HDMapping, RPCS3 or GRIL-Calib per-cycle time; it is unknown and needs profiling, but is likely under 1%. On MCUs such as ZSWatch's Cortex-M33, the AVX2 bank8 path does not exist. A better demo is host-side batch post-processing of many IMU recordings with bank8, framed as a throughput metric, not as a dependent speedup.

### vqf

- **1. Distribution:** PyPI wheel `vqf` (2.1.2, C++ core plus a Cython wrapper, about **24.8k downloads/month**). Also vendored C++ (`vqf.cpp/.hpp`, `basicvqf.*`), MATLAB, and an Arduino port (`LZQS1/VQF-for-Arduino`, in the Arduino index; the PlatformIO `lzqs1/VQF_Arduino` repackages it). Rust re-implementations `vqf` (oxkitsune) and `vqf-rs` (vgskye) have 0 crates.io revdeps. GitHub dependents graph: about 153 repos and 4 packages. Upstream has 336★.
- **2. Dependents (verified):**
  - SlimeVR-Tracker-ESP (1.1k★, Apache-2.0): https://github.com/SlimeVR/SlimeVR-Tracker-ESP. Vendored `lib/vqf/`; `SensorFusion::updateGyro/Acc/Mag` calls `vqf.updateGyr/updateAcc/updateMag`. Runs on ESP8266/ESP32 MCUs.
  - dlaidig/qmt (31★): https://github.com/dlaidig/qmt. `qmt/functions/oriest.py` and `qmt/blocks/oriest.py` import `vqf`; Python batch processing on x86.
  - sfwa/ukf attitude benchmark: https://github.com/sfwa/ukf/tree/master/examples/attitude_benchmark. Pins `vqf==2.0.1` and runs online VQF on the **BROAD** and **Sassari** datasets as a reference.
  - scikit-kinematics (144★, BSD-3): https://github.com/thomas-haslwanter/scikit-kinematics. In the GitHub dependents graph; call site not inspected.
  - KielMAT (12★): https://github.com/neurogeriatricskiel/KielMAT. In the dependents graph; call site not inspected.
  - CMU-MBL/IMoveLab (`mocap_ref/utils/mt/sfa.py`) and ROS 2 Python IMU nodes such as `Francois-Proulx/multimodal_recorder` (`ros2/src/imu/imu/imu_quat.py`).
- **3. Hot-path match:** Upstream hot functions are `VQF::updateGyr` (`quatApplyDelta`, `quatMultiply`), `VQF::updateAcc` (`filterVec` → 2nd-order Butterworth over 9 elements, `quatRotate`, rest detection), motion bias estimation (`matrix3Multiply*`, the 3×3 Kalman), and `updateBatch` for Python. Our port **has finished only Stage 2** (the pure-Rust port, 0 ULP, at 109 ns/frame basic and 195 ns/frame full). Stages 3–6 are pending, so there is **no optimized kernel and no measured speedup**. In the related uf_ahrs port, `vqf_6d`/`vqf_9d` reached only 1.00×.
- **4. Offline x86 workload:** The sfwa/ukf `examples/attitude_benchmark/run.py` harness already downloads BROAD (39 trials) and Sassari with pinned hashes and calls `vqf`. Alternatively, `qmt`'s `oriest` over BROAD, or `vqf.offlineVQF` / `VQF.updateBatch` over BROAD. On this path Python overhead is small because the loop runs in C++.
- **5. Injection:** Rebuild the `vqf` wheel with `vqf/cpp/vqf.cpp` replaced by a shim over our kernels and install it into the venv. For SlimeVR, swap the vendored file and rebuild the PlatformIO firmware (MCU only). No C++-ABI-compatible export exists today; `rattle_bridge.rs` has `filter_vec_steady`, `kalman_bias_step` and quaternion helpers under our own names.
- **6. License:** VQF is MIT (REUSE `LICENSES/` directory; GitHub reports "none"). SlimeVR is Apache-2.0.
- **7. Feasibility: Medium as a target, currently Low.** The Python batch dependents (qmt, the sfwa attitude benchmark) are real x86 workloads in which VQF is close to 100% of runtime, so this is the cleanest dependent-level demo in the group *once a speedup exists*. Today there is none. For SlimeVR on ESP32 (Xtensa), x86 SIMD does not transfer; there the right metric is cycles per `updateGyr`+`updateAcc` on the ESP32, or instruction counts under an emulator.

### uf_ahrs

- **1. Distribution:** crates.io `uf-ahrs` (0.3.0, about 38k downloads, 15.8k recent), a `no_std` Rust crate. Upstream has 22★.
- **2. Dependents:**
  - `cu-ahrs` in copper-rs (Copper robotics runtime, 1.6k★, Apache-2.0): https://github.com/copper-project/copper-rs/tree/master/components/tasks/cu_ahrs. Verified: it uses `uf_ahrs::{Mahony, MahonyParams}` and calls `filter.update_imu_with_dt(dt, gyro, accel)` (6D) or `update_with_dt(..., mag)` (9D) per message.
  - cu-ahrs is pulled in by `cu-flight-controller` / `examples/cu_flight_controller`, which runs on a **MicoAir H743 (STM32H743, Cortex-M7)** with a host-side Bevy simulator mode, and by `cu-vitfly` and `examples/cu_drone_show` (verified via Cargo.toml search).
  - No other crates.io revdeps.
- **3. Hot-path match:** Yes for Mahony. cu-ahrs calls `Mahony::update_imu_with_dt` and `update_with_dt` **per sample**. Our wins are on *batched* `mahony_6d_batch_opt`: **1.58× Rattle, 1.27× backport** on 50k-frame batches. `mahony_9d` is 1.11× Rattle and 0.99× backport. Madgwick and VQF show no gain. The batch speedup will shrink with a batch size of 1. The f32x4 bank4 path only helps with four or more IMUs.
- **4. Offline x86 workload:** Copper's deterministic log replay ("resim") of a recorded `cu_flight_controller` or drone run, or its `sim` mode. Copper's built-in per-task latency monitor gives per-`process()` timings for the AHRS task directly. The `examples/cu_flight_controller/logs` directory exists, but I did not check whether a usable recorded log is committed.
- **5. Injection:** `[patch.crates-io] uf-ahrs = { path = ... }` with an adapter crate that re-implements the `uf_ahrs` public API (`Ahrs`, `AhrsWithDt`, `Mahony::new_with_orientation`, `update_imu_with_dt`, nalgebra types) on top of our kernel. That adapter does not exist; the port only exposes `mahony_6d_batch(mode, &[f32], &mut [f32], frames, dt, kp, ki)`.
- **6. License:** uf-ahrs is Apache-2.0 and copper-rs is Apache-2.0. Both are permissive.
- **7. Feasibility: Medium.** This is a real, maintained, verified Rust dependent with a clean `[patch]` path and built-in per-task timing. But the AHRS is a small slice of a Copper cycle (unknown, needs profiling), the per-sample gain is unknown, and the production target is a Cortex-M7 (no SIMD, so the f32x4 path does not apply). The demo metric should be the cu-ahrs task's p50/p99 latency in resim, plus instruction or cycle counts for `thumbv7em` under QEMU or Renode.

### libfixkalman

- **1. Distribution:** Vendored C plus `FetchContent` of libfixmath/libfixmatrix. No package registry. Upstream has 79★.
- **2. Dependents:**
  - Lembed/Arduino-Support (verified vendored copy at `examples/arm/FixMath/utility/filter/fixkalman.c`): https://github.com/Lembed/Arduino-Support. This is a library collection, not an application.
  - Code search for `kalman_predict_x kalman16_t` finds no other repos. I found **no real application dependents**.
  - The broader base is libfixmath (PetteriAimonen/libfixmath, on PlatformIO), but its dependents use `fix16_mul`/`fix16_div`, not the Kalman filter. I did not inventory them.
- **3. Hot-path match:** A hypothetical user calls `kalman_predict` / `kalman_predict_P` and `kalman_correct` (built with `-DKALMAN_JOSEPH_FORM=ON`). We ported those as `fk_kalman_predict` / `fk_kalman_correct_joseph`, plus the specialised `step_block_{3x1,2x1}_opt`, at **3.9–5.2×**. The specialization is fixed 3×1 and 2×1 only.
- **4. Offline x86 workload:** None from a dependent. Only upstream's `example_gravity.c` and `test_package`.
- **5. Injection:** Replace the vendored `fixkalman.c` with a C shim. No shim exists.
- **6. License:** MIT (libfixmath MIT).
- **7. Feasibility: Low.** There are no dependents, and the baseline does not match the platform. The library exists for **FPU-less MCUs** (Cortex-M0/M3). Our `fix16_sqrt_nonneg_fast` uses `vsqrtsd` (x86 double-precision FPU) with an integer certificate, and our gains come from x86 codegen, so neither transfers to Cortex-M0/M3. Any demo should count cycles per `kalman_correct` under a Cortex-M0/M3 emulator (QEMU `lm3s6965evb` or Renode), with a pure-integer sqrt.

### betaflight_filters

- **1. Distribution:** This is not a library; it is `src/main/common/filter.c` inside the Betaflight firmware (11.9k★). Forks carry diverged copies. Distributed as firmware hex files and source.
- **2. Dependents:**
  - Betaflight itself (verified, master @ `533e61e`): https://github.com/betaflight/betaflight. Gyro hot path in `sensors/gyro_filter_impl.c`: `gyro.notchFilter1ApplyFn` / `notchFilter2ApplyFn` (= `svfNotchApply`) and `lowpassFilterApplyFn` (pt1/pt2/pt3 or `svfLowpassFilterApply`). `flight/rpm_filter.c` calls `rpmNotchApply(&notch[motor][harmonic], input[3])` for up to 4 motors × 3 harmonics per gyro sample at up to 8 kHz. `flight/dyn_notch_filter.c` calls `svfNotchApply`. `pid.c` / `pid_init.c` use the pt filters for D-term.
  - INAV (4.3k★, GPL-3.0): https://github.com/iNavFlight/inav. **Different code:** its `filter.c` has pt1/pt2/pt3 and biquad, but **no SVF and no `rpmNotchApply`**. Only `pt1/2/3FilterApply` overlap.
  - EmuFlight (505★, GPL-3.0): https://github.com/emuflight/EmuFlight. Has an older `svfNotchApply`, biquad and `ptnFilterApply`, but no `rpmNotch_t`. Partial overlap only.
  - Betaflight SITL (`src/platform/SIMULATOR`, built with `-Ofast`) and Betaflight's host unit tests (`src/test/unit/sensor_gyro_unittest.cc`, `dyn_notch_filter_unittest.cc`, `common_filter_unittest.cc`).
- **3. Hot-path match:** It matches directly. `rpmNotchApply` maps to `bf_rpm_notch_3axis_block` (**1.18×**, SSE2 4-lane across the 3 axes). `pt3FilterApply` maps to `opt_pt3_4axis_block` (1.98× Rattle, 1.30× backport). `svfLowpassFilterApply` and `svfNotchApply` map to the svf blocks (1.10× / 1.00×). `laggedMovingAverageUpdate` gets 1.01×; the Q24 4.15× figure applies only to pre-quantized input. Betaflight calls these per sample and per axis through function pointers, while our APIs are block or 3-axis. A per-sample shim keeps the 3-axis SIMD of `rpmNotchApply` but loses block-loop hoisting.
- **4. Offline x86 workload:** There is no turnkey "SITL + blackbox replay". SITL is driven by a simulator over UDP and paced in real time, so the filter cost is invisible there. A realistic harness compiles `filter.c` + `rpm_filter.c` + `dyn_notch_filter.c` + `gyro_filter_impl.c` on the host, using the unit-test harness as a template. It then replays `gyroUnfilt` (debug mode `GYRO_SCALED`) and the `eRPM[0..3]` fields decoded from a public `.bbl` blackbox log with `blackbox_decode` (betaflight/blackbox-tools). Which public log to use is unverified.
- **5. Injection:** Patch `filter.c` (or the function pointers in `gyro_init.c` and `rpm_filter.c`) in a host build. For firmware, the change would be ARM C or assembly, not our x86 Rust.
- **6. License:** **GPL-3.0.** Our Rust port is a derivative of `filter.c`, so redistributing it or the demo harness must follow GPL-3.0. INAV and EmuFlight are also GPL-3.0.
- **7. Feasibility: Low for x86 dependent-level, Medium as an MCU story.** Production runs on STM32F4/F7/H7, AT32 and RP2350, with no x86 SIMD. H7 builds use `-Os`; G4 and RP2350 override to `-O2`. Our x86 baseline is a Rust port of the scalar C, while the SITL C reference is compiled with gcc `-Ofast`, so the "orig" numbers are not the shipped baseline. Filters are a meaningful slice of the gyro-loop budget at 8 kHz, but the exact share is unknown and needs profiling. The right metric is **cycles per gyro-loop iteration (rpm + dyn notch + LPF) under Renode/QEMU STM32F4/F7, or DWT on hardware**, reported as 8 kHz loop headroom or jitter. Host-side value would be offline blackbox post-processing of large log fleets, which is a weak story.

### tinympc

- **1. Distribution:** C++/Eigen source library (TinyMPC/TinyMPC, 1.1k★), consumed as a **git submodule** by the official bindings: PyPI `tinympc` (1.0.0, about 1k downloads/month, pybind11 with TinyMPC as a submodule), tinympc-julia, and tinympc-matlab. It also has **C++ code generation** for MCUs. A Rust re-implementation exists as `tinympc-rs` (126 downloads, no revdeps).
- **2. Dependents (verified):**
  - TinyMPC/tinympc-python (38★, MIT): https://github.com/TinyMPC/tinympc-python. Wraps `solve()`; ships `examples/cartpole_example_mpc.py` (nx=4, nu=1, **N=20**, `max_iter=10`) and quadrotor/rocket examples.
  - RoboticExplorationLab/tinympc-crazyflie-firmware (47★, **GPL-3.0**): https://github.com/RoboticExplorationLab/tinympc-crazyflie-firmware. Controllers in `examples/controller_tinympc_eigen*`, with TinyMPC as a submodule in `controller_tinympc_eigen_task`. Runs on **STM32F405 (Cortex-M4F)**, **f32**, a 12-state / 4-input quadrotor, NHORIZON 25, and an **older `tiny_AdmmWorkspace` API**.
  - TinyMPC/tinympc-px4 (MIT): https://github.com/TinyMPC/tinympc-px4. A PX4 module that runs on Pixhawk-class STM32H7.
  - TinyMPC/tinympc-crazyflie and tinympc-mujoco (Python reference + MuJoCo): https://github.com/TinyMPC/tinympc-mujoco.
  - GitHub's dependents graph shows 0, because the bindings use submodules.
- **3. Hot-path match:** Upstream `solve_admm` / `tiny_solve` → `backward_pass_grad`, `forward_pass`, `update_slack`, `update_dual`, `update_linear_cost`, `primal_residual_state`. Ours: `admm_solve_opt` → `riccati_backward_nx{4,2}_nu1_opt`, `riccati_forward_nx{4,2}_nu1_opt`, `slack_dual_res_opt`, f64x4 `lin_cost` / `dual_step`, at **1.98× Rattle / 1.90× backport**. **Specialized to nx=4,nu=1 and nx=2,nu=1 only.** That matches the Python cartpole examples, but **not** the Crazyflie or PX4 quadrotor (nx=12, nu=4).
- **4. Offline x86 workload:** tinympc-python `cartpole_example_mpc.py` (closed-loop MPC with N=20 for Nsim steps) and `cartpole_example_one_solve.py`, or upstream C++ `examples/cartpole_example.cpp` (NHORIZON 10, the same model as our oracle). No dataset is needed.
- **5. Injection:** Rebuild the `tinympc` wheel from a patched submodule, replacing `admm.cpp`'s `solve()` with a C shim that marshals `TinySolver` (Eigen `tinyMatrix`) into our `admm_solve_opt`. That is one FFI call per solve, which the ledger shows is required (per-iteration FFI gave 0.89×). No such shim exists today.
- **6. License:** TinyMPC and the bindings are MIT. The Crazyflie firmware fork is GPL-3.0.
- **7. Feasibility: Medium (Python cartpole only).** In the cartpole example the solve is most of the work per step, with pybind and numpy overhead per step (fraction unknown, needs profiling). Caveats: (a) our "orig" is a pure-Rust port and was **never timed against the upstream C++/Eigen build** (the oracle binary was used for bit-exact results only), so a 1.9× win over our Rust baseline may not be 1.9× over the real dependent. (b) Our port is f64 on x86, while Crazyflie and PX4 are f32 on Cortex-M4F/M7 with different dimensions. For MCU dependents the right metric is **cycles per MPC solve at 12×4, N=25** under emulation or DWT, which needs a new specialization.

### fluxkit

- **1. Distribution:** crates.io workspace: `fluxkit` (80 downloads), `fluxkit-core` (305), `fluxkit_math` (646), `fluxkit-hal` (313), `fluxkit-pmsm-sim` (186). All `no_std`, targeting motor-control MCUs. Upstream has 10★.
- **2. Dependents:**
  - Only intra-workspace revdeps, plus `as5048a-spi` (26 downloads), a magnetic encoder driver that depends on `fluxkit-hal` and `fluxkit_math` (from crates.io revdeps). It most likely uses only the types; its hot path is unverified.
  - I found **no application dependents**.
- **3. Hot-path match:** Fluxkit's own control ISR calls the `fluxkit_math` Clarke/Park/inverse-Park/SVPWM functions and the `fluxkit-core` PI. `fluxkit-pmsm-sim` provides the RK4 plant. Our `math_transforms_block` gets 1.56× / 1.28×, `foc_closed_loop_block` (`foc_long_horizon_50k`) gets **2.83× / 2.07×**, and `math_transforms_soa8` (8 motors) gets 6.42× / 2.57×. Our baseline is a port of Rust code, so the baseline mismatch is small here.
- **4. Offline x86 workload:** Fluxkit's own simulator-backed integration tests and examples (`fluxkit-pmsm-sim` closed loop). The SoA8 kernel suits a "fleet simulation" of many motors.
- **5. Injection:** `[patch.crates-io] fluxkit_math = { path = ... }` with an adapter that matches the `fluxkit_math` API. It does not exist today.
- **6. License:** MIT OR Apache-2.0.
- **7. Feasibility: Low.** There are no dependents. On the target MCU (Cortex-M4F/G4) the gains from AVX2 `f32x8` and `vroundps` do not apply. The Cody-Waite angle wrap and shared `sin_cos` might transfer; measure cycles per FOC tick on `thumbv7em` under QEMU or Renode. The host story is limited to sim throughput.

### libpower

- **1. Distribution:** crates.io `libpower` (0.2.0, about 2.8k downloads, **0 revdeps**), `no_std`, aimed at power-electronics MCUs. Upstream has 13★.
- **2. Dependents:** I found **none** (crates.io revdeps = 0; nothing on the GitHub dependents page).
- **3. Hot-path match:** N/A. Our kernels are the Clarke/Park/IPark/IClarke transforms, the SOGI-PLL, PI/PID/2P2Z/3P3Z controllers, and Butterworth/Chebyshev IIR filters, at **0.73–1.28×**. The tiny scalar kernels are slower through FFI. Upstream's Butterworth has a feedback-sign bug (unstable poles), which is our most useful finding here, more so than any speedup.
- **4. Offline x86 workload:** Only upstream's `benches/`.
- **5. Injection:** `[patch.crates-io]` with an API adapter. It does not exist.
- **6. License:** MIT.
- **7. Feasibility: Low.** There are no dependents, the gains are small, and the code runs on MCUs. Report the stability bug upstream instead.

### ruckig (no ledger; dependents inventory)

- **1. Distribution:** Many channels. PyPI wheel `ruckig` (0.19.4, about **440k downloads/month**, nanobind), a ROS package `ruckig` (released for humble, iron, jazzy, kilted, lyrical and rolling), CMake `find_package(ruckig)`, git submodule, and a crates.io `ruckig` (cxx bridge that compiles the C++; 1.9k downloads, 0 revdeps). The upstream clone is at 0.19.6. GitHub dependents graph: about 74 repos and 20 packages. Upstream has 1.5k★.
- **2. Dependents (verified):**
  - MoveIt 2 `moveit_core` (2.2k★, BSD-3): https://github.com/moveit/moveit2. `trajectory_processing/src/ruckig_traj_smoothing.cpp` (an offline smoothing adapter that calls `Ruckig::calculate` repeatedly) and `online_signal_smoothing/src/ruckig_filter.cpp` (MoveIt Servo, `Ruckig::update` every servo cycle). It is the only ROS index dependant.
  - franky (Franka FR3/Panda control, 397★, MIT): https://github.com/TimSchneider42/franky. `find_package(ruckig)`; motion generators call `update` inside the 1 kHz libfranka callback.
  - frankx (342★, LGPL-3.0, inactive since 2024): https://github.com/pantor/frankx. Ruckig as a submodule.
  - tesseract_planning (85★): https://github.com/tesseract-robotics/tesseract_planning. `time_parameterization/ruckig/src/ruckig_trajectory_smoothing.cpp`.
  - CoppeliaSim simRuckig plugin: https://github.com/CoppeliaRobotics/simRuckig. Submodule.
  - i2rt (YAM arm/flow base, 191★, MIT): https://github.com/i2rt-robotics/i2rt. Python, `i2rt/flow_base/flow_base_controller.py`. It pulls ruckig into `google-deepmind/mujoco_playground` (2.4k★) through a pin in `pyproject.toml`, not by direct use.
- **3. Hot-path functions (no port yet):** `Ruckig::update`/`calculate` → `TargetCalculator::calculate`. Per DoF, `PositionThirdOrderStep1::get_profile` runs the extremal profile search (`time_all_vel`, `time_acc0_acc1`, ...), which calls `roots::solve_cub` / `solve_quart_monic` and Newton `shrink_interval` (all in `roots.hpp`). Then `Block::calculate_block` synchronizes across DoFs, and `PositionThirdOrderStep2::get_profile` solves the time-synchronized profiles. Worth porting: the root solvers, plus a SIMD batch of the per-DoF Step 1 across DoFs. 7-DoF arms map naturally to 8 lanes, though the profile search is branchy.
- **4. Offline x86 workload:** Upstream `test/benchmark_target.cpp` (CMake `-DBUILD_BENCHMARK=ON`, randomized targets with seeds 42–44, reports mean and worst calculation time) is ready to run with no dataset. At dependent level: franky or MoveIt Servo in sim (`ruckig_filter`), the MoveIt `moveit_ros_benchmarks` planning pipeline with the Ruckig adapter (a heavy ROS install), or the tesseract time_parameterization unit tests.
- **5. Injection:** Rebuild from patched source: a ROS overlay workspace, a pip wheel rebuild, or `find_package` pointed at a patched install. LD_PRELOAD might work against the shared `libruckig.so` that the ROS and CMake installs use. That is unusual for this group and worth testing.
- **6. License:** MIT (the Ruckig Pro and cloud features are proprietary, but no port is needed for them). franky is MIT, frankx LGPL-3.0, MoveIt BSD-3.
- **7. Feasibility: High as a target, but nothing is ported yet.** It runs on x86_64/ARM64 robot PCs in f64, so x86 speedups transfer directly. The 1 kHz real-time loops make **worst-case `update` latency / jitter** a compelling metric, and the PyPI and ROS reach is large. Ruckig is most of the work in `update()`, but its share of a whole MoveIt or franky cycle is unknown and needs profiling.

### drifters (no ledger; dependents inventory)

- **1. Distribution:** crates.io `drifters-core`, `-eskf`, `-eqf`, `-gnss`, `-proto` and `-interop` (0.2.0; around 100 downloads each), `no_std` Rust. The workspace is at 0.3.0. Upstream (hewers/drifters) has 1★ and is 0BSD.
- **2. Dependents:** Only its own workspace crates (crates.io revdeps). I found **no external dependents**.
- **3. Hot-path functions (no port yet):** Per IMU sample, `add_imu` runs strapdown mechanization (`mechanization.rs`) plus a 21-state (or 15-state) covariance propagation Φ P Φᵀ + Q in `drifters-core/src/math/matrix.rs`. Measurement updates are Joseph form, with an optional UD factorization (`ud.rs`). The EqF engine is about 3× heavier. Worth porting: the dense 21×21 propagate/update, which is a classic SIMD and register-blocking target.
- **4. Offline x86 workload:** The built-in CLI covers this: `drifters replay` / `drifters eqf` on the **KF-GINS demo dataset** (160 MB, `scripts/fetch-kf-gins.sh`, SHA-pinned), `drifters gsdc` (GSDC 2023, about 3.7 GB), and `drifters comma` (comma2k19, 1–228 MB). There is also a ready MCU metric: `cargo xtask measure` gives exact **QEMU instruction counts per `add_imu`** on Cortex-M4/M7. For example, the 21-state ESKF costs 1.60M instructions on M4 with soft f64 and 89.3k on M7.
- **5. Injection:** Patch the workspace crates in place, or use `[patch.crates-io]` for an external consumer, of which there are none.
- **6. License:** 0BSD (permissive). The KF-GINS data comes from a GPL-3.0 repository; it is fetched, not copied.
- **7. Feasibility: Medium for a library-level demo, Low for dependent-level.** It has the best built-in MCU measurement in the group (exact QEMU instruction counts) and real dataset replay on x86, but no users.

### sfwa_ukf (no ledger; dependents inventory)

- **1. Distribution:** Header-only C++17 on Eigen. Consumed through CMake `FetchContent` or CPM, the ESP-IDF component registry (`sfwa/ukf`), PlatformIO (`sfwa/ukf` 1.0.0), and a Zephyr module. The upstream clone is 1.0.1-dev, and the 1.0.0 release is recent. Upstream has 531★. GitHub's dependents graph shows 0.
- **2. Dependents (code search for `UKF/Core.h` / `UKF::SquareRootCore`):**
  - sfwa/nmpc: https://github.com/sfwa/nmpc. Same author.
  - asymingt/deepdive (HTC Vive tracking, ROS, 48★, MIT, inactive since 2018): https://github.com/asymingt/deepdive. Uses the **pre-1.0 API**.
  - nxp-imx-support/imx95-dcc-qt: https://github.com/nxp-imx-support/imx95-dcc-qt. An NXP i.MX95 demo (ARM64 Linux); call site not inspected.
  - animeshshastry/quadx_software (2★, inactive since 2022), Alecajuice/ilemt-dual-rate-ukf, emrys-math/emrys-filter, and an existedinnettw/conan-recipes recipe.
  - All of these are small or stale, and most target the old API.
- **3. Hot-path functions (no port yet):** Each step does sigma-point generation (Cholesky `LLT` of P, or the SR-UKF `S`), propagates all 2N+1 sigma points through the user process model (embarrassingly parallel, a good fit for SoA SIMD), computes measurement mean, covariance and cross-covariance, and for the SR-UKF performs QR and `RankUpdate.h` Cholesky rank updates. Eigen already vectorizes dense operations, so the baseline is strong.
- **4. Offline x86 workload:** Upstream's `benchmark/` (Google Benchmark: `CoreBenchmark`, `SquareRootCoreBenchmark`, ...), and `examples/attitude_benchmark` (an `estimator` CLI scored on **BROAD and Sassari**, compared against VQF, Madgwick and Mahony) and `examples/euroc_benchmark` (EuRoC). For MCU: `examples/stm32h735_benchmark` and `esp32s31_benchmark` (with a `host.cpp` replay).
- **5. Injection:** Header-only, so patch the headers in a FetchContent override and rebuild. An Eigen-typed API wrapper would be needed.
- **6. License:** MIT (Eigen MPL-2.0).
- **7. Feasibility: Medium as a library-level target (excellent existing harnesses and datasets), Low for dependent-level** (no significant live dependents). It is used on ESP32 and STM32H7, so MCU metrics (the existing H735 and ESP32 benchmark projects) are as important as x86.

---

## Cross-cutting caveats

1. **The baseline is not what dependents run.** For the C and C++ libraries (Fusion, VQF, Betaflight, libfixkalman, TinyMPC), "orig" is our pure-Rust port timed on x86 with rustc. It was never timed against the upstream build the dependent actually uses: gcc `-Ofast` for Betaflight SITL, `-Os` for Betaflight H7, Eigen for TinyMPC, the Cython/C++ wheel for VQF. Before claiming any dependent-level speedup, time the upstream C/C++ on the same machine.
2. **MCU against x86.** Fusion (ZSWatch), VQF (SlimeVR), Betaflight, the TinyMPC Crazyflie and PX4 builds, cu-ahrs flight control, fluxkit, libpower and libfixkalman all run in production on Cortex-M, ESP32 or Xtensa, with no AVX2 or SSE2. The `bank8`, `f32x8`, `f32x4`, `vroundps` and `vsqrtsd` wins do not transfer. Only ruckig (robot PCs), the VQF Python wheel, `imufusion`, HDMapping, RPCS3 and tinympc-python are x86 or ARM64 hosts.
3. **Batch and SoA speedups need many independent streams.** No verified dependent runs 8 IMUs (Fusion bank8), 4 IMUs (uf_ahrs bank4) or 8 motors (fluxkit soa8) in lockstep. These only fit fleet simulation or bulk log post-processing.
4. **Specialization mismatch.** The TinyMPC kernels are nx4/nu1 and nx2/nu1 only; the real flying dependents use 12×4. The libfixkalman kernels are 3×1 and 2×1 only.
5. **Block APIs against per-sample APIs.** Betaflight, Fusion, uf-ahrs (cu-ahrs) and VQF dependents all call per sample. Our gains were measured on long blocks, so expect lower per-sample gains.
