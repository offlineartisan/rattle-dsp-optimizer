# Wave 9 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`tsoding/boomer`, `tsoding/lust2d`, `cnlohr/voxeltastic`,
`cnlohr/shadertrixx`, `bisqwit/password_codecs`, `ThePrimeagen/esp32-template`).
Clones: `/tmp/rattle_dsp_scout/wave9/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

R01–R44: 2x T2 (needs_review), 11x T3, 31x T4, 1x N/A. Zero T1. Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | T2 nr | shadertrixx `AudioLink.shader:431-443` Pass5-VU | sum-of-squares+abs-peak+sqrt RMS over 1023, HLSL f32 | none (fir_mac32 0.15); T2 p=0.60 conf 0.47 nr | dot-self + sqrt lemmas (P1/P4); fir_mac MAC-shape only | MIT; Unity CRT GPU, CPU-f32 backport |
| R02 | T2 nr | shadertrixx `ColorChordStep1CRT:61-101` Step1 DFT | exp-decay sincos DFT 1023 + magsq + IIR | none; T2 p=0.49 conf 0.32 nr | magsq_fma covers final \|a\|^2 only; decay-weighted complex dot + phase unproved (P1/P7) | MIT; GPU, CPU backport |
| R03 | T3 nr | shadertrixx `AudioLink.shader:163-244` Pass1 DFT | triangular-windowed sincos DFT conv 2046 + mag + IIR | none (fir_mac32 0.05); T3 p=0.43 conf 0.24 nr | windowed-dot + sincos + mag lemmas (P1/P5/P8) | MIT; GPU, CPU backport |
| R04 | T3 | voxeltastic `game.js:202` CellAt + `:248` LoadMap | central-diff gradient normals 64x64x32 u8 vol, JS f64 | none; T3 p=0.75 | sub/div fragments; stencil + clamped borders NEW (P5-adj) | BSD-2-clause; browser JS at load |
| R05 | T3 | voxeltastic `J3DIMath.js:1018` vec3 ops | length/dot/cross/axpy/multVecMatrix+persp-div | none; T3 p=0.70 | dot/axpy MAC-like (fir_mac64-adj); sqrt/cross/div NEW | Apple-BSD+Lohr; browser JS |
| R06 | T3 | voxeltastic `J3DIMath.js:524` multiply | 4x4 matmul 16 four-term dots, f64 | none (fir_mac64 .06); T3 p=0.68 (T2 .24) | layout + 16-way composition unproved; composed-MAC candidate | Apple-BSD+Lohr |
| R07 | T3 | voxeltastic `:307` invert + `:909` det | 4x4 Laplace det + 16-cofactor adjoint | none; T3 p=0.68 | det/adjoint entirely NEW; scalar frags only | Apple-BSD+Lohr |
| R08 | T3 | voxeltastic `frag-pass1.js:53` UpdateSoFar (+RGBA twin) | front-to-back volume compositing pow+dot+fma | none; T3 p=0.70 | pow/dot/alpha-accum unproved; scalar frags only | BSD-2; GPU fragment |
| R09 | T3 | voxeltastic `vert-pass1.js:25` ray-gen | normalize/cross basis camera | none; T3 p=0.67 | cross/normalize unproved | BSD-2; GPU vertex |
| R10 | T3 | voxeltastic `process_to_binary.c:55` box-downsample+transpose | int box avg/div + affine remap + XZ transpose | none; T3 p=0.69 | integer avg+transpose outside float catalog (P5 idea only) | file-local MIT-style + personal-use note; root BSD-2 |
| R11 | T3 | voxeltastic `J3DIMath.js:412` rotate | axis-angle Rodrigues, half-angle sin/cos | none; T3 p=0.74 | transcendentals + 9 mul-add; no fit | Apple-BSD+Lohr |
| R12 | T3 | voxeltastic `frag-pass1.js:62` TraverseIn | DDA voxel traversal loop | none; T3 p=0.60 | data-dep break/continue + tex fetch unprovable (P3/P9 no fit) | BSD-2; GPU fragment |
| R13 | T3~T4 tie | voxeltastic `:679` lookat | orthonormal basis + translate + mul | T3 p=0.50 vs T4 p=0.48 | sqrt-divide norms + cross outside catalog | Apple-BSD+Lohr |
| R14 | T4~T3 AMBIG | voxeltastic `:140` Intersect | ray-AABB slab test + narrow | T4 p=0.50 vs T3 p=0.49 | per-axis div + branchy bounds; prove locally | BSD-2; GPU fragment |
| R15 | T4 (T2 runner) | boomer `la.nim:1-41` vec2/length/normalize | 2D add/sub/mul/div + sqrt-dot + normalize, Nim f32 | none (magsq_fma .04) r0.20; T2 p=0.51 nr (T4 .26) | sqrt+div NEW; scalar mul32/add32 too fine-grained | MIT; CPU scalar x86-64 — top upgrade candidate |
| R16 | T4 | voxeltastic `game.js:138` HSVtoRGB + `:439` LUT | HSV sector colormap + opacity ramp to 256 LUT | T4 p=0.53 vs T3 .47 | 6-way branch + modulo color math | BSD-2; browser JS |
| R17 | T4 nr | shadertrixx `AudioLink:350-379` Pass3-4Band | per-band bin-mean + LinearEQ + log/cubic atten + fade | T4 p=0.45 nr (T3 .38) | log/pow/saturate chain entirely outside dsp_core | MIT; Unity GPU only (tex feedback) |
| R18 | T4 nr | boomer `boomer.nim:92-100` Flashlight | exp-decay radius + clamped shadow ramp | T4 p=0.48 nr (T2 .34) | biquad/fir_mac-shaped, no kernel; local proof | MIT |
| R19 | T4 nr | boomer `navigation.nim:20-34` Camera | zoom-pivot rescale + exp friction decay | T4 p=0.45 nr (T2 .35) | rescale + decay-loop stability NEW (P6-adj) | MIT |
| R20 | T4 nr | shadertrixx `LaplacianFloorCalc:47-80` (+dup) | 5-pt Laplacian stencil + leapfrog + IIR decay | T4 p=0.64 nr (T3 .22) | 2D stencil PDE outside biquad; stencil-energy proof (P6/P9) | MIT; Unity GPU |
| R21 | T4 | lust2d `game.js:9` render | bouncing-rect integrator, JS f64 MuJS-interp | none (add64 .25); T4 p=0.96 | scalar JS physics, no DSP structure | MIT-style Tsoding2025 |
| R22 | T4 | lust2d `raymath.h:399` Vector2Transform | 2D affine transform, f32 MACs | none; T4 p=0.99 | small graphics dots, not filter/complex kernel | vendored raylib zlib (upstream=raylib) |
| R23 | T4 | lust2d `raymath.h:2099` QuaternionMultiply | Hamilton quat product | none (cmul32 .04 WRONG algebra) | 4-D vs 2-D algebra mismatch | raylib zlib |
| R24 | T4 nr | boomer `frag.glsl:1-22` spotlight mix | tex sample + mirror flip + radial mix via length() | T4 p=0.77 nr | mag_fma similarity superficial | MIT; GPU GLSL |
| R25 | T4 nr | shadertrixx `tanoisegen.c:11-37` LFSR | Fibonacci LFSR taps19/16 -> u8 noise | T4 p=0.77 nr | PRNG; bit-serial vs P3 thematic only | MIT |
| R26 | T4 | shadertrixx `Step2CRT:114-167` peak | masked local-max + parabolic sub-bin interp + Q | T4 p=0.82 | argmax/sort/peak-merge control, no neighbor | MIT; Unity GPU |
| R27 | T4 | boomer `vert.glsl:1-24` to_world | per-axis NDC mapping, GLSL vert | T4 p=0.89 sel | GPU affine/ratio math outside CPU scope | MIT; GPU non-CPU |
| R28 | T4 | lust2d `raymath.h:1622` MatrixMultiply | 4x4 f32 matmul 16 dots | none (fir_mac32 .07); T4 p=1.0 | no matmul cover at this shape | raylib zlib |
| R29 | T4 | lust2d `raymath.h:1513` MatrixInvert | 4x4 adjugate inverse + recip det | T4 p=1.0 | no inverse/det proofs | raylib zlib |
| R30 | T4 | lust2d `raymath.h:2174` QuaternionSlerp | slerp dot + acosf/sqrtf/sinf | T4 p=1.0 | transcendental libm path, no trig coverage | raylib zlib |
| R31 | T4 | lust2d `jsmath.c:84` Math_random | Lehmer PRNG u64 mulmod + xorshift + f64 scale | T4 p=1.0 | modular-arith PRNG outside kernel set | vendored mujs ISC |
| R32 | T4 | shadertrixx `FortyPixelPrint:84-145` font | u32 5x7 bitmask decode + upscale + edge | T4 p=0.90 | font raster; P3 kinship pattern-only | MIT (Lohr header) |
| R33 | T4 | shadertrixx `tanoise.cginc:198-215` value noise | matrix scramble + smoothstep + offset-LUT trilinear | T4 p=0.93 | texture-LUT procedural noise, no neighbor | MIT/X11/NewBSD/CC0; rewritten from CC-BY-NC-SA concept |
| R34 | T4 | shadertrixx `hashwithoutsine:107-199` simplex | frac mul-add hash + skew + w^4 surflet | T4 p=0.93 | hash-based procedural noise, no neighbor | MIT (Hoskins/Miropolskiy/cnlohr) |
| R35-40 | T4 | password_codecs swspass/guardicpass/simonspass/metroid/olympass/punchout (+batched: kidicarus, olympass loops, rcr/bomber/dynablaster/ironsword/gijoe/solar/bubbob) | bitrev/SWAR/checksum; 6-bit pack+XOR cipher; 5<->8b repack; rotl/BSWAP/checksum; CBC-like 6-bit chain; OpenMP brute-force decrypt (repo's only hot kernel, 1e10) | none p=1.0 throughout; T4 p=0.86-1.0 | no bitrev/permute/SWAR/codec/cipher kernel; FFT-bitrev kinship is op-mismatch; P9-shaped parallel but per-lane cipher unproved | MIT (2016 Yliluoma); video-series provenance |
| R41 | T4 | shadertrixx `ColorChordVRC:11-64` colorspace | piecewise bin->hue + HSV->RGB | T4 p=0.97 | colorspace convert, no DSP content | MIT; Unity GPU |
| R42 | T4 | boomer `screenshot.nim:134-143` saveToPPM | BGRA->RGB swizzle writing PPM P6 | T4 p=0.97 sel | byte-shuffle I/O, not DSP math | MIT |
| R43 | T4 | lust2d `lust2d.c:11` engine glue | C int->u8 channel extract | T4 p=1.0 | FFI marshalling, no arith kernel | MIT-style |
| R44 | N/A | esp32-template (whole shard) | TFT hello-world + heap stats; NO ADC/DAC/PWM/filter/FFT/matrix/audio/shader math anywhere | zero Jev calls (nothing to score) | nothing to prove/backport; [env:native] refs nonexistent sources | **UNCLEAR** (no LICENSE/README/headers; all-rights-reserved) — DO NOT fork |

## Escalation

- **A real-spectral DSP (escalate first)**: R01-R03 shadertrixx VU/Step1/DFT — dot-self+sqrt (P1/P4), decay-weighted complex dot + phase recurrence (P1/P7), windowed-dot + sincos + mag (P1/P5/P8); all CPU-f32-backportable; MIT.
- **B composed-MAC/matmul (proof-family candidate)**: R06 voxeltastic multiply + R05 vec3 dot/axpy + R28 lust2d MatrixMultiply + R22 Vector2Transform — fir_mac dot fragments exist but layout + N-way composition unproved; one composed-dot lemma lifts 4 kernels.
- **C stencil/PDE**: R20 Laplacian 5-pt + leapfrog (P6/P9) + R04 CellAt central-diff (P5-adj) + R10 int box-downsample (int avg outside float catalog).
- **D sqrt/div-normalize + cross**: R13 lookat + R05/R09 vec3/ray-gen + R15 boomer vec2 (T2-leaning p=0.51, r=0.20 — top upgrade candidate) + R18/R19 decay envelopes (P6-adj). sqrt+div lemma unlocks cluster.
- **E transcendentals/control (defer)**: R11 rotate + R30 slerp + R12 DDA + R26 peak-argmax + R14 slab + R16/R41 HSV — data-dep branches + libm; no dsp_core path.
- **F out-of-scope non-DSP (do not escalate)**: R35-R40 password codecs + R25/R31 PRNG + R32-R34 noise/font + R42 PPM + R43 FFI + R44 esp32 N/A — no proof relevance.

## Licenses

- boomer MIT; lust2d MIT-style + mujs ISC + raylib zlib + nob.h PD (vendored upstream=raylib/mujs); voxeltastic BSD-2 + Apple-BSD J3DIMath + file-local MIT-style converter note; shadertrixx MIT (+Superpalm MIT, Shaderfes zlib, AudioLinkFire MIT, CC0 blocks, Models MIT/X11); password_codecs MIT.
- NO GPL/LGPL/AGPL/MPL anywhere. No CONTRIBUTING/CoC/CLA/AI-policy in any shard.
- **FLAG**: esp32-template license UNCLEAR (no grant) — blocks any fork/backport regardless.

## Unresolved

- Boomer k1 vec2 T2 p=0.51 nr vs match-none p=0.95 — human call on T2/T3 upgrade vs T4; k2/k3/k5 nr p=0.45-0.77.
- Voxeltastic k3 Intersect T4/T3 margin 0.01; k8 lookat T3/T4 near-tie.
- Shadertrixx k1/k2/k3 T2-vs-T3 ambiguity (conf 0.24/0.32/0.47; match none p>=0.81) + k4/k6/k9 low-margin T4; DFT-method2 + Pass6 note-IIR batched, not separately scored.
- Lust2d unscored by design: raylib audio bodies (declarations + prebuilt .a/.so, no source), mujs jsdtoa/jsdate/jsregexp, raymath helpers beyond 5 scored (batched).
- Voxeltastic unscored trivial wrappers by design (frustum/ortho/perspective, broken decompose ref, orbit trig, UpdateMapRandom, CNWebGL boilerplate, legacy shaders).
- Password_codecs batched files share verdicts without separate JEV calls.
