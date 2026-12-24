# Wave 13 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`tsoding/audio-lag-test-bench`, `tsoding/haskell-music`,
`tsoding/fasm-raylib-simd`, `cnlohr/vrc-udon-audio-link`, `t3dotgg/next-image-gen`,
`t3dotgg/inColor`).
Clones: `/tmp/rattle_dsp_scout/wave13/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

16 kernels scored: 5x T3 (all low-confidence exit-2), 11x T4. 0 Tier 1/2.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R1 | T3 | vrc-udon-audio-link `AudioLink.shader:249-294` Pass2WaveformData | stereo-avg downsample 24k/48k/12k mono + L-R diff + autogain/clamp, HLSL f32 | none p=1.00 r=0.08; composed p=0.51 conf 0.39 exit2 nr | block-avg downsampler + reciprocal autogain; no resample/mean kernel | MIT; Unity GPU CRT — port, never drop-in |
| R2 | T3 | vrc-udon-audio-link `:1180-1222` Pass11 Filtered-VU | IIR-filtered RMS/peak VU + exp marker falloff + timers | none; composed p=0.47 conf 0.34 exit2 | lerp-IIR + marker/timer state machine, unproved | MIT; Unity GPU |
| R3 | T3 | vrc-udon-audio-link `:1095-1165` Filtered-AudioLink | 16-tap 1st-order IIR lerp bank + chronotensity diff-accum + uint encode | none (not DF1/DF2 biquad); composed p=0.46 conf 0.32 exit2 | lerp-IIR stability + diff-integral + bitpack, all unproved | MIT; Unity GPU |
| R4 | T3 | vrc-udon-audio-link `:386-475` Pass5 VU | stereo RMS+peak/1024 + peak-hold markers + dual-rate AGC | none (near mag_fma shape); composed p=0.38 conf 0.22 exit2 | RMS reduction + fast/slow AGC; no RMS/AGC kernel | MIT; Unity GPU |
| R5 | T3 AMBIG | vrc-udon-audio-link `:914-938` Pass7 AutoCorrelator | power-weighted cos-sum autocorr 2ch x120 bins | none (fir_mac32 shape p=0.04); nr p=0.33 vs composed p=0.32, margin 0.01 | fir_mac-like dot + cos-weight lemma | MIT; Unity GPU |
| R6 | T4 borderline-T3 | haskell-music `Main.hs:44,48-52` envelope | linear attack min1.0 + mirrored release + zipWith3 triple-prod + gain, f32 | none (mul32 0.10); gap p=0.52 (T2 .29, T3 .19) nr | at best T3 with local ramp+clamp+reverse glue; top T4 reusable 0.16 | MIT; CONTRIBUTING bans PRs (fork-safe, no upstream PR) |
| R7 | T4 | vrc-udon-audio-link `:162-213` Pass1AudioDFT | per-note triangle-windowed DFT bin, sincos corr, mag/phase, LUT, smooth, EQ | none (fir 0.02); partial p=0.27 conf 0.09 exit2 | no DFT/Goertzel/sincos/atan2; closest P5+P4 | MIT (CC BY-NC media is non-code); Unity GPU |
| R8 | T4 | vrc-udon-audio-link `:303-341` Pass3 4Band | band-avg spectrum + log atten + tan contrast + peak-hold fade | none; gap p=0.37 conf 0.21 exit2 | log/tan curves + stateful peak-hold, no analogue | MIT; Unity GPU 90Hz |
| R9 | T4 | vrc-udon-audio-link `:674-730` Pass6 ColorChord | quad-interp peak pick + note wrap + drag-merge tracker | none; gap p=0.42 conf 0.27 exit2 | peak-pick + assignment state machine outside catalog | MIT; Unity GPU |
| R10 | T4 | haskell-music `Main.hs:42-55` freq | sine osc phase ramp hz*2pi/48000 + sin + AR*vol, f32 | none (mul32 0.03); gap p=0.82 | no sin/osc/env kernel; new P1/P4-style proof | MIT, no-PR as R6; runghc f32le->ffplay |
| R11 | T4 | haskell-music `Main.hs:36-37` f | semitone->Hz 440*2^(n/12), f32 | none; gap p=0.85 | no exp/pow kernel; cold one-shot, local-only iff hot | MIT; runghc |
| R12 | T4 | inColor `inColor.c:33-37+138` battery callback | scalar UI: charge/100, 116*charge, f64 | div64 0.42 vs none 0.41 (r=0.36 below threshold); gap p=0.95 | trivial scalar, no loop/filter/vec | **GPL-2.0 HARD NO-REUSE**; Pebble ARM Cortex-M3 |
| R13 | T4 | fasm-raylib-simd `game.asm:45-75` physics | p'=p+v*dt + branchless collide mask + select, SSE1 f32x4 | none; gap p=1.0 cov 0.01 | game physics not DSP; at best new P10-style select proof | MIT; raylib vendored zlib; x86-64 ELF64 SSE |
| R14 | T4 | fasm-raylib-simd `game.asm:34-43` border setup | i32 W/H scatter + cvtdq2ps, SSE2 one-shot | none; gap p=1.0 cov 0.0 | pure int->float glue, outside DSP | MIT; x86-64 |
| R15 | T4 | audio-lag-test-bench `main.c:51-63` audio_callback | clamped memcpy + cursor bump, Uint8, zero float/DSP | none; gap p=1.0 | memcpy outside all kernels + P1-P10 | **UNCLEAR no-license, all-rights-reserved, DO NOT COPY**; portable C SDL2/OpenAL |
| R16 | T4 | next-image-gen `image.png.ts:35` screenshot | page render + PNG encode, 100% Chromium-delegated, zero local math | N/A — unscored by design, 0 live Jev calls | pipeline inside Chromium binary; nothing to compose | **UNCLEAR no-license private:true**; Chromium + Vercel edge; nothing to stage |

## Escalation

- **T3 glue queue (easiest first)**: resample/mean+autogain (R1) -> lerp-IIR + marker/timer state (R2/R3) -> RMS+dual-rate AGC (R4) -> cos-weight lemma + fir_mac-like dot (R5, margin 0.01 ambiguous). All 5 are Unity-GPU HLSL ports, never x86 drop-in; all decide exit2 (<0.8 prob / 0.15 margin), review-required.
- **T4 new-proof queue**: DFT/Goertzel/sincos/atan2 (R7) -> log/tan + peak-hold (R8) -> peak-pick/track (R9) -> sin osc/env (R10+R6, envelope first: top T4 reusable 0.16) -> exp/pow cold (R11) -> branchless-select P10-style (R13). DROP: R12 GPL scalar, R14 one-shot convert, R15 memcpy, R16 Chromium-delegated — no further Jev/proof spend.

## Licenses

- GPL-2.0 inColor = hard no-reuse; audio-lag + next-image unclear = no grant, no copy.
- haskell-music MIT but CONTRIBUTING bans PRs (fork/migrate only); AudioLink MIT code clean (CC media non-code); fasm MIT clean.
- No CONTRIBUTING/AI-policy in audio-lag, fasm, inColor, next-image shards.

## Unresolved

- R5 autocorrelator margin 0.01 (nr p=0.33 vs composed p=0.32) — human tier call; fir_mac32 resemblance shape-only, cos-weight lemma unjudged.
- All 8 AudioLink decide calls exit 2 — T3 vs T4 labels unsettled, treat as review-required.
- haskell-music envelope R6 tier ambiguous — human call whether mul32-composition framing is worth a glue proof.
- No x86-64 CPU backend executes any AudioLink kernel (all Unity GPU) — port cost to Rattle/x86 unestimated; any reuse is a port, never drop-in.
- Full negative scans recorded per shard (255L main.c; 134L game.asm + scalar raylib headers; repo-wide inColor grep; 4-file next-image; 4-file haskell I/O unscored; AudioLink C#/consumer shaders unscored by design).
