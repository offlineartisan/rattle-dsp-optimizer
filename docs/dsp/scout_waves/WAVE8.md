# Wave 8 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`tsoding/voronoi-opengl`, `tsoding/sowon`, `tsoding/hue_stretch`,
`cnlohr/esp32s2-cookbook`, `bisqwit/viewnes`, `CoffeeBeforeArch/parallel_programming`).
Clones: `/tmp/rattle_dsp_scout/wave8/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

26 ranked: 1x T3 Partial, 25x T4 (several ambiguous). Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | T3 | hue_stretch `hue_stretch.c:69-84` blur loop | direct-form conv Vector4 palette x gaussian + min(x,1) saturate, f32 | fir_mac32 p=0.52 (none .28, f32x8 .20), reus 0.31; T3 p=0.95 | fir_mac32 per lane x4 (or f32x8 repack); clampi loads + Vector4Min saturate NEW (P3/P4-adj); proof_reusable noul=0.50 | Public Domain file, no root LICENSE |
| 2 | T4* AMBIG | sowon `main.c:87-99` frag + `:195` color-mod | per-pixel RGBA tint multiply, GLSL f32 | none p=0.55 BUT mul32 p=0.43 try=[mul32]; T4 .44/T3 .29/T1 .21 nr | mul32-like but GPU-fragment-only; gap unless CPU backport in scope | MIT + PD images |
| 3 | T4 | voronoi `main_opengl.c:205-255` seeds+render+lerpf | cosf/sinf polar init, pos+=vel*dt Euler + bounce | none p=0.97; T4 p=0.58 nr (T3 .40) | transcendentals + branchy bounce; only vel*dt MAC resembles fir_mac | MIT |
| 4 | T4 | voronoi `color.frag:15-23` fragment | length()/length(res) -> gl_FragDepth + marker | none (magsq_fma 0.08); T4 p=0.95 sel | GPU-only; sqrt/div unproved | MIT |
| 5 | T4 | sowon `common.c:160` + `main.c:325-329,453-456` pacing | aspect-fit scale + floorf layout, ns-tick dt, 60fps cap | none; T4 p=1.0 sel | layout/pacing arithmetic; prove locally | MIT |
| 6 | T4 | sowon `main.c:233` render_penger_at | sprite-walk timing, modular index + progress | none; T4 p=0.92 sel | modular-index animation math | MIT |
| 7 | T4 | hue_stretch `:29-50` histogram | int32 hue histogram + f32 normalize/reduce | none; T4 p=0.97 | convert + binning + data-dependent increments; no P-pattern fits | PD file |
| 8 | T4 | esp32s2 `graph_values_over_time.c:88` (+2 family) | windowed min/max reduction over f32 ring + clamp + affine rescale | none; T4 p=0.94 exit-0 | no reduction/minmax/affine kernels; P4 could support NEW proof; host x86-64 feasible | MIT |
| 9 | T4 | hue_stretch `:52-67` redistribution | fractional bucket-fill Vector4 scale-add + convert | none; T4 p=0.81 | while-loop control + transcendental convert dominate | PD file |
| 10 | T4 | sowon `common.c:112` state_update | timer integrator + wiggle + floorf | none; T4 p=0.88 sel | time-integration + wall-clock; P4 only if bounded | MIT |
| 11 | T4 | voronoi `main_ppm.c:69-74,142-155` sqr_dist naive | int32 squared-dist argmin over 20 seeds/px | none; T4 p=0.44 nr m=0.03 (T3 .41) | no argmin/min-reduction or integer magsq proof | MIT |
| 12 | T4 | hue_stretch `:156-175` gaussian_kernel | libm exp/sqrt + lerp grid + sum-normalize | none; T4 p=0.97 | transcendental exp/sqrt; only normalize trivially provable | PD file |
| 13 | T4 | voronoi `:186-215` depth-buffer min | full-image d<depth swap per seed | none; T4 p=0.57 nr (T3 .42) | NEW P9-disjoint-slice + min-reduction proof | MIT |
| 14 | T4* nr | esp32s2 `touchgraph.c:130` peak-pick + `:197` sinlut | argmax over 5 pads + fixed-point angular interp + int8 sin-LUT vector | none; T4 p=0.67 nr (T3 .25) | div/mul/sub32 op-level only; argmax+LUT-interp NEW (P5 candidate) | MIT; Xtensa ESP-IDF |
| 15 | T4 | esp32s2 `badappleplay.c:87` got_video_frame | grey quantize + bitmask threshold + 8px bit-pack | none; T4 p=0.93 | no quantize/bit-pack kernel; P3 closest for NEW proof | MIT; host x86-64 + LCD |
| 16 | T4 | viewnes `view.cc:275-304` PutChar/PutBigChar | bitmap font blit, bitmask test select | none; T4 p=0.98 | P3 covers checks not select-stores | zlib-style |
| 17 | T4 | esp32s2 `main.c:31` hueval + `:88` WS2812 pack | piecewise-linear hue ramp + GRB bit-bang | none; T4 p=0.99 | no ramp/bit-bang kernels | MIT; Xtensa bare-metal |
| 18 | T4 | viewnes `view.cc:231-268` RenderDumpLine | tile ROM address math (div/mod) | none; T4 p=0.95 | div/mod for addressing only, div32 N/A | zlib-style |
| 19 | T4 | viewnes `crc32.cc:58-78` crc32_update | table CRC32 feedback loop | none; T4 p=1.0 | GF(2) poly-division, not ring feedback (P1/P5 need +/*) | zlib-style |
| 20 | T4 | viewnes `mario.hh:103-150` GetMarioBit | ordered dithering vs 4x4 Bayer thresholds | none; T4 p=1.0 | threshold-quantize decision logic | zlib-style |
| 21 | T4 | viewnes `view.cc:443-472` RenderGFX | NES 2bpp planar decode + palette LUT + 2x upscale | none; T4 p=1.0 | unpack + LUT-store idiom absent (no P-match) | zlib-style |
| 22 | T4 | esp32s2 `esp32-s2-dig-controller-with-adc-dma.c:63` isr | SPI3-DMA double-buffer handoff 1302kSPS ADC | none; T4 p=0.99 | pure data-movement/ISR; P9 relevant only if DSP added | MIT; Xtensa |
| 23 | T4 | parallel_programming `atomics.cpp:9` work() | atomic int32 counter loop, 4 threads | none (add32 0.01); T4 p=0.86 | atomic RMW + interleaving; wholly new atomics proof | **GPL-3.0 COPYLEFT** |
| 24 | T4 | parallel_programming `parallel_sort.cpp:31` (+3 batched) | parallel STL sort 1M int32 | none; T4 p=1.0 | sorting outside dsp_core entirely | GPL-3.0 |
| 25 | T4 DEAD | viewnes `view.cc:986-1017` scroll easing | cos/pow smoothstep, inside #else NOT compiled | none; T4 p=0.99 | transcendental easing; dead = no backport target | zlib-style |
| 26 | T4 unscored | parallel_programming print-only demos (5 files) | mutex-guarded std::cout prints, zero arithmetic | JEV not run (no kernel) | no compute to score or prove | GPL-3.0 |

## Escalation

- **G1 min/argmin/max reductions (highest-value NEW proof)**: #11 voronoi argmin, #13 depth scatter-min, #8 esp32 minmax+affine, #14 touchgraph argmax. dsp_core has NO reduction kernel. First feasible target #8 (host x86-64, Rattle-runnable); voronoi pair CPU follow-on; touchgraph adds fixed-point interp (G4).
- **G2 fir_mac glue extensions** (extends the ONE T3): #1 hue blur (clampi loads + Vector4Min saturate), #3 vel*dt fragment. Prove clamped-index load + saturation wrapper around fir_mac32/f32x8 (P3/P4-adj); lane-repack recipe; #3 fragment alone too small — fold into Euler-step local proof.
- **G3 integer/bitwise pixel kernels (P3-adjacent, 5+ hits)**: #21 NES decode+LUT, #16 bitmask-select blit, #20 Bayer dither, #15 quantize+bit-pack, #18 address math. P3 covers checks, NOT select-stores/LUT-stores/quantize. CRC32 GF(2) (#19) explicitly out (not ring arithmetic).
- **G4 fixed-point LUT interp (P5 candidate)**: #14 touchgraph angular interp + sin-LUT vector. Xtensa-only target limits x86-64 value — pursue only if it recurs.
- **G5 transcendental synthesis (no coverage, lowest priority)**: #12 gaussian exp/sqrt, #25 dead easing, #3/#4 cosf/sinf + GLSL length/sqrt. Only #12's sum-normalize provable; do not propose transcendentals proof for these shards alone.
- **G6 target-blocked GPU-only**: #4 voronoi GLSL frag, #2 sowon colormod. Need CPU backport to become provable; #2 is closest T4 overall (mul32 p=0.43, reus 0.24) IF CPU backport declared in scope — reviewer call.
- **G7 non-DSP / no-proof-value**: timer/pacing/animation (#5 #6 #10); data-movement (#22 ISR); concurrency/sort (#23 atomics, #24 sort, #26 print-only); ramp/bit-bang (#17); histogram (#7); redistribution control (#9). Local P4 reasoning at most.

## Licenses

- MIT: voronoi-opengl, sowon (+PD images), esp32s2-cookbook. Public Domain: hue_stretch.c file, sowon images, esp32 minimal_serial_i2s example, stb headers. zlib-style: viewnes root, sowon RGFW.h, raylib vendored. Apache-2.0: esp_tinyusb component.
- **COPYLEFT GPL-3.0**: parallel_programming root ONLY — nothing from it into MIT proofs/dsp_core.
- No CONTRIBUTING/CODE_OF_CONDUCT/AI-policy/CODEOWNERS in ANY shard. esp32 ch32fun empty submodule + B-Con sha256 comment-only (license unverified, crypto not DSP); ffmpeg linked as system libs only.

## Unresolved

- Tier ambiguities: voronoi K1 (T4 .44 vs T3 .41), K2 (.57/.42), K4 (.58/.40); sowon k3 colormod (T4 .44/T3 .29/T1 .21, GPU-vs-CPU question); hue k3 blur proof_reusable noul=0.50 (T3 p=0.95 operative); esp32 K3 touchgraph (T4 .67 vs T3 .25).
- hue_stretch raylib ColorToHSV/Vector4 precision uncited (vendored headers not opened).
- Batched/unscored: voronoi fill_circle + point_to_color (into K1), glextloader/stb_image_write (no DSP); viewnes RenderText + mouse-div + page/scroll math (trivial/UI); esp32 APLL/LEDC/RMT/I2S register math + sha256 (not DSP); parallel print-only demos (zero arithmetic).
