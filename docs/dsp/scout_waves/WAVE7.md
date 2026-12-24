# Wave 7 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`TheCherno/GPUCompute`, `TheCherno/AnimatedSpriteCompression`,
`gingerBill/odin-sokol`, `tsoding/r8`, `cnlohr/rv003usb`, `CoffeeBeforeArch/mmul`).
Clones: `/tmp/rattle_dsp_scout/wave7/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

28 scored kernels (5 Tier-3 Partial, 23 Tier-4 Gap incl 4 ambiguous), 1 shard with
zero kernels (odin-sokol). Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | T3 | mmul `baseline/benchmark.cpp:13` serial_mmul | naive ijk SGEMM f32 | fir_mac32 p=0.82, reus 0.19; T3 p=0.96 | f32-vs-i32-fixed precision + loop-trip proof new; P4 may transfer | **GPL-3.0-only COPYLEFT** — do not copy |
| 2 | T3 | mmul `:25` parallel_mmul (+row-split harness) | f32 SGEMM, std::thread rows | fir_mac32 0.71/0.19; T3 0.85 | rank-1 gap + P9 disjoint-slice; harness quirk (num_threads-1) | GPL-3.0-only |
| 3 | T3 | mmul `blocked/:12` blocked_mmul (+twins) | 16-wide cache-blocked f32 SGEMM | fir_mac32 0.57/0.16; T3 0.95 | f32 precision + 5-deep tiled loop-nest equivalence | GPL-3.0-only |
| 4 | T3 | mmul `blocked_column/:13` (+twins) | column-chunk 16-wide tiled SGEMM | fir_mac32 0.58/0.12; T3 0.93 | f32 + permuted-traversal equivalence + col-slice P9 | GPL-3.0-only |
| 5 | T3 | mmul `blocked_column_multi_output/:12` (+twin) | 2-D 16x16 output-tile SGEMM | fir_mac32 0.58/0.14; T3 0.90 | largest: f32 + 6-deep 2-D tiling equivalence | GPL-3.0-only |
| 6 | T4 AMBIG | rv003usb `color_utilities.h:140-175` FastMultiply | u32 shift-add software multiply | none (mul32 0.01); T4 0.63->0.69 nr (2 runs) | likely T3 via mul32 + loop-invariant glue, else new shift-add proof | MIT-x11-or-NewBSD |
| 7 | T4 AMBIG | r8 `r8.c:250-262` play_audio_channels | 4ch s16 additive mix, 2048-sample PCM | none (add32 0.07); T4 0.65/T3 0.33 nr | i16 signed-overflow UB vs add32 semantics; prove locally | MIT |
| 8 | T4 AMBIG | rv003usb `demo_touchpad.c:66-96` main loop | capacitive baseline subtract + axis select + >>5 scale | none; T4 0.72->0.76 nr (2 runs) | possible T3 via sub32 + glue | MIT |
| 9 | T4 weak-partial | AnimatedSpriteCompression `mat4.cpp:42-59` matmul | 4x4 f32 row-major, 16 dot-4s | none (fir_mac32 0.23); T4 0.85 sel; simd_relevant nr | 4-tap dots too short for fir_mac lemmas; incidental engine math | Apache-2.0 |
| 10 | T4 | AnimatedSpriteCompression `:270-279` ChannelDiff | max-abs u8x4 ARGB diff -> int32 | none; T4 0.98 | no byte-SIMD integer kernels | Apache-2.0 |
| 11 | T4 | rv003usb `:197-228` TweenHexColors | u8 fixed-point rounded lerp | none; T4 0.88 | needs u8-rounding variant proof | MIT-x11-or-NewBSD |
| 12 | T4 | r8 `:152-201` ADSR engine | f32 linear attack/decay/release + sustain + gate | none; T4 0.94 | no envelope kernel; div-by-zero risk -> P4 finiteness | MIT |
| 13 | T4 | rv003usb `:14-83` EHSVtoHEX | fixed-point HSV->RGB 6-sextant ramp | none; T4 0.95 | div-by-43 ramps != dsp_core windows | MIT-x11-or-NewBSD |
| 14 | T4 | rv003usb `.S:673-729` handle_se0_keepalive | SE0 keepalive HSI-trim integrator servo | none; T4 0.96 | P6-adjacent servo; control-loop proof needed | MIT |
| 15 | T4 | r8 `:143-150` NCO | u32 DDS phase accum + top-8-bit index | none; T4 0.99 | no NCO/DDS kernel; u64->u32 precision local (P5) | MIT |
| 16 | T4 | r8 `:203-221` waveshaper+LFSR | pulse/tri/saw + 16-bit Galois LFSR + scale | none; T4 0.99 | no waveshaper/LFSR kernel | MIT |
| 17 | T4 | r8 `:132-141` wave tables | triangle+sawtooth int8[256] init | none; T4 1.00 | local P5-style exact-init; runs once | MIT |
| 18 | T4 | AnimatedSpriteCompression `:170-235` WriteDeltaFrame | frame differencing + RLE packetization | none; T4 0.99 | control-flow codec; P9 N/A; entropy via LZ4/ZSTD APIs | Apache-2.0 |
| 19 | T4 | AnimatedSpriteCompression `:627-638` Deserialize4 (+5 sites) | skip/copy packet reconstruct via memcpy | none; T4 1.0 | pointer-chasing memcpy; P3-bounds-elision conceivable only | Apache-2.0 |
| 20 | T4 | rv003usb `usbcrcexamples.c:104-173` CRC5 loops | USB CRC5 bit-at-a-time naive + branchless | none; T4 0.99 | GF(2) polynomial division outside catalog | PD-or-MIT-x11/NewBSD/CC0 |
| 21 | T4 | rv003usb `crc-examples-both-table-and-bit.c:118-177` CRC5 table (+CRC16 twin) | 256-entry table build + lookup | none; T4 1.0 | table<->bitwise equivalence + GF(2), both absent | same PD-or-* header |
| 22 | T4 | rv003usb `.S:338-400` RX path | NRZI-decode + bit-unstuff + inline CRC | none; T4 1.0 | new GF(2) serial-CRC proof | MIT; RV32EC bare-metal only |
| 23 | T4 | rv003usb `.S:905-970` TX path | NRZI-encode + bitstuff + inline CRC | none; T4 0.99 | mirrors RX incl timing | MIT; RV32EC only |
| 24 | T4 | GPUCompute `Compute.glsl:6` main | shadertoy fractal accumulation, GLSL460 | none; T4 0.99 exit-0 | transcendental iterative graphics; no FIR/biquad/cmul/FFT | Unlicense (public domain); GPU-only |
| 25 | T4 | GPUCompute `Main.cpp:78` dispatch grid | ceil-div workgroup sizing | none (div32 0.01); T4 0.99 | trivial 2-line arithmetic, not signal processing | Unlicense |
| 26 | T4 | r8 `:380-396` main-loop timing | fmodf scheduler + 100Hz clock accum | none; T4 0.98 | not DSP compute | MIT |
| 27 | T4 | rv003usb `.S:471-515` PID dispatch | token check + validation + jump table | none; T4 1.0 | pure control/state-machine | MIT; RV32EC only |
| 28 | T4 | mmul `mkl_sgemm.cpp:35` cblas_sgemm | vendor BLAS SGEMM reference | none; T4 0.82 | opaque library call; perf baseline only | GPL-3.0-only + proprietary MKL |
| N/A | — | odin-sokol (whole shard) | none: triangle demo + 30 FFI wrappers + 1444-line type decls + tick plumbing | zero Jev calls (nothing to score) | no DSP ops (grep-verified); no sokol_audio module | **UNCLEAR** (no LICENSE/README/headers); vendored sokol headers zlib |

## Escalation

- **Tier-3 glue queue (actionable, GPL-blocked)**: ranks 1-5 share one fir_mac32 glue family: (a) f32-precision MAC semantics, (b) loop-nest equivalence of increasing depth (serial < row-parallel+P9 < 5-deep tiled < permuted+col-slice P9 < 6-deep 2-D). FIRST STEP: check whether fir_mac_f32x8/P8 (precision-correct, Jev-ranked only 0.02-0.11 vs fir_mac32 0.57-0.82) is the better anchor. GPL bars lifting mmul code — glue must be clean-room from dsp_core side.
- **Human-review queue (4 ambiguous)**: FastMultiply->mul32 T3?; play_audio_channels->add32 (blocked by i16 UB); touchpad->sub32?; mat4 simd_relevant? Plus mmul f32x8 re-anchor question.
- **Tier-4 new-proof families**: (a) GF(2) serial-CRC/NRZI + table<->bitwise equivalence (20-23); (b) u8/u32 fixed-point rounding lerp, div-by-43 HSV ramps, HSI-trim servo (P5/P6-adjacent; 11,13,14); (c) synth voice chain: NCO/DDS, ADSR (+P4 div-zero audit), waveshaper/LFSR, wavetable init (12,15-17); (d) byte-SIMD u8 abs/max reduction (10). NOT RECOMMENDED: control/codec/memcpy (18,19), transcendental graphics (24), trivial dispatch/timing/PID (25-27), opaque MKL (28).

## Licenses

- mmul **GPL-3.0-only copyleft** (ranks 1-5, 28); odin-sokol **UNCLEAR** (no clearance, no copying).
- r8 MIT + PD/MIT/zlib thirdparties, but vasm6502 asm binaries license-unclear (bare URL, no text).
- rv003usb MIT + PD-or-*/MIT-x11-or-NewBSD headers + WCH vendor-restrictive bootloader file (Qinheng-MCU-only, do not lift).
- AnimatedSpriteCompression Apache-2.0 + BSD-2 LZ4 / zstd-PATENTS / PD-stb / BSD-GLEW.
- GPUCompute Unlicense + dual MIT/PD vendored stb (excluded, non-upstream).
- No CONTRIBUTING/CLA/AI-policy signals in ANY shard.

## Unresolved

- mmul: f32x8 misrank question; README-advertised CUDA benchmarks absent (zero .cu sources); all decide calls exit-2 on dsp_reuse noul (tiers valid, reuse-confidence low).
- rv003usb k8/k10 needs_review (2 runs each) await human verdict; build flags unverified (ch32fun.mk submodule empty).
- r8 k5 mixdown needs_review; vendored raylib raudio.c/miniaudio unexamined third-party DSP; fake6502.c body not line-read (grep hits false positives); PPU upload unscored (zero compute); vasm6502 binaries license-unclear.
- AnimatedSpriteCompression K4 simd_relevant nr; GetMin helper deliberately unscored; C# prototypes batched.
- GPUCompute vendored stb_image.h v2.30 third-party decode kernels deliberately unscored.
- odin-sokol vendored sokol_app.h/gfx.h bodies not line-read (license blocks; keyword-grep only) — low residual risk.
