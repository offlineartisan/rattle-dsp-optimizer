# Wave 5 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`gingerBill/gb`, `tsoding/markut`, `tsoding/dpcm`,
`cnlohr/badderapple`, `bisqwit/nescom`, `CoffeeBeforeArch/cuda_programming`).
Clones: `/tmp/rattle_dsp_scout/wave5/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

48 scored kernels, 0 confirmed T1/T2; all T3 + the T1-claim are needs_review exit-2.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | T1-DISPUTED | cuda `01_vector_addition/baseline/vectorAdd.cu:11` | int32 elementwise c=a+b, N=65536 | match none p=0.93; decide T1 p=0.59 m=0.23 nr | per-thread add32 trivial but parallel-map+bounds unproved (P9-shape); match says no-drop-in | **GPL-3.0-only COPYLEFT**; CUDA-only |
| 2 | T3 | dpcm `src/flac2dpcm.c:114-122` dpcm32-encode | 1st-order DPCM int32 diff | none p=0.69, sub32 p=0.31, reus 0.17 (highest); T3 p=0.38 nr | loop-carried previous, da_append growth, strided load; P5 proof possible | MIT — easiest clean win |
| 3 | T3-ambig | dpcm `src/dpcm.c:31-35` dpcm32_next_sample | streaming decode accumulate | none p=0.95; decide T4 p=0.34 vs T3 .29/T1 .24 — analyst T3 | persistent cursor/previous; trivially provable locally | MIT |
| 4-5 | T3 | cuda `02_matrix_mul` baseline `:15` + tiled `:19` matrixMul | int32 dense NxN matmul, k-loop MAC | T3 p=0.63/0.59 nr | int32 + 2-D indexing unproved; tiled adds P9 shmem/barrier | GPL-3.0-only; CUDA-only |
| 6-7 | T3 weak | cuda `05_convolution` 1d_naive `:17` + 1d_tiled `:23` | int32 1-D conv/FIR m=7 | T3 p=0.50/0.45 nr, LOW-CONF | fir_mac32-shaped tap MAC but int32+edge+map unproved (P3 bounds) | GPL-3.0-only |
| 8 | T4->T3 esc | badderapple `comp2/videocomp.c:61` ComputeDistance AVX2 | f32x8 MSE/MAE + hadd reduce over 8x8 | fir_mac_f32x8 0.16, reus 0.15; T4 p=0.53 vs T2 .41 nr | diff-then-square staging differs from magsq_fma; ONLY x86-64 SIMD candidate | MIT — needs reviewer T3 call |
| 9 | T4/T3? | badderapple `ba_play_audio.h:326` voice-mix | 4-voice fixed-point triangle mixer | T4 p=0.55 vs T2 .29 nr | P5 nearest but triangle-fold+mix novel; prove locally | MIT; ch32v006 + x86 sim |
| 10 | T4/T3/T2 | dpcm `flac2dpcm.c:98-102` s16->s32 upscale | (double)s16/INT16_MAX*INT32_MAX | T4 p=0.37 vs T3 .30/T2 .29 nr | no f32/f64 convert kernel in catalog | MIT |
| 11-14 | T4 near-miss | gb `gb_math.h` quat_mul `:1781-1808`; vec dot+mag `:1214-1230`; float44/33_mul `:1504-1524`/`:1415-1433`; lerp/smoothstep `:1941-1954` | Hamilton product; short-vector dot; 3x3/4x4 matmul; 2-tap affine | T4 p=0.79-0.92; runners cmul32/fir_mac32 <=0.18 | quat 4-lane signs differ (cmul32 unusable); small-dot below fir_mac granularity; P7 nearest for matmul | public domain (no LICENSE file) |
| Firm A | T4 | gb cross/reflect/refract, half<->float, fast_exp, quake_rsqrt, sin/cos Horner (MSVC-only; default wraps libm), quat_slerp, mat4_inverse | graphics/transcendental math | match none p>=0.89 | no transcendental/convert/inverse kernels | public domain |
| Firm B | T4 | dpcm dpcm1-encode `:141-158`, dpcm1_next_sample `:37-54`, packed_u1_append `:16-29` | delta-modulator, needle decode, bitpacker | T4 p=0.83/0.83/1.0 sel | comparator+accumulate+bitpack; P3/P6-style new proof; bitpacker out-of-scope I/O | MIT |
| Firm C | T4 | badderapple LFSR+echo, float refsynth, EmitEdge SWAR deblock, vertical deblock+dither, PixelBlend, vpx_read, exp-golomb+huffman, k-means, ba_play_frame, ssd1306 bitbang, GPU deblock/Lucas-Kanade | audio/video/ML kernels | match none p>=0.99 mostly | entropy codecs, LUT deblock, clustering; GPU/RISC-V items out of scope | MIT (+BSD libvpx PATENTS lineage note) |
| Firm D | T4 | markut ring.jai, millis.jai, slice_chat_log, resync loop, hex->RGBA; nescom music.a65 ProcessVibrato | orchestration/metadata; 6502 vibrato control | T4 p=0.93-1.0 | markut delegates ALL AV to ffmpeg CLI; nescom has ZERO true DSP kernels (6502, wrong target) | markut MIT; **nescom GPL-2.0** |
| Firm E | T4 | cuda sumReduction diverged/coop-groups, histogram global/shmem, conv2d 7x7 | reductions, atomics, 2-D stencil | T4 p=0.66-0.96 | no reduction/histogram/2-D kernels; coop-groups widest gap | GPL-3.0-only; CUDA-only |

## Escalation (ordered by value)

1. Integer dot/FIR + parallel-map/tiling glue — unlocks 4 cuda T3s + gb small-dot/matmul (fir_mac32->int32 + P9 map + P3 bounds); cuda half blocked by GPL-3.0/CUDA-only.
2. P5 telescoping-window DPCM diff/accumulate — unlocks dpcm K1/K2 (MIT, scalar C, easiest clean win).
3. magsq_fma_f32x8 diff-then-square-reduce — unlocks badderapple AVX2 k9, the only x86-64 SIMD fit (MIT).
4. New quat proof (cmul32 unusable) + small-vec dot generalization (gb, public domain).
5. Convert/scale kernels f16<->f32, s16->s32-f64 (gb + dpcm).
6. Fresh-proof families: delta-modulation/bitpack, entropy codecs (VPX/Huffman/exp-golomb), LFSR/echo, triangle-fold mix, deblock LUTs, transcendental/poly, mat-inverse, histograms/atomics/reductions, 2-D stencils, clustering.
7. Out of scope: RISC-V-only bitbang, CUDA-training Python, 6502 asm, Jai orchestration.

## Licenses

- Clean: dpcm MIT, badderapple MIT, markut MIT, gb public domain (no LICENSE file; contribution-friendly, no CLA/AI-policy).
- **Copyleft (never into dsp_core)**: cuda_programming GPL-3.0-only, nescom GPL-2.0.
- dpcm vendored DSP (dr_flac predictors, stb_vorbis MDCT, miniaudio resamplers) deliberately unscored — flag if a future shard claims them.
- badderapple: vpx BSD+PATENTS lineage note; rawdraw licensee-choice take-as-MIT; hufftreegen PD/MIT/BSD/CC0.
- No CONTRIBUTING/CLA/DCO/AI-policy in any shard.

## Unresolved

- Human tier calls: cuda vecAdd T1 (.59) vs match-none (.93); dpcm K2 analyst-T3 vs decide-T4; badderapple k9 T4 (.53) vs T2 (.41); gb quat_mul T4 (.79) vs T3-via-cmul32; dpcm K6 3-way split; badderapple k1/k12.
- Batched-not-scored cuda variants + deliberately-unextracted badderapple loops inherit family tiers without individual scores.
