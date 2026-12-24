# Wave 6 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`TheCherno/Sparky`, `TheCherno/RayTracing`, `gingerBill/gordon2d`,
`tsoding/koil`, `cnlohr/embeddedDOOM`, `pixijs/filters`).
Clones: `/tmp/rattle_dsp_scout/wave6/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

62 kernels: ~17x T3-partial, ~45x T4-gap. ZERO Tier 1/2. All match=none except one
cmul32 try-list (R01).

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | T3 (T2-adj) BEST | gordon2d `crow2d/draw.odin:96` rotate_vectors | 2D rotation c*px-s*py, Odin f32 | cmul32 TRY-LIST p=0.39 (only non-none in 6 shards), reus 0.20; T2 p=0.39/T3 p=0.29 nr | sincos + vertex-loop around cmul32 core | **UNCLEAR** (no LICENSE text, all-rights-reserved) — DO NOT BACKPORT |
| R02 | T3 | pixijs/filters `grayscale.frag:1` luma | 3-dot (0.299/0.587/0.114) f32 GLSL+WGSL | none p=0.62, reus 0.23 (highest of 62); T3 p=0.57 nr | pointwise dot -> scalar mul/add only; biquad try-list spurious | MIT; GPU-only (no Rattle cover) |
| R03 | T3 | RayTracing `Renderer.cpp:184-199` ClosestHit | world-pos FMA + vec3 normalize | none p=0.93; T3 p=0.92 sel m=0.85 | FMA->mul32/add32; normalize needs NEW rsqrt proof | MIT |
| R04 | T3 | RayTracing `:139-182` TraceRay | ray-sphere quadratic + sqrt + div | none p=0.96; T3 p=0.87 sel | dot/MAC fragments; sqrt/div/branch NEW | MIT |
| R05 | T3 | RayTracing `Camera.cpp:122-138` RecalculateRayDirections | mat4-vec4 unproject + normalize + persp-divide | none p=0.99; T3 p=0.82 sel | lane MACs; mat4-inverse/normalize/divide NEW | MIT |
| R06 | T3 | embeddedDOOM `i_sound.c:579-638` I_UpdateSound | 8ch u8->s16 LUT mix, phase-step resample, sat clamp, 11025Hz | none p=0.99; T3 p=0.80 sel | int add+clamp fragments; LUT-sum+phase-step+clamp NEW (P3/P5-adj) | **id Limited Use RESTRICTIVE** — DO NOT backport |
| R07 | T3 nr | eDOOM `s_sound.c:753-818` S_AdjustSoundParams | approx-dist clip + atten + finesine pan, 16.16 | T3 p=0.78 nr | LUT-sine pan + atten-law NEW | id Limited Use |
| R08 | T3 nr | eDOOM `r_main.c:457-506` R_ScaleFromGlobalAngle | finesine-ratio proj scale + clamp | T3 p=0.76 nr | sine-ratio law NEW | id Limited Use |
| R09 | T3 nr | RayTracing `:104-137` PerPixel | 5-bounce path loop | T3 p=0.72 nr | accum->add32/mul32+P9; RNG/sqrt NEW | MIT |
| R10 | T3 nr | eDOOM `i_sound.c:353-376` addsfx pan | x^2 int stereo sep law | T3 p=0.70 nr | x^2 law+clamp NEW | id Limited Use |
| R11 | T3 nr | eDOOM `p_maputl.c:65-100+230-252` line-side/intercept | FixedMul cross + FixedDiv intercept | T3 p=0.67 nr | side-branch + overflow-shifts NEW | id Limited Use |
| R12 | T3 nr likely-T4 | RayTracing `Camera.cpp:71-82` yaw/pitch | angleAxis + quat cross/normalize | T3 p=0.63 nr m=0.27 | sin/cos+quat-norm entirely outside catalog | MIT |
| R13 | T3 nr | koil `client.c:291-330` cull_and_sort_sprites | sprite proj + cos cull + persp-divide | T3 p=0.59 nr (T4 .38) | real-valued + norm/div/cull NEW | MIT; wasm32-only (no Rattle cover) |
| R14 | T3 nr | eDOOM `r_draw.c:105-148` R_DrawColumn | 16.16 DDA wall-column scaler + colormap LUT | T3 p=0.57/T4 .43 nr | DDA+LUT-index memory proof NEW | id Limited Use |
| R15 | T3 nr | pixijs `convolution.frag:1` conv3x3 | 3x3 spatial conv MAC, GLSL+WGSL | T3 p=0.52 nr m=0.10 | tex-fetch unprovable; fir_mac is 1-D not 2-D stencil | MIT; GPU-only |
| R16 | T3 nr | RayTracing `:7-18+61-76` ConvertToRGBA epilogue | frame accum, /N avg, clamp01, RGBA pack | T3 p=0.53 nr m=0.23 | clamp + quantize/pack NEW | MIT |
| R17 | T3 nr | eDOOM `p_maputl.c:48-58` P_AproxDistance | max+min/2 approx euclidean, 16.16 | T3 p=0.53/T4 .40 nr | approx-error bound NEW | id Limited Use |
| R18 | T4 nr closest gap | Sparky `mat4.cpp:42` mat4::Multiply | 4x4 f32 dot-MAC nest | fir_mac32 runner-up p=0.39; gap p=0.59/part .37 nr | NO mat4 blocking/transpose glue (P8/P9 only) | Apache-2.0 |
| R19 | T4 nr | Sparky `mdct.c:397` mdct_backward rotation | complex-twiddle 2x2 MAC + window + scale | cmul32/f32x4 p=0.08 ea; gap p=0.51/part .46 nr | rotate pairs cmul-shaped w/ negated/accum variants; window/scale NEW | BSD-3 Xiph |
| R20 | T4 nr | koil `stats.c` rb_push/stat_samples_average | mod-index ring + windowed mean, native C | reus 0.16; gap p=0.55 (T3 .29/T2 .14) | ring-index + uniform-window proof NEW, P2-adjacent | MIT; x86-64 server — ONLY koil kernel on Rattle-covered backend |
| R21 | T4 nr x2 | eDOOM R_PointToAngle + R_PointToDist | tantoangle-LUT arctan; FixedDiv cosine range | gap p=0.57/0.55 nr | LUT chains dominate; clamp/div fragments only | id Limited Use |
| R22 | T4 sel group | Sparky gorilla-audio mixer + sat-clamp; libvorbis LPC autocorr/Levinson + order-m IIR + MDCT butterfly + smallft dradf2 | CPU audio chain | none throughout, gap p=0.99-1.0 | pitch-resample indexing; saturation (NO kernel); autocorr/Levinson; arbitrary-order feedback (biquad=order-2 only); butterfly/stage; packed interleave+perm | gorilla-audio UNCLEAR (no license file); libvorbis BSD-3 + Degener/Bormann notice |
| R23 | T4 group | Sparky vec3/quat/Rodrigues; gordon2d line/ellipse/ring/splines; koil vec-suite/DDA/camera/floor/wall/sprites/ballistic/player/angle/bob/atten | vec/quat/trig | none; gap p=0.69-0.99 | NO sqrt/rsqrt/div-norm, NO quat-4-el product, NO transcendental/osc kernels at all | Apache-2.0 / UNCLEAR / MIT |
| R24 | T4 group GPU | pixijs kawase/tiltshift/motionbox/radial/zoom/adjustment/hsl/emboss/simplex/shockwave; gordon2d shader_frag + MVP + font + scissor + sound_play STUB (zero audio DSP) | shaders/display filters | none; gap p=0.55-0.93 | GPU execution / texture geometry / hash-noise; local-proof-only | MIT / UNCLEAR |
| R25 | T4 group fixed | eDOOM FixedMul/Div, I_SetChannels pow-table, R_DrawSpan 2D-DDA, R_DrawFuzzColumn gather | fixed-point/LUT/embedded | none; gap p=0.64-0.95 | int64-shift/saturate; pow tablegen; 2D-step+wrap+LUT; data-dependent gather | id Limited Use |

## Escalation

1. **Missing-kernel families** (by frequency): (a) sqrt/rsqrt/divide-normalize + real-dot/magnitude (mag_fma is complex-f32x8, wrong shape); (b) transcendental sin/cos/atan2/pow + oscillators + LUT-sine/tantoangle laws — dsp_core has ZERO; (c) saturation/clamp + float->int quantize/pack (P5 pattern-only); (d) FFT/MDCT butterfly+stage+window + arbitrary-order IIR + autocorr/Levinson; (e) 2-D stencil vs 1-D fir_mac mismatch; fixed-point shift/saturate + DDA/LUT-index proofs.
2. **Backend coverage**: only Sparky-CPU, RayTracing fragments, koil-stats server, eDOOM-scalar sit on Rattle-coverable CPU families — all still unverified C/C++. OUT of scope: all pixijs shaders (GPU), gordon2d js_wasm32/windows + GPU, koil wasm32 + browser-JS, eDOOM RV32IMA. Deprioritize GPU/wasm-only for proof investment.
3. **License gates (BLOCKED)**: gordon2d UNCLEAR (all-rights-reserved; R01 unusable until clarified) + gorilla-audio UNCLEAR (check upstream) + embeddedDOOM id Limited Use RESTRICTIVE (educational/non-commercial; cnlohr delta only is permissive; DO NOT backport base) + Sparky/FreeImage COPYLEFT-adjacent (FreeImage Public License MPL-1.0-derived 'COVERED CODE'; NEVER copy into proofs/dsp_core). CLEAR: RayTracing MIT, koil MIT (CONTRIBUTING: small bugfix/doc PRs only, forks welcome), pixijs MIT, Sparky-core Apache-2.0, libvorbis BSD-3 (+Degener/Bormann notice on lpc).
4. **Settlement queue (16 ambiguous)**: gordon2d rotate_vectors T2/T3/T1 split; Sparky mat4::Multiply + mdct_backward (follow-up: swap inner op, run proof checker); RayTracing PerPixel/ConvertToRGBA/yaw-pitch; koil k1/k4/k6/k8/k12/k13; eDOOM draw_column/aprox_dist/point_to_angle/point_to_dist/S_AdjustSoundParams; pixijs conv3x3/luma (+spurious biquad try-list)/emboss/kawase/motion/tilt/zoom/simplex. Plus gordon2d k4/k5 tier4-selected but reuse=true (likely scalar add/mul noise).
5. **Recommended next proofs (ROI order)**: P-new-1 scalar f32 sqrt/rsqrt + 3/4-el real dot/normalize w/ P4 finiteness; P-new-2 saturating narrow + clamp01 + f32->int quantize/pack; P-new-3 small-N (k=3,4,9) fixed-tap dot/MAC + 2-D stencil framing; P-new-4 cmul-core 2D-rotation w/ sincos-loop glue (settles R01/R19 toward T2); P-new-5 order-m IIR-unroll glue over biquad (P7) + FFT butterfly/stage. Full transcendental-from-scratch deferred (largest cost, lowest near-term ROI).

## Unresolved

- No T1/2 verified; all 16 needs_review tiers unsettled — human settlement before any backport.
- Unscored by design: Walnut RNG submodule (empty); Sparky vec2/vec4, mat4 Invert/Transpose/LookAt/Perspective, Box2D b2Math (zlib), FreeImage resamplers (do-not-touch), ImageLoad.cpp uninspected; gordon2d odin.js vendored w/o header; koil stb_image resamplers/IDCT (vendored PD), server.c/cws/sha1/sort; pixijs ~20 sibling shaders batched.
- License checks outstanding: gordon2d upstream clarification; gorilla-audio upstream license; eDOOM base-vs-delta file boundary.
- No dsp_core migration check needed (zero T1/2 claims); no proof-checker swap experiment run for R18/R19.
