# Fork Migration & Repository Slimming Plan

This document tracks moving the 63 per-library DSP ports, proofs, and ledgers out of `rattlecage` into per-library direct forks under `~/code/rattle-scratchpad/<FORK-NAME>` (branch `rattle-opt`), leaving `rattlecage` as a focused repository containing:

**Status: Complete (2026-12-22).** All **63/63** library ports, proofs, and ledgers have been migrated into per-library direct forks under `~/code/rattle-scratchpad/<FORK-NAME>/rattle_opt/` (branch `rattle-opt`), verified with zero axioms against `@rattle_dsp_proofs//dsp_core`, and removed from `main` (~222 MB). The exact pre-slim tree is preserved only in a local backup branch, not on GitHub.

| Kept in `rattlecage` | Purpose |
|---|---|
| [`skills/`](../../skills/) | The six agent skills (`rattlecage-scout`, `rattlecage`, `rattlecage-synth`, `rattlecage-pr`, `rattle`, `antt`) |
| [`proofs/`](../../proofs/README.md) | Standalone portable Bazel proof collection (`rattle_dsp_proofs`, currently `proofs/dsp_core/` — 152 KB) |
| [`toolchain/`](../../toolchain/README.md) | The pinned Rattle commit and our AVX-512 patch. `./start toolchain` downloads the compiler, proof assistant and x86-64 model sources from Anthropic |
| [`demo/`](../../demo/README.md), [`docs/`](../../docs/), [`hello/`](../../hello/) | Self-contained 4-bug demo, methodology docs, migration/matching tools, and upstream summary |

| Moved out during batch migration | Size | Destination |
|---|---:|---|
| `dsp_flow/<63 libs>` | 204.9 MB | Per-library direct forks under `~/code/rattle-scratchpad/<FORK-NAME>` (branch `rattle-opt`) |
| `prototypes/<63 libs>` | 7.6 MB | Same per-library direct forks (`<FORK>/rattle_opt/`), consuming `@rattle_dsp_proofs//dsp_core` |
| `dsp_flow/showcase/` + `dsp_flow/blog/` | 0.3 MB | Keep summary docs in `docs/` or archive before deleting `dsp_flow/` |
| `prototypes/<14 music/GEDK prototypes>` (`gedk_faust_opt`, `p01..p10`, `router_floor`, `strata`, `synth_lab`) | 9.1 MB | Archive onto `synth-instruments` (local) or move to `gedk`, then remove `prototypes/` |

**Total removed from `rattlecage` once all batches land:** **~222 MB** (leaving `proofs/` at ~152 KB for shared proofs).

---

## Migration rule (no data loss)

1. Never delete a library from `dsp_flow/<slug>` or `prototypes/<slug>` until its fork checkout at `~/code/rattle-scratchpad/<FORK-NAME>` (branch `rattle-opt`) has:
   - `rattle_opt/MODULE.bazel` consuming `@rattle` and `@rattle_dsp_proofs//dsp_core`
   - All `prototypes/<slug>` Rattle sources & proofs ported cleanly (`//dsp_core` → `@rattle_dsp_proofs//dsp_core`)
   - `bazel test --disk_cache="$HOME/.cache/rattle-bazel-disk-cache" @rattle_dsp_proofs//dsp_core:dsp_core_test //...` passing with **0 axioms**
   - `rattle_opt/FLOW_LEDGER.md` and `rattle_opt/TARGET_SHEET.md` committed on branch `rattle-opt` (pushed to `origin rattle-opt` if desired, never into upstream PR branches).
2. Before removing `dsp_flow/` and `prototypes/` from `main`, keep the final pre-slim commit in a local backup branch so the full historical snapshots stay reachable locally.
3. Use [`docs/dsp/tools/migrate_to_fork.py`](tools/migrate_to_fork.py) to automate cloning, rewriting `//dsp_core` → `@rattle_dsp_proofs//dsp_core`, generating `MODULE.bazel`/`.bazelrc`, and verifying `bazel test` per batch:

```sh
# Dry run a batch first:
python3 docs/dsp/tools/migrate_to_fork.py --batch 1 --dry-run

# Execute and verify Batch 1:
python3 docs/dsp/tools/migrate_to_fork.py --batch 1
```

---

## Batch schedule (63 libraries)

