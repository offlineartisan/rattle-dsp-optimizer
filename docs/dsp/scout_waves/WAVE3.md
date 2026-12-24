# Wave 3 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`bisqwit/crt-filter`, `bisqwit/animmerger`, `raysan5/rfxgen`,
`raysan5/physac`, `cnlohr/rtl_waterfall`, `cnlohr/airspydump`).
Clones: `/tmp/rattle_dsp_scout/wave3/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

Zero exit-1 Jev errors. Only 2 confident partials; no Tier 1 selected; every T2 claim
is needs_review with margin <= 0.12.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | 3 Partial sel | crt-filter `crt-filter.cc:104` ScaleOne | f32 strided weighted dot-product, omp simd | fir_mac32 p=0.71, T3 p=0.88 sel, reus 0.23 | stride xinc + density_rev post-scale | **UNCLEAR** (no grant, all-rights-reserved) — top tech pick, license-blocked |
| R02 | 3 Partial | physac `src/physac.h:1902` MathVector2 batch | f32 2-wide dot/cross/add/sub/normalize | T3 p=0.80 exit0, reus 0.31 (highest) | sqrtf+rcp normalize, width-2 scalar | zlib — easiest ACTIONABLE pick |
| R03 | 3 Partial | rfxgen `src/rfxgen.h:350-360` phaser | f32 1024-ring swept delay, &1023 mask | T3 p=0.77 nr | P3 covers mask only; comb+swept iphase new | zlib |
| R04-09 | 3 Partial | physac `:1717` Velocity, `:1675` friction, `:1317` CircleCircle, `:1964` Mat2, `:1631` Impulses, `:1857` Clip | Euler/solvers/SAT/clip, f32 | T3 0.57-0.64 | sin/cos, sqrtf+cone, magsq-shaped dist, cmul-shaped apply, early-out+div, alpha lerp | zlib |
| R10-11 | AMBIG T3/T4 | physac `:1567` Forces, `:1367` CirclePolygon, `:1731` CorrectPositions, `:1756` GetSupport | solver/SAT fragments | splits within 0.03-0.08 | argmax/early-out/mass-div | zlib; needs human tier call |
| R12 | T4* | rfxgen `:507-525` resonant LPF | 2-state swept-coeff LP + clamps | T4 p=0.53 nr | biquad+swept-coeff glue possible (P4/P6) | zlib |
| R13 | analyst-T3 | waterfall `:423-436` magsq bin-average | magsq sum 128 bins + norm + peak | Jev gap 0.51/part 0.35 | f64-vs-f32x8 precision bridge | UNCLEAR main file |
| R14 | T3/T4 bdy | airspy `iq_to_image.c:77-89` mag loop (+2 mirrors) | scalar sqrtf(I^2+Q^2) | reus 0.43 to mag_fma_f32x8, T4 p=0.48 | vectorize + sqrt/rounding (P4/P8) | MIT |
| R15 | 3 Partial lo-conf | airspy `topside_record.c:144-160` decimator | boxcar sum/DECIMATE int16->int32 | T3 p=0.41, conf ~0.8/4 | variable-D + trunc div + repack; P5-style proof | MIT |
| R16 | 3 Partial | animmerger `palette.hh:63-118` GammaColorVec | f32x4 RGBA ALU+clamp | T3 p=0.41 (T2 .25/T4 .28) | no f32x4 ALU kernel; P8 pattern only | **GPL-2.0 COPYLEFT** |
| R17 | 3? gap-lean | crt-filter `:44` ConvertPlane + `:516` merge | u32 shift/mask extract + short add | T3 p=0.48 nr (below 0.8 bar) | add32 covers final add only | UNCLEAR |
| R18 | T2?? weak | rfxgen `:537-550` 8x supersample accum | accum + 0.2 scale + clamp | T2 p=0.43 m=0.04, fir_mac32 0.37 structural | inputs are nonlinear-chain outs, not tap line — likely T3/T4 | zlib |
| R19 | T2 weak | animmerger `palette.cc:54-79` ColorCompare RGB/CIE76 | sum-of-squares u8/int + f64 Lab | T2 p=0.45 | int-domain + alpha term; comp unproven | GPL-2.0 |
| R20 | T2 weak | animmerger `align.cc:26-71` GetLuma | fixed-point (8R+16G+3B+13)/27 | T2 p=0.43 | tiny int dot; mul/add32 comp in principle | GPL-2.0 |
| R21 | T2?? | airspy `fix32_fft.h:329-391` butterfly | radix-2 DIT Q31 | T2 p=0.35 m=0.03, cmul32+add/sub claim | >>1 scaling + FIX_MPY rounding wrapper (P2/P5) | MIT — confirm composition first; highest license value |
| R22 | T2?? | rfxgen `:527-530` one-pole HP | 1-pole IIR + swept coeff | T2 p=0.33 m=0, contradicts match none 0.97 | treat T3/T4 | zlib |
| R23 | T4 (T2 sig) | airspy `fix32_fft.h:318-321` twiddle | Q31xuint32 complex rotation | try cmul32 0.20, T4 p=0.41 | mixed-sign widening + truncation vs cmul32 | MIT |
| R24 | T4 ambig | waterfall `:409-413` IQ dequant | u8->f64 affine x65536 | decide comp 0.46/gap 0.30/part 0.22 | u8->f64 + f64-outside-catalog | UNCLEAR |
| R25+ | T4 sel | Transcendental wall (12+ kernels) | exp/sin/pow (crt), CIEDE2000/Lab-cbrt/pow (anim), sinf+noise/slide (rfxgen), exp colormap (waterfall), atan2 hue (airspy) | none p~1.0 | zero dsp_core transcendental coverage; local-proof track | mixed (see shard rows) |
| R25+ | T4 sel | FFT/fixed cluster | FFTW 65536-pt call (waterfall, external lib); FIX_MPY Q31 (p=1.0), bit-reversal (p=1.0) (airspy) | none | full from-scratch FFT oblig; airspy is the clean MIT vehicle | MIT / UNCLEAR |
| R25+ | T4 sel | int/color/video/control | box-blur x3 (P5 future), desat clamp (P3 future), mask/upscale (crt); FS scatter, NeuQuant, Yliluoma1, YUV avg (anim); inertia, manifolds, solver loop p=1.0 (physac); callback min/max (airspy) | none | new proofs each | mixed |

## Escalation

1. **Transcendental wall dominates** (12+ kernels: sin/cos/exp/pow/atan2/cbrt/sqrtf-libm) — dsp_core has zero coverage; local-proof track, not catalog reuse.
2. **Q31 rounding semantics** (FIX_MPY dither vs >>32, butterfly >>1 scaling, twiddle mixed-sign trunc) block airspy FFT cluster from cmul32/add32/sub32 composition — needs scale-aware wrappers; airspy (MIT) is the clean vehicle.
3. **FFT from scratch** has no catalog entry; waterfall FFTW is an external-lib call — deprioritize.
4. **Sliding-window/boxcar** (crt blur.hh, airspy decimator, animmerger avg) converges on future P5 telescoping-window work only.
5. **License gates**: R01 crt-filter UNCLEAR (all-rights-reserved until clarified) and R16/R19/R20 animmerger GPL-2.0 forbid copying into `proofs/dsp_core`; actionable set is physac+rfxgen (zlib) + airspydump (MIT).
6. **Review queue**: no T2 claim exceeds margin 0.12 — confirm R21 butterfly and R18 supersample before scheduling; resolve 4 physac T3/T4 splits and R13/R14 precision bridges.

## Licenses

- crt-filter **UNCLEAR** (no LICENSE/COPYING/SPDX, copyright-only; blur.hh = unlicensed blog adaptation).
- animmerger **GPL-2.0 COPYLEFT** (COPYING; NeuQuant embeds Dekker-1994 notice blob).
- rtl_waterfall **UNCLEAR** main file (no header/LICENSE; rawdraw_sf.h MIT/x11-or-NewBSD).
- rfxgen zlib permissive; physac zlib header, no LICENSE file; airspydump MIT root + headers, stb public-domain.
- No CONTRIBUTING/AI-policy in any shard.

## Unresolved

- Human tier calls: 5 physac T3/T4 splits; rfxgen HPF/supersample/LPF/phaser; airspy butterfly/twiddle/mag/decimator/FIX_MPY; waterfall dequant + magsq bridges; crt ConvertPlane gap-leaning.
- Unscored by inspection only: crt newhash/ hashing; rfxgen DrawWave viz + raylib-owned PCM export; airspy fix32_fftr/shift, window/load/fftshift glue, HSVtoHEX; waterfall rawdraw_sf.h (9161 lines, grep-verified zero DSP hits).
