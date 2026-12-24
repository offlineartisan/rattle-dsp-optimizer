# Wave 1 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`cnlohr/fix32_fft`, `bisqwit/fft`, `raysan5/raudio`,
`TheCherno/HazelAudio`, `tsoding/musializer`, `cnlohr/colorchord` via retry).
Clones: `/tmp/rattle_dsp_scout/wave1/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | 1 Drop-in | raudio `external/miniaudio.h:45371` `ma_biquad_process_pcm_frame_f32__direct_form_2_transposed` | f32 DF2T biquad frame | `biquad_df2t_ma_step32` p=0.90, cov 1.99 | FMA-vs-split order + per-channel state; NOT called by raudio.c | zlib + MIT-0, permissive |
| 2 | 1 Drop-in | HazelAudio `vendor/OpenAL-Soft/src/alc/filters/biquad.cpp:110-117` `proc_sample` | DF2T scalar biquad, f32/f64 | `biquad_df2t_step32` p=0.40, decide drop_in p=0.85 | rename-only swap; dualProcess = 2 steps | vendored OpenAL-Soft **LGPL-2.0 FLAG**; root Apache-2.0 |
| 3-6 | 2 Composed | raudio miniaudio `ma_copy_and_apply_volume_factor_f32`, `ma_lpf2/lpf` cascade, s16 DF2T frame, `ma_mix_pcm_frames_f32` | gain loop, Butterworth cascade, fixed biquad, mix accum | mul32 / biquad_df2t_ma / fir_mac32, cov 1.52-1.91 | loop/fast-paths, coeff design, fixed-vs-float, accum-vs-MAC | permissive; mostly not called by raudio.c |
| 7-9 | 2 Composed | bisqwit/fft `fft_radix2.cc:60`, `fft_rader.cc:91`, `fft_bluestein.cc:75` | DIT butterfly, Rader omega step, chirp-z pointwise | cmul32/conj_cmul32 runners-up, decide tier2 p=0.58-0.77 | stride/permutation framing, generator number theory, chirp-table polar | **UNCLEAR license** (no LICENSE/headers) — do not port |
| 10 | 3 Partial HOT | raudio `src/raudio.c:2580` `MixAudioFrames` | f32 stereo pan-law mix, device callback | fir_mac32 p=0.72, cov 1.28 | pan-law transcendental + interleave + accum (P1/P5) | zlib |
| 11 | 3 Partial | HazelAudio `mixer_c.cpp:53-68` `do_fastbsinc` | phase-interp sinc resample MAC | fir_mac32 p=0.59, decide partial p=0.96 | coeff interp + variable taps + phase stepper new proof | LGPL-2.0 FLAG |
| 12-13 | 3 Partial HOT | raudio miniaudio linear resampler lerp+phase; `ma_pcm_s16_to_f32__reference` | resample phase machine; int->float scale | none p=0.92 / mul32 p=0.61 | frac-phase state + LPF; scaling loop (P1) | permissive |
| 14-15 | 3 Partial | bisqwit `dft.cc:9` naive DFT; `fft_tukey.cc:99` Tukey combine | complex MAC reduction; strided twiddle-MAC | runners-up cmul32/fir_mac32 | N-term complex accum; complex strided MAC (P1) | UNCLEAR |
| 16-18 | 3 Partial | fix32_fft `fix32_fft.h:318-321` twiddle rotation; `:329-391` butterfly (borderline p=0.59 vs gap 0.40); `test_fft.c:181-184` TEST-ONLY conj-mult | Q31 fixed-point rotation/butterfly | conj_cmul32/cmul32 shape only, reusable <=0.12 | Q31 rounding + scaling invariance + disjointness (P1+P5+P9); test-only: do not backport | MIT; upstream **no PRs / issues only, AI contributions prohibited** |
| 19-20 | 3 Partial | raudio `ma_pcm_f32_to_s16__reference`; `raudio.c:1261` `LoadWaveSamples` | dither+clip+scale; u8/s16->f32 normalize | none p=0.98 both | dither/truncation semantics; offset-binary mapping | permissive |
| 21+ | 4 Gap | musializer `plug.c` fft/amp/Hann/squash/smooth/fft_push (6 kernels, all decide gap p=0.71-0.91) | radix-2 FFT, log-mag, Hann, normalize, smoothers, ring | choice=none throughout | full new proofs; P5/P6/P9 patterns may transfer | MIT; upstream takes only small bug/doc PRs |
| 21+ | 4 Gap | bisqwit `dft.cc:32` small-N; `exp.*` polar twiddles; `speech/main.cc:58` Gauss+dB chain; `:14` Burg LPC | butterflies, transcendentals, window/dB, lattice | none p=0.93-0.98 | new proofs incl P6 passivity for Burg | UNCLEAR |
| 21+ | 4 Gap | fix32_fft `FIX_MPY`, bit-reversal, `fix32_shift` | Q31 mul, permute, block shift | none p=1.0 | local proofs | MIT; no-PRs rule |
| 21+ | 4 Gap | HazelAudio `src/HazelAudio.cpp` wrapper | param passthrough, no kernel | n/a | none | mixed-license checkout FLAG |
| 21+ | 4 Gap | colorchord `dft.c` DoDFT/DoDFTQuick/HandleProgressive/HandleProgressiveInt/IntSkippy (6) | direct/progressive/int8-table DFT + isqrt mag, f32 + fixed | none p=0.91-1.0, reusable <=0.11 | Goertzel/DFT, decimation, IIR leak + phase-wrap, fixed MAC — all new | permissive triple (CC0/MIT-x11/NewBSD) |
| 21+ | 4 Gap | colorchord `DFT32.c` HandleInt/UpdateOutputBins/SquareRootRounded (3) | 32-bit skippy DFT + approx-norm + isqrt | none p=0.99-1.0 | accum + scheduler + leak; approx-norm bound | permissive; embedded STM LICENSE notes vendored ST/CM libs |
| 21+ | 4 Gap | colorchord `decompose.c`/`notefinder.c`/`filter.c`/`util.c`/`embeddednf.c` (7) | peak-pick, Gaussian-mixture expf, 3-tap blur, chromagram fold, fixed peak-track, circular mean | none p=0.88-1.0 | closest is blur vs fir_mac32 (0.08); rest entirely new | permissive; hidapi offers GPLv3/BSD choice (non-DSP, BSD avoids copyleft) |

## Unresolved / named gaps

- `cnlohr/colorchord`: scored via retry — 15 kernels, all Tier 4 (DoDFTQuick batched under DoDFT, not independently scored).
- bisqwit/fft license UNCLEAR — never port into `proofs/dsp_core/`.
- HazelAudio OpenAL-Soft is LGPL-2.0 — copyleft wall for any reuse.
- fix32_fft + musializer upstream rules: issues-only / tiny-PRs-only — fork-side proofs only.
- Tier labels rest on Jev decide verdicts, not numeric 0-3 scores; modest match p — proof-checker build still required.
- Open-PR overlap unchecked except fix32 (zero PRs); musializer notes upstream PR #11 ref.
- Unscored-but-noted: fix32 `genrotations.c`, musializer vendored decoders, HazelAudio Vorbis/minimp3, bisqwit match-only kernels.