### Batch 0 — Pilot (Done)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB | Status |
|---|---|---|---:|---:|---|
| `mrtklib` | `h-shiono/MRTKLIB` | `MRTKLIB` | 0.22 | 0.15 | **Done** (`~/code/rattle-scratchpad/MRTKLIB`, branch `rattle-opt`, direct C FFI + target sheet + Apple M4 MacBook Air verified) |

### Batch 1 — C Flagship & Active Upstream Libraries (10 libraries, 28.0 MB)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `miniaudio` | `mackron/miniaudio` | `miniaudio` | 0.40 | 0.08 |
| `kissfft` | `mborgerding/kissfft` | `kissfft` | 1.25 | 0.20 |
| `liquid_dsp` | `jgaeddert/liquid-dsp` | `liquid-dsp` | 15.24 | 0.09 |
| `rnnoise` | `xiph/rnnoise` | `rnnoise` | 0.32 | 0.12 |
| `speexdsp` | `xiph/speexdsp` | `speexdsp` | 0.51 | 0.15 |
| `cmsis_dsp` | `ARM-software/CMSIS-DSP` | `CMSIS-DSP` | 1.09 | 0.13 |
| `bitshuffle` | `kiyo-masui/bitshuffle` | `bitshuffle` | 3.38 | 0.08 |
| `csdr` | `ha7ilm/csdr` | `csdr` | 1.18 | 0.03 |
| `ft8_lib` | `kgoba/ft8_lib` | `ft8_lib` | 0.39 | 0.14 |
| `libcorrect` | `quiet/libcorrect` | `libcorrect` | 0.27 | 0.33 |

### Batch 2 — Remaining C Libraries (9 libraries, 16.5 MB)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `libfixkalman` | `sunsided/libfixkalman` | `libfixkalman` | 1.23 | 0.07 |
| `libfixmath` | `PetteriAimonen/libfixmath` | `libfixmath` | 0.55 | 0.11 |
| `pocketsdr` | `tomojitakasu/PocketSDR` | `PocketSDR` | 1.72 | 0.04 |
| `savgol_filter` | `Tugbars/Savitzky-Golay-Filter` | `Savitzky-Golay-Filter` | 2.01 | 0.07 |
| `sleef` | `shibatch/sleef` | `sleef` | 0.31 | 0.08 |
| `wavelib` | `rafat/wavelib` | `wavelib` | 1.85 | 0.07 |
| `fusion_ahrs` | `xioTechnologies/Fusion` | `Fusion` | 9.78 | 0.09 |
| `pan_tompkins` | `hooman650/Pan-Tompkins-FixedPoint` | `Pan-Tompkins-FixedPoint` | 6.91 | 0.12 |
| `tomopy_libtomo` | `tomopy/tomopy` | `tomopy` | 0.48 | 0.11 |

### Batch 3 — C++ Audio & Embedded DSP Libraries (10 libraries, 15.1 MB)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `signalsmith_dsp` | `Signalsmith-Audio/dsp` | `dsp` | 1.89 | 0.15 |
| `cycfi_q` | `cycfi/q` | `q` | 1.18 | 0.10 |
| `daisysp` | `daisyaudio/DaisySP` | `DaisySP` | 1.28 | 0.12 |
| `iir1` | `berndporr/iir1` | `iir1` | 1.79 | 0.02 |
| `teensy_audio` | `PaulStoffregen/Audio` | `Audio` | 0.53 | 0.11 |
| `brainflow` | `brainflow-dev/brainflow` | `brainflow` | 3.48 | 0.10 |
| `openjph` | `aous72/OpenJPH` | `OpenJPH` | 2.38 | 0.17 |
| `ruckig` | `pantor/ruckig` | `ruckig` | 0.56 | 0.15 |
| `tinympc` | `TinyMPC/TinyMPC` | `TinyMPC` | 0.20 | 0.06 |
| `zfp` | `llnl/zfp` | `zfp` | 1.16 | 0.27 |

