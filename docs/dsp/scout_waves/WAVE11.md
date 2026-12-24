# Wave 11 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`TheCherno/OpenGL`, `cnlohr/speedtropy`, `cnlohr/discretesim`,
`t3dotgg/music-assistant-server`, `t3dotgg/melee4mac`, `cnlohr/x32-ws2812-usbhs-breakout`).
Clones: `/tmp/rattle_dsp_scout/wave11/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

44 kernels: 1x T2 (blocked, reference-only), 1x T3 (+1 GPL-blocked T3-ambiguous),
rest T4. Zero Tier 1. Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | T2 BLOCKED ref-only | melee4mac `lbvector.c:218-246` lbVector_Rotate | f32 per-plane rotation = scalar complex mul (cmul32/conj_cmul32) | cmul32 p=0.68 (none .24); T2 p=0.64 (T3 .27), reus .39/.67 | axis dispatch, quintic s/c feed, in-place stores, fp_contract-on FMA vs cmul32 contract | **UNCLEAR/proprietary Nintendo/HAL decomp, no root LICENSE** — do not copy; PPC+ARM64, NO x86-64 |
| 2 | T3 AMBIG BEST ACTIONABLE | discretesim `sim4.c:644-648` node Euler + `:550-566` precompute | V+=I/C*dt f32 MAC/node, one f64 accum | fir_mac32 p=0.17 (none .81); T3 p=0.51 vs T4 .48, margin .03 conf .35 | per-node varying C, division, 1.9 stability-factor derivation unproved | MIT clean |
| 3 | T4* AMBIG nr | music-assistant `similarity.py:130-171` apply_mmr | cosine dot/(norms) f64 greedy MMR re-rank | none p=0.92; t4 .30/t2 .28/t3 .25 conf .07 near-uniform | inner dot T3-able via fir_mac/dot; norms+greedy loop new | Apache-2.0; numpy CPU |
| 4 | T4 nr T3-leaning | x32 `color_utilities.h:140-156` TweenHexColors | per-channel lerp (a*b+c*d+128)>>8, i32 8-bit fixed | none; T4 .75 vs T3 .21 nr | mul32/add32 composition + unpack/pack + round-shift unproven; reviewer call | MIT / MIT-or-BSD |
| 5 | T4 nr | OpenGL `stb_image.h:3457` YCbCr_to_RGB_row | fixed 3x3 color matrix int32 1<<20 + clamp | none; T4 .55/T2 .21/T3 .23 exit2, weakest margin | P5 fixed-point composition plausible but no matrix kernel fits | MIT-or-PD VENDORED (not first-party) + Windows-only, needs port |
| 6 | T4 nr | OpenGL `:3302` resample_row_hv_2 | 2x2 bilinear chroma upsample u8 div4/div16 | none (biquad .02 spurious); T4 .74 exit2 | fir_mac* are f32/f64 MAC: precision/type mismatch, no u8 interp kernel | MIT-or-PD vendored |
| 7 | T3 AMBIG GPL-BLOCKED | melee4mac `MeleeHighRefresh.h:96-123` melee_predict | half-frame linear extrap + guards, f32 | none; T3 .54 vs T4 .41 exit2, gap-leaning | MAC tap .5 ~ fir_mac32 but isfinite/remainderf guards dominate | **FILE IS GPL-3.0-OR-LATER** — hard block; ARM64 macOS only |
| 8 | T4 | discretesim `sim4.c:354-370` InductorCB | explicit-Euler current integrator + isat clamp + injection | none (fir_mac32 .06); T4 .79 (T3 .20) | P6 energy-argument candidate; saturation+injection new proof | MIT |
| 9 | T4 hot loop | discretesim `:611-642` main timestep loop, 4M iters | per-comp deltaI split + capacitor update w/ Kahan-like residue | none; T4 .83 (T3 .16) | residue-compensation correctness + P3/P9 aliasing/disjoint obligations if vectorized | MIT |
| 10 | T4 | x32 `:14-83` EHSVtoHEX | fixed HSV->RGB 6-sextant ramp + V/S scaling | none; T4 .97 | div-by-43 + branching; P5-style local proof | MIT (file MIT-x11-or-NewBSD) |
| 11 | T4 | x32 `testtop.c:23-75` UpdateLEDs+hue2 | u32 phase-accum animation + hue ramp + clamp + pack | none; T4 .99 | rand-driven accum + branching ramp; add32 fragment only | MIT |
| 12 | T4 | x32 `x32breakoutdriver.h:90-106` USBCallbackFill | bit-plane transpose 32x24-bit -> u32 outmask | none; T4 1.0 | no bitwise/packing kernel (all arith/filter) | MIT; host tool, not firmware |
| 13 | T4 | discretesim `:86-114` NFetCB (+PFetCB mirror) | FET gate one-pole + clamp + piecewise fetR + diode r | none; T4 .95 | P4/P6-style stability arg for clamp+reciprocal | MIT |
| 14 | T4 | discretesim `:258-276` LEDCB | diode/LED piecewise R stamp, 1.0 ohm floor | none; T4 .97 | discontinuous piecewise-reciprocal; sub32/div32 fragments only | MIT |
| 15-18 | T4 x4 range-codec | speedtropy `speedtropy.h:134` WriterEmit (t4 .88) / `:100` ReleaseBits (t4 .86, latent size_t>=0 bug) / `:179` ReaderRead (t4 .81) / `:240` EmbeddedRead (t4 .90, NO end-of-stream check) | binary range encode/decode + renorm/carry | none p=.99-1.0 | split-interval invariant + emit/renormalize coupling; carry termination + bounds; refill termination + roundtrip; +unchecked-pointer safety | PD header + MIT root; 'No AI was used' authorship line |
| 19-20 | T4 x2 firmware | x32 `firmware.c:205-233` HandleGotEPComplete (t4 .99) / `:486-534` idle fill (t4 1.0) | de-interleave dual-DMA split; div+mod-24 LED decode | none p=1.0 | packing/memcpy + div/mod control, no coverage | MIT; **CH32V305 RISC-V MCU ONLY** — x86-64 Rattle inapplicable |
| 21 | T4 | music-assistant `helpers.py:53-82` aggregate_series_to_bins | exact fractional-overlap boxcar resample cumsum+interp f64 | none (fir_mac64 .01); T4 .93 | P5-adjacent but float cumsum-interp, not fixed-point window | Apache-2.0; numpy CPU |
| 22 | T4 | music-assistant `:123-155` decode_pcm_chunk_to_mono (+numpy twin) | PCM s16/s24/s32/f32/f64 -> mono f32, 24-bit sign-extend, downmix | none; T4 .92 | packing/scale/downmix, no equivalent | Apache-2.0; torch/numpy |
| 23-25 | T4 x3 spectral | music-assistant band_rms (rfft+Parseval, t4 .99) / centroid-flatness-RMS (t4 .80) / chroma-contrast-onset (t4 .89) | multiband RMS, spectral descriptors, 12xN filterbank + top-k dB + onset | none p=.96-1.0 | no FFT/STFT proofs (mag is pointwise-only); log/exp/sqrt reductions + top-k/order-stats + dB mapping outside catalog | Apache-2.0; numpy/torch+torchaudio/librosa |
| 26 | T4 delegated-out | music-assistant `dsp.py:116-306` biquad coeff design | RBJ cookbook + Butterworth Q, f64 | none; T4 .87 | transcendental design; dsp_core proves only the biquad STEP which executes inside ffmpeg, not this code | Apache-2.0 + AGENTS.md readrate/ffmpeg-silence guards, never auto-reply on GitHub |
| 27-28 | T4 x2 log/perceptual | music-assistant _derive_loudness (RMS-proxy, NOT gated LUFS; true R128 in ffmpeg ebur128; t4 1.0) / spectrum_to_fft_result (u16 dB bins -> fftResult[16], A-weight+pink, t4 1.0) | log-domain stats; perceptual dB mapping | none p=.98-1.0 | no coverage | Apache-2.0 (WLED constants mirror C++ behavior) |
| 29-30 | T4 x2 hardest-Python | music-assistant vocal_activity (quantize+CMVN+reduceat pooling around FireRed AED; t4 .88) / dbn _viterbi (vectorized HMM Viterbi; t4 .99) | model glue; DP/argmax path search | none p=.98-.99 | zero pattern coverage | Apache-2.0 (FireRed + beat-this MIT per NOTICE; bundled app_secrets.json PROPRIETARY) |
| 31-32 | T4 x2 scalar-misc | OpenGL `stb_image.h:1704` hdr_to_ldr (float pow() tonemap; t4 .96) / `OrthographicCameraController.cpp:14` OnUpdate FIRST-PARTY (sin/cos strafe, UI-rate not a kernel; t4 .89) | transcendental tonemap; trivial trig | none p=0.99 | no transcendental/float-special or 2D-rotation kernel | MIT-or-PD vendored / Apache-2.0 first-party; Windows-only MSVC |
| 33-35 | T4 x3 codec | OpenGL stb paeth+unfilter (u8 wrap; t4 .90) / jpeg_huff_decode (fast-table+maxcode; t4 .99) / jpeg_decode_block (Huffman+dequant*dezigzag; t4 .94) | predictor; VLC bitstream; block decode | none p=1.0 | VLC decoding entirely outside arith/complex/filter catalog; control/table-driven | MIT-or-PD vendored |
| 36-37 | T4 x2 IDCT | OpenGL stb `:2283` idct_block (8x8 2D integer IDCT 1<<12/1<<17; t4 .86) / `:2347` idct_simd SSE2 (bit-identical 16-bit-lane; t4 .81; SCORED ON 74-LINE HEAD SLICE) | fixed-point IDCT | none p=1.0 | all-new fixed-point IDCT proof; P5/P8/P10 patterns, zero kernel reuse | MIT-or-PD vendored; Windows-only, port required |
| 38-42 | T4 x5 melee src | sqrtf_store+lb_sqrtf (3-iter Newton rsqrt; t4 .97) / atanf (silver-ratio + deg-6 Horner; t4 .97) / sin+cos (quintic Gram-Schmidt; t4 .97) / logf (ln2*E+ln(1.m)+H poly, 128-entry tables; t4 .99) / AX voice glue (sqrt-law pan/vol + powf pitch; t4 .93) | rsqrt/poly-approx/table+Taylor/control-rate transcendentals | none p=.88-1.0 | no dsp_core entries | **UNCLEAR/proprietary decomp** — reference-only; PPC+ARM64, NO x86-64 |
| 43-44 | T4 x2 test-only | speedtropy `tests/vpxcoding.h:288` vpx_read (t4 .78 nr) / `:387` vpx_write (t4 .87; upstream TODO 'How to prove x >= 0?') | VPX bool codec reference | none p=1.0 | table-driven shift normalization + 64-bit value invariant; NOT SHIPPABLE kernels | BSD-style WebM/libvpx header |

## Escalation

1. **Catalog gaps by family (44 kernels)**: (a) transcendental/libm ~12 — NO entry; (b) entropy/bitstream ~10 — P3 style only; (c) fixed-point IDCT/DCT 2 — patterns only; (d) FFT/STFT/spectral ~5 — mag pointwise-only; (e) integer packing/bitwise/u8-interp ~6; (f) saturated/piecewise nonlinear ~5 — P4/P6 args needed; (g) DP/argmax/order-stats/perceptual ~6 — no coverage.
2. **Recommended proof-build order (value x feasibility)**: 1) node-Euler MAC T3-close (discretesim #2, MIT x86-64, fir_mac32 partial) — smallest delta; 2) saturated integrator P6-energy (#8) + Kahan hot loop (#9, 4M-iter value); 3) range-codec split-interval invariant (speedtropy #15-18, tiny portable C99, PD/MIT); 4) fixed-point color lerp+matrix (x32 #4, OpenGL #5 — needs u8/i32 fixed-point MAC family); 5) integer packing/bitwise (x32 #12, PCM #22); 6) IDCT fixed-point (#36-37, biggest single project, needs Windows->Linux port first); 7) FFT/STFT + spectral reductions (#23-25, largest family); 8) libm/transcendental + entropy/VLC + DP/argmax — long tail, on demand only.
3. **Hard blockers / do-not-pursue**: (i) melee_predict GPL-3.0 file + native/ GPL-2/3 mix + tools/ AGPL-3.0 — copyleft, zero reuse; (ii) melee4mac src/ proprietary Nintendo/HAL decomp, no root LICENSE — T2 cmul32 match is reference-only; (iii) OpenGL shard Windows-only + 8/9 kernels vendored stb (not first-party) — port + provenance caveats; (iv) x32 firmware kernels RISC-V-only — x86-64 Rattle inapplicable; (v) music-assistant biquad step + ebur128 execute inside ffmpeg binary, skey/sendspin/model glue external — nothing to prove in shard; (vi) vpx pair test-only references; (vii) speedtropy 'No AI was used' authorship line — contribution etiquette check before upstream PRs; music-assistant AGENTS.md (no audio download/export/archive, keep readrate pacing, never auto-reply on GitHub, pre-commit gate) + PROPRIETARY app_secrets.json boundary.

## Unresolved

- discretesim k5 node-Euler tier: T3 .51 vs T4 .48, margin .03, conf .35 — human review, not another Jev call.
- music-assistant apply_mmr: near-uniform t1 .17/t2 .28/t3 .25/t4 .30, conf .07 — inner-dot T3 vs loop+norms T4 split.
- x32 TweenHexColors: T4 .75 vs T3 .21 nr — human call on composed T3 vs T4.
- OpenGL YCbCr row (T4 .55, T2+T3 mass .44) + hv_2 resample (T4 .74) exit-2 nr — P5-style composition plausible, no kernel fits.
- melee4mac melee_predict: T3 .54 vs T4 .41 exit-2 + GPL-3.0 file — tier moot, reuse blocked regardless.
- speedtropy vpx_read: T4 .78 below .8 threshold nr; test-only either way.
- OpenGL idct_simd scored on truncated 74-line head slice; NEON twin tail unread.
- OpenGL RecalculateViewMatrix unscored: glm submodule uninitialized/absent, no body; by inspection T4.
- License sub-clone gaps: OpenGL glfw/glm/imgui/spdlog submodules uninitialized; x32 ch32fun submodule dir empty (MIT per README); melee4mac src/ license unstated.
- Assigned-focus items absent: discretesim has no MNA solve / Newton loop (explicit-Euler only); melee4mac has no sample-rate DSP (AX mixing on GameCube DSP hardware); cnrbtree.h (PD) is netlist map, no DSP.
