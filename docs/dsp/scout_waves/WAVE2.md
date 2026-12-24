# Wave 2 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`bisqwit/adlmidi`, `bisqwit/speech_synth_series`, `cnlohr/lolra`,
`cnlohr/channel3`, `tsoding/simd`, `pixijs/sound`).
Clones: `/tmp/rattle_dsp_scout/wave2/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

36 Jev-scored kernels + 1 unscored non-DSP + 1 structural Jev-n/a. Zero Tier 1/2:
every match choice=none (p>=0.71). 10x Tier 3 partial (4 ambiguous), 28x Tier 4 gap.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | 3 Partial | lolra `tools/complex_magsink_to_image.c:88` waterfall | sqrtf(magsq)+atan2 per pixel, f32 host | mag_fma_f32x8 0.14, reusable 0.57 (best) | scalar sqrtf+atan2 vs SIMD mag_fma; atan2/hue uncovered | MIT clean, no AI restriction — EASIEST |
| R02 | 3 Partial | speech `ep4/pcmaudio-lpc-wav.cc:30-47` LPC frame loop (+3 twins) | all-pole IIR, f64, ring mod256 | runners biquad_df1_step64/fir_mac64, reusable 0.13 | fir_mac64 MAC core; gap: feedback recurrence over mod ring (P2+P6 Jury) + sqrt(gain) | BSD-2-Clause |
| R03 | 3 Partial | speech `ep4/finsyn.cc:227-258` synth (+engsyn) | LPC IIR f32 + smoothed coeffs/pitch + retry/clamp | reusable 0.11 | time-varying coeffs (P4), goto-retry, log10/clamp gain | BSD-2 |
| R04 | 3 Partial* | speech `finsyn.cc:246-257` DC-blocker+envelope | mean-sub blocker + abs envelope + clamp | partial 0.65 vs gap 0.29 | single-pole core near biquad_df2t_ma; mean-sub form + abs() new | BSD-2 |
| R05 | 3 Partial | lolra `ch32v203-fft/adcfft.c:344` FFT bin mag | i16 magsq + 3-iter Newton isqrt + peak | partial 0.76 | integer Newton-sqrt + peak-pick; fix_fft.h absent | MIT-like-non-ai, no dsp_core copy |
| R06 | 3 Partial | lolra `adcgoertzel.c:390` Goertzel IIR step | 2nd-order IIR, Q30, i64>>32 | partial 0.69 | Q-scaling glue + RISC-V mulh asm twin unported (P1/P3/P10) | non-ai; RISC-V only |
| R07 | 3 Partial | lolra `adcgoertzel.c:423` Goertzel endpoint+phasor | 2x Q15 cmul | partial 0.55 | Q15 rounding vs exact cmul32; atten/renorm uncovered | non-ai |
| R08 | 3 Partial* | channel3 `user/3d.c:163-188` tdMultiply | Q8.8 4x4 matmul | partial 0.49 vs gap 0.45 (margin .04) | Q8.8 rounding + mat4 shape; P5 closest | MIT |
| R09 | 3 Partial* | channel3 `user/3d.c:190-231` mat-vec/project | Q8.8 mat-vec + perspective divide | partial 0.49 vs gap 0.41 | fixed-point divide-by-w guard + projection semantics | MIT |
| R10 | 3 Partial* | channel3 `web/page/main.js:65-89` DFT worker | windowed DFT mag, JS f64 | partial 0.40 vs gap 0.34 | no DFT proof; browser not a proved backend | MIT/x11/BSD-or-ColorChord |
| R11 | 4 Gap* | adlmidi `midiplay.cc:2757-2845` SendStereoAudio | DC blocker + mix + clamp i16 | gap 0.67, reuse 0.63 (highest gap) | blocker convergence + clamp saturation | **GPL — NEVER into dsp_core** |
| R12 | 4 Gap* | adlmidi `dbopl.cpp:444-452,592-603` phase accum | fixed-point phase accum + LUT + FM add | gap 0.75, reuse 0.43 | accum + table-lookup bounds | GPL |
| R13 | 4 Gap | adlmidi `midiplay.cc:2397-2429` Freeverb | 8 combs + 4 allpasses | gap 0.91, reuse 0.32 | delay-line feedback stability; P6 inspirational | GPL (+SoX/Freeverb derivation) |
| R14 | 4 Gap* | speech `finsyn.cc:186-200` get_with_hysteresis | one-pole smoother, exp2 rate, map memo | gap 0.75 vs T3 0.21 | persistent state + exp2 rate; fir_mac64 state mismatch | BSD-2 |
| R15 | 4 Gap* | pixijs/sound `utils/render.ts:60-83` peak decimation | min/max decimation + canvas | gap 0.62 exit-2 | min/max reduction (no kernel) + DOM side effect | MIT |
| R16 | 4 Gap* | channel3 `3d.c:124-159` tdRotateEA + tdSIN/COS | Q8.8 Euler rotation from sine LUT | gap 0.60 | LUT transcendental + chained mults | MIT |
| R17 | 4 Gap* | channel3 `video_broadcast.c:123-138` fillwith | DMA line fill, ring wrap | gap 0.78 | no ring/table kernel; prove locally | MIT |
| R18 | 4 Gap* | channel3 `synthtables.c:45-75` WriteSignal | dual-sine 1-bit RF modulator | gap 0.78 | DDS + 1-bit dither DAC wholly outside catalog | MIT |
| R19 | 4 Gap | lolra `adcrx.c:222` quadrature fs/4 accum + mag | I/Q accum + 1-iter Newton isqrt | gap 0.78 | no integer-sqrt/quadrature proof (P5/P6) | non-ai |
| R20 | 4 Gap | adlmidi `dbopl.cpp:385-434` TemplateVolume | ADSR envelope, exp attack | gap 0.88 | convergence/monotonicity from scratch | GPL |
| R21 | 4 Gap | speech `pcmaudio-tiny2.cc:22-42` chiptune | 4-voice int saw mixer + decay | gap 0.85 | no int phase-accum osc proofs | BSD-2 |
| R22 | 4 Gap | pixijs/sound `DistortionFilter.ts:35-57` | rational tanh-like waveshape | gap 0.83 | rational/transcendental waveshaping | MIT |
| R23 | 4 Gap | channel3 `video_broadcast.c:235-248` nibble loop | 4-bit demux + RF lookups | gap 0.86 | bit-demux unpack has no counterpart | MIT |
| R24 | 4 Gap | pixijs/sound `ReverbFilter.ts:86-110` | noise-decay impulse for ConvolverNode | gap 0.88 | PRNG+pow + browser convolution | MIT |
| R25 | 4 Gap | pixijs/sound `sineTone.ts:39-45` | Math.sin osc @48kHz | gap 0.91 | no osc/transcendental kernel | MIT |
| R26 | 4 Gap | adlmidi `dbopl.cpp:903-958` BlockTemplate | 2-op/4-op FM/AM + feedback | gap 0.93 | feedback-FM boundedness from scratch | GPL |
| R27 | 4 Gap | adlmidi `dbopl.cpp:990-1026` LFO/noise | stepped LFO + 23-bit LFSR | gap 0.93 | LFSR/LFO periodicity from scratch | GPL |
| R28 | 4 Gap | lolra `siggen.h:87` AddChirp + SigGen | LoRa chirp freq plan scheduler | gap 0.93 | modular-arithmetic scheduler; control, deprioritize | non-ai |
| R29 | 4 Gap | speech `finsyn.cc:234-236` glottal excitation | exp2 buzz + breath noise | gap 0.97 | no osc/exp2 proofs (P4 + bounds) | BSD-2 |
| R30 | 4 Gap | speech `pcmaudio-tiny.cc:23-34` square osc | int counter div/mod | gap 0.98 | no osc proofs | BSD-2 |
| R31 | 4 Gap | adlmidi `dbopl.cpp:218-282` waveforms | 8 OPL waves from log-sin/exp tables | gap 0.96 | wavetable error bounds from scratch | GPL |
| R32 | 4 Gap | lolra `rf_data_gen.h:149` GenChirp | offline chirp bitstream, 1-bit quant | gap 0.98 | transcendental + quantizer; host table-gen, no backport | non-ai |
| R33 | 4 Gap | lolra `LoRa-SDR-Code.h` Hamming/interleave | FEC + interleave + whiten + Gray | gap 0.99 | coding-theoretic, OUTSIDE scope — do not pursue | MIXED BSL-1.0 + MIT |
| R34-36 | 4 Gap | tsoding/simd sse2 blends (3) | alpha compositing, incl SSSE3 | gap 0.84-0.98, is_dsp=false | graphics, not DSP; zero overlap | MIT |
| R37 | 4 unscored | tsoding/simd rot13 asm toys | byte cipher | Jev n/a by design | not DSP | MIT |
| R38 | 4 structural | pixijs/sound filter graph wiring | biquad chains, pan, fades | Jev n/a (no numeric lines) | DSP in browser AudioNodes; backport = re-implement biquad math | MIT |

## Escalation (Tier 3/4 gap families)

- **G1 oscillator/transcendental/waveshape (10 kernels, NO coverage)** — highest-value gap: new proof family (P4 finiteness + error bounds).
- **G2 integer sqrt/magnitude** — R19, R05 (RISC-V): no integer-Newton-sqrt proof; magsq is f32-SIMD only.
- **G3 feedback stability** — Freeverb comb/allpass, FM feedback, DC blockers, ADSR: comb/allpass + mean-sub forms need new lemmas.
- **G4 fixed-point/Q glue** — Goertzel Q30/Q15, Q8.8 mat4/mat-vec/divide, phase shifts: needs Q-arithmetic lemma family.
- **G5 state-machine/control** — ADSR, LFSR/LFO, chirp scheduler, hysteresis, retry guards, ring/DMA: from-scratch; schedulers/FEC/cipher deprioritized.
- **G6 out of scope** — R33 FEC, R34-37 tsoding (non-DSP), R38 pixijs graph, R32/R18 table-gen, R10/R22/R24/R25 browser-only.

## Licenses

- **adlmidi GPL** (v3 overall, dbopl GPL2+, no root LICENSE/COPYING, email-only patches, fm_banks scraped) — NEVER into `proofs/dsp_core`, clean-room only.
- **lolra MIXED** MIT + MIT-like-non-ai (all RF files) + BSL-1.0 (LoRa-SDR) — no-ai bodies excluded from proofs AND training sets.
- speech BSD-2, channel3 MIT, tsoding MIT, pixijs MIT — clean with attribution.

## Unresolved

- 11 human tier calls needed (R04, R08, R09, R10, R11, R12, R14, R15, R16, R17, R18 — margins 0.04-0.16 or threshold needs_review).
- Batched/unscored by design: lolra RISC-V asm twin, ch32v003 twins, FSK painters, ESP8266 DMA/PWM, fix_fft.h absent; speech pitch-curves/G2P, float_opt.cc; channel3 MakeCbTables, Bresenham; tsoding stb_image vendors; pixijs structural graph (R38 without Jev).
- No Tier 1/2 anywhere; easiest actionable: R01 (host x86-64 MIT visualizer) then R02/R03 (BSD x86-64 LPC loops).