### Batch 4 — Remaining C++ & Scientific Libraries (11 libraries, 42.3 MB)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `aff3ct` | `aff3ct/aff3ct` | `aff3ct` | 1.91 | 0.14 |
| `alp` | `cwida/ALP` | `ALP` | 2.50 | 0.23 |
| `arrus_das` | `us4useu/arrus` | `arrus` | 0.64 | 0.03 |
| `dmt` | `pravirkr/dmt` | `dmt` | 5.17 | 0.07 |
| `scopehal_filters` | `ngscopeclient/scopehal` | `scopehal` | 0.44 | 0.02 |
| `sfwa_ukf` | `sfwa/ukf` | `ukf` | 0.17 | 0.15 |
| `sptk` | `sp-nitech/SPTK` | `SPTK` | 0.23 | 0.08 |
| `vqf` | `dlaidig/vqf` | `vqf` | 14.34 | 0.04 |
| `libpower` | `shishir-dey/libpower` | `libpower` | 6.83 | 0.12 |
| `radar_toolkit` | `abdulrahman-1212/Radar-Signal-Processing-Toolkit` | `Radar-Signal-Processing-Toolkit` | 0.34 | 0.03 |
| `silent_ear` | `neurabytelabs/silent-ear` | `silent-ear` | 13.02 | 0.04 |

### Batch 5 — Native Rust DSP Libraries (19 libraries, 85.4 MB)
| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `adaptif` | `bglid/adaptif` | `adaptif` | 4.33 | 0.10 |
| `dasp` | `RustAudio/dasp` | `dasp` | 12.05 | 0.16 |
| `drifters` | `hewers/drifters` | `drifters` | 0.21 | 0.15 |
| `fast_image_resize` | `Cykooz/fast_image_resize` | `fast_image_resize` | 0.75 | 0.09 |
| `fluxkit` | `gmmyung/fluxkit` | `fluxkit` | 6.26 | 0.11 |
| `fundsp` | `SamiPerttu/fundsp` | `fundsp` | 0.52 | 0.12 |
| `futuredsp` | `FutureSDR/FutureSDR` | `FutureSDR` | 1.91 | 0.12 |
| `idsp` | `quartiq/idsp` | `idsp` | 1.16 | 0.17 |
| `labrador_ldpc` | `adamgreig/labrador-ldpc` | `labrador-ldpc` | 0.42 | 0.11 |
| `libblur` | `awxkee/libblur` | `libblur` | 2.38 | 0.44 |
| `osclet` | `awxkee/osclet` | `osclet` | 3.33 | 0.20 |
| `pcodec` | `pcodec/pcodec` | `pcodec` | 5.15 | 0.04 |
| `qdft` | `jurihock/qdft` | `qdft` | 13.58 | 0.10 |
| `reed_solomon_simd` | `AndersTrier/reed-solomon-simd` | `reed-solomon-simd` | 0.94 | 0.08 |
| `rubato` | `HEnquist/rubato` | `rubato` | 8.28 | 0.29 |
| `rustfft` | `ejmahler/RustFFT` | `RustFFT` | 0.53 | 0.19 |
| `sdr_rs` | `adamgreig/sdr-rs` | `sdr-rs` | 5.50 | 0.02 |
| `sonora` | `dignifiedquire/sonora` | `sonora` | 1.58 | 0.12 |
| `uf_ahrs` | `jettify/uf-ahrs` | `uf-ahrs` | 11.17 | 0.06 |

### Batch 6 — Missing GitHub Forks Created & Migrated (3 libraries, 16.2 MB — Done)
Created `offlineartisan/biquad-rs`, `offlineartisan/pffft`, and `offlineartisan/stmlib`, migrated all 3 into `~/code/rattle-scratchpad/`, verified zero axioms + `bazel test`, and committed on branch `rattle-opt`.

| Slug | Upstream | Fork (`offlineartisan/*`) | `dsp_flow` MB | `prototypes` MB |
|---|---|---|---:|---:|
| `biquad_rs` | `korken89/biquad-rs` | `offlineartisan/biquad-rs` | 5.01 | 0.19 |
| `pffft` | `marton78/pffft` | `offlineartisan/pffft` | 9.57 | 0.20 |
| `stmlib_plaits` | `pichenettes/stmlib` | `offlineartisan/stmlib` | 1.13 | 0.12 |

### Non-library prototypes & miscellaneous (9.4 MB — Archived)
- **14 music / GEDK prototypes (`9.12 MB`):** `gedk_faust_opt`, `p01..p10`, `router_floor`, `strata`, `synth_lab` — preserved on local branch `synth-instruments` (`5bc049dee`).
- **`dsp_flow/showcase/` (`0.26 MB`) & `dsp_flow/blog/` (`0.03 MB`):** Preserved in a local backup branch.
- **Uncommitted `libblur`/`libcorrect` WIP edits from `/home/offlineartisan/rattle` (65 files):** Preserved on local branch `wip/libblur-libcorrect-2026-12` (`64ea786bb`).
