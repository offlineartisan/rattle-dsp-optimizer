# Wave 15 scout results (read-only, Jev/typesafe) — FINAL WAVE

Shards: all 6 engine audio sub-scopes scored (`TheCherno/Hazel`, `cnlohr/ch32fun`,
`godotengine/godot`, `BabylonJS/Babylon.js`, `bevyengine/bevy`, `raysan5/raylib`).
Clones: `/tmp/rattle_dsp_scout/wave15/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

0 Tier-1, 0 clean Tier-2, 11 Tier-3 (1 T2/T3-ambiguous), 17 Tier-4 gaps, 1 negative
shard (Hazel, 0 kernels). Best reuse: Godot smbFft butterfly (cmul32 p=0.57).
Zero copyleft in all scopes.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | T3 | godot `audio_effect_pitch_shift.cpp:272` smbFft butterfly | radix-2 FFT butterfly, interleaved f32 complex | cmul32 p=0.57 (none .36), reus 0.34; T3 p=0.75 nr, T2 .23, reuse p=0.74 | butterfly=cmul32+add/sub; bit-reversal+twiddle recurrence outside catalog (P2/P9) | MIT + Wide Open notice (keep notice); AI-PR ban else 🤖-prefix+disclosure |
| R02 | T3 | godot `audio_filter_sw.h:101` process_one | biquad DF1 scalar, f32 state/f64 coeffs | none .72, biquad_df1_step32 .25, reus .26; T3 p=0.84 | precision-cast obligation + P1/P4 finiteness | MIT; CPU AudioServer mix thread, all drivers; same AI-PR rule |
| R03 | T3 weak | raylib `raudio.c:2636` MixAudioFrames | stereo f32 pan-law+vol mix-accum loop | fir_mac32 p=0.82 (none .17), reus .26; T3 .41 vs T4 .39 nr | single-tap MAC only; pan sine-approx+interleave+accum need P1/P8 | zlib; AI permissive-with-knowledge; scalar C all targets |
| R04 | T3 | godot `eq_filter.h:87` EQ band section | 2nd-order EQ, forward c1*(a1-a3) + 2-pole feedback, f32 | none .82, reus .21; T3 p=0.63 nr (gap .28) | nonstandard topology needs P1 re-derivation to biquad | MIT; AudioEffectEQ |
| R05 | T3 | godot `audio_filter_sw.h:110` process_one_interp | biquad DF1 + 5-coeff per-sample lerp | none .83, reus .14; T3 p=0.84 | interp-ramp lemma beyond biquad kernel | MIT; mix thread highshelf path |
| R06 | T3 | godot `audio_server.cpp:477` _mix_step_for_channel | gain-ramp stereo mix-accum +opt highshelf, f32 AudioFrame | none .87, fir_mac32 .11, reus .13; T3 .61 nr, reuse p=.54 | ramp*sample+accum≈fir_mac32/lane + R05 reuse | MIT; HOT central mixer all drivers |
| R07 | T3/T2 AMBIG | ch32fun `cap_touch_adc.c:28-97` Read8+touch_diff | u32 accum+baseline sub+clamp0 | none .99 (sub32 .01); composed .43 margin .06 cov 1.05 exit-2 | trivially add32/sub32 in principle, matcher says prove locally | MIT; CH32V003 bare-metal; tool-gen-code bar + Discord discuss |
| R08 | T3 | godot `audio_effect_spectrum_analyzer.cpp:117` window+magnitude | Hann window + \|c\|/N per bin f32 | none .92, mag_fma .07, reus .12; T3 .66 nr | scalar sqrt-mag+windowing, vector mag partial | MIT; spectrum analyzer |
| R09 | T3 | godot `audio_rb_resampler.cpp:48` _resample<2> | fixed-pt linear-interp ringbuf resample + stereo interleave | none .92; T3 .63 nr | 2-tap lerp+bitmask wrap P3 candidate; better algo out-of-scope | MIT; video-audio path |
| R10 | T3 | godot `audio_effect_chorus.cpp:104` voice loop | sine-LFO delay + lerp + 1-pole LP + wet pan | none .92; T3 .62 nr | LFO sin/table + fractional delay outside catalog | MIT; chorus |
| R11 | T3 gap-leaning | godot `reverb_filter.cpp:104` comb loop | 8x Freeverb feedback comb + 1-pole damp, ringbuf | none .93; T3 .48 vs T4 .37 nr | delay feedback+undenormalize, only MAC frags match fir_mac32 | MIT; reverb |
| R12 | T4 | godot `reverb_filter.cpp:155` allpass+mix | 4x series allpass + wet*0.6/dry | none .98; gap .59 nr | allpass delay feedback, new proof (P6 passivity cand) | MIT; reverb |
| R13 | T4 | raylib `raudio.c:1320` LoadWaveSamples | u8/s16->f32 normalize loop | none .94; gap .65 (T3 .25) nr | no int->float scale kernel; trivial P8 loop, prove locally | zlib |
| R14 | T4 nr | bevy `volume.rs:175-265` arith+fade+ops | scalar f32 mul/div/add/sub/clamp | none .93 (mul32 .04) cov .19; gap .70 (T2 .17/T3 .12) | trivially mul/div/add/sub but NO loop worth porting | MIT OR Apache-2.0; native+wasm |
| R15 | T4 nr | Babylon `sound.pure.ts:257-701` attenuation | linear falloff vol*(1-d/max) scalar f64 | none .89; gap .64 (T2 .18/T3 .16) | branch+reciprocal+out-of-scope Vector3.length | Apache-2.0; browsers WebAudio GainNode |
| R16 | T4 | Babylon `sound.pure.ts:42` D2r/R2d | scalar f64 deg<->rad scale | none (mul64 .14) p=.78; gap p=1.0 | trivially provable locally; NOT hot | Apache-2.0; browsers control-plane |
| R17 | T4 | bevy `sinks.rs+audio.rs+audio_output.rs` spatial | f32 Vec3 glam geometry, per-frame ECS | none .87; gap .87 | 3-lane glue around rodio SpatialPlayer, not a kernel | MIT OR Apache-2.0; main-loop thread |
| R18 | T4 | Babylon `weightedsound.ts:36-168` ctor/play | weight-sum reciprocal + cumsum random select f64 small-N | none .87 (fir_mac64 .10); gap .83 | early-exit scan+Math.random, no vector DSP; skip | Apache-2.0 |
| R19 | T4 | bevy `volume.rs:126-154` dB<->linear | scalar f32 powf(10,x/20)+20log10 | none p=1.0; gap .97 | no log10/powf/abs in dsp_core; scalar transcendental ext or local | MIT OR Apache-2.0 |
| R20 | T4 nr | ch32fun `color_utilities.h:139-213` FastMultiply+Tween | shift-add u32 sw-mul + 2-tap lerp MAC >>8, no-HW-mul | none; gap .69 cov .52 exit-2 | var-trip-count mul + lerp rounding vs fir_mac32 shape mismatch | MIT-x11/NewBSD; CH32V003 only |
| R21 | T4 | ch32fun `breathe.c:28-57` PDM loop | 1-bit PDM accum + x^2 envelope finite-diff | none .99; gap .84 cov .19 | P5-adjacent telescoping but no PDM/carry-out kernel | MIT; CH32V003 only |
| R22 | T4 | ch32fun `color_utilities.h:14-83` EHSVtoHEX | fixed-pt HSV->RGB u8/u16 mul+div PWL + Q8 sat | none; gap .84 cov .13 | small-int div + sat Q8 chain; div32 exists, rounding glue unproved | MIT-x11/NewBSD; CH32V003 only |
| R23 | T4 | ch32fun `spi_dac.c:125-141` dac_update | dual NCO u32 phase-acc + wavetable/saw, u16 @47kHz | none .94; gap .82 cov .09 | wavetable-index+wraparound NCO absent (P5-adjacent) | MIT; CH32V003 only |
| R24 | T4 | ch32fun `bldc_gimbal.c:128-226` trapezoid+servo | PWL commutation + quadratic fixed-pt ramp + ADC combiner | none; gap .87 cov .07 | PWL + nonlinear ramp stability (P6 Lyapunov, new work) | MIT; CH32V003 SysTick/TIM2 |
| R25 | T4 | raylib `raudio.c:1249` WaveFormat | resample+reformat wrapper -> miniaudio ma_convert_frames | none; gap .93 | real DSP in out-of-scope miniaudio.h (MIT-0/Unlicense, unopened) | zlib |
| R26 | T4 | raylib `raudio.c:2458` ReadAudioBufferFramesInMixingFormat | resample orchestration + residual cache, memmove | none; gap .77 nr | orchestration only; DSP in out-of-scope converter | zlib; device-callback thread |
| R27 | T4 | ch32fun `dma_gpio_ws2812.c:27-94` ComputeLED (+dup) | u16 phase-acc + sine/hue palette select | none; gap .96 cov .03 | palette-animation math, no dsp_core counterpart | MIT; CH32V003 only |
| R28 | T4 hardest | ch32fun `dma_gpio_ws2812.c:96-146` FillLED | WS2812 bit-serial timing expansion @2-3MHz DMA | none; gap p=1.0 cov .01 | cycle-timing/bitbang, NOT arithmetic DSP, unprovable | MIT; CH32V003 TIM1+DMA only |
| NEG | N/A | Hazel @1feb705 | audio sub-scope DOES NOT EXIST (0 *audio* hits incl vendor; only README 'Audio system' future) | 0 kernels, 0 Jev | — | Apache-2.0, no AI policy, no copyleft |
| NEG | N/A | bevy bevy_audio (7 files read) | ZERO hot kernels, delegates to rodio 0.23 | — | rodio = real DSP (unscored external) | MIT OR Apache-2.0; AI-policy link unfetched |
| NEG | N/A | Babylon Audio/ (2799 lines, 6 files read) | ZERO hot kernels, WebAudio plumbing delegating to AudioV2; Analyser wraps browser FFT | — | AudioV2 vol/pan/spatial unscored | Apache-2.0; no AI clause |

## Escalation

- **ESC-1 highest-value glue (do first)**: R01 FFT butterfly — prove bit-reversal + twiddle recurrence + stage invariant around cmul32 (P2/P9) -> unlocks Godot pitch-shift + spectrum analyzer (shared SMB FFT). R02 biquad — precision-cast obligation f64 coeff->f32 step + finiteness (P1/P4) -> unlocks AudioServer filters + R05/R06 reuse.
- **ESC-2 resample/lerp family (P3+P8)**: R09 rb_resampler 2-tap lerp + bitmask wrap; R20 Tween lerp rounding; R03 pan-law gain + interleave; R13 int->float scale loop — one proved small-lerp + wrap + scale kit covers Godot+ch32fun+raylib fragments.
- **ESC-3 feedback/stability (P6, new proofs)**: R11/R12 Freeverb comb+allpass delay feedback + undenormalize; R24 BLDC PWL ramp stability (Lyapunov) — no catalog kernel covers delay-line feedback; passivity candidate.
- **ESC-4 fixed-pt/NCO/transcendental (P5 + scalar ext)**: R23 NCO wavetable-index+wraparound; R21 PDM carry-out; R22 div+sat Q8 chain; R19 dB powf/log10 — each needs new small kernel or local-proof decision; R23+R21 share phase-acc scaffold.
- **ESC-5 out-of-scope DSP (needs dedicated shards, do not prove from here)**: raylib src/external (miniaudio resampler/converters, stb_vorbis/dr_mp3 IMDCT, dr_flac LPC, jar_xm/mod tracker mixer, qoa LMS); bevy rodio 0.23 mixer/resampler/decoders; Babylon AudioV2 vol/pan/spatial; Godot AudioStreamPlaybackResampled + modules/ decoders + waveshapers (compressor/limiter/distortion/phaser/delay/panner/etc, batch-capped).
- **ESC-6 skip/unprovable**: R28 FillLED bitbang timing (not DSP); R18 WeightedSound random scan; R16 D2r/R2d trivial scalar; R14/R15 single-scalar mul/div with no loop; R25/R26 orchestration wrappers; Hazel absent scope — prove-locally-or-skip, no catalog work.

## Unresolved

- needs_review tier calls: R03 T3 .41 vs T4 .39; R07 T2-composed .43 vs matcher-none (cov 1.05 off-scale); R11 T3 .48 vs T4 .37; R12 gap .59; R06/R08/R09/R10 T3 .61-.66; R13 gap .65; R14 gap .70; R15 gap .64; R20 gap .69 cov .52; R01 T3 .75/T2 .23.
- Unscored-by-scope: Godot AudioStreamPlaybackResampled + modules/ + waveshapers + editor/render/script; raylib src/external DSP + non-audio modules; bevy rodio + examples/benches + other crates; Babylon AudioV2 + Maths/Meshes distance; ch32fun examples_ch5xx/h41x/l103/usb/v10x/v20x/v30x/x00x/x035 + core + projects/ + minichlink + ws2812b SPI driver header; Hazel Renderer/Scene/Scripting/Physics/editor.
- Hazel shallow-clone caveat: HEAD @1feb705 only; other-branch audio theoretically possible but origin has master only.
- bevy upstream AI-policy page content not fetched (pointer only); ch32fun tool-gen bar needs Discord discussion before any upstream PR; Godot AI-PR rule (ban / robot-prefix+disclosure) applies to R01-R12.
