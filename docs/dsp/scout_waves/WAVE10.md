# Wave 10 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`gingerBill/odin-sdl2`, `gingerBill/odin-webgl-experiment`,
`tsoding/raycasting`, `cnlohr/csgp4`, `cnlohr/vpxcoding`, `t3dotgg/quickpic`).
Clones: `/tmp/rattle_dsp_scout/wave10/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

R01–R30: 14x T3, 15x T4, 1x N/A. NO Tier 1/2 hits; all Jev match=none. Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | T3 | odin-webgl `webgl_math.odin:586-595` dot_vec2/3/4+dot_quat | f32 MAC 2/3/4-lane (+i32/u32) | none (fir_mac32 0.08, try=[fir_mac32]); reus 0.30 (highest); T3 p=0.63/T2 0.31 | unrolled fixed-width dot vs looped fir_mac slices; length/stride/rounding+P4 | **UNCLEAR** (zero license files/headers) — NO copying |
| R02 | T3 | odin-webgl `:512-526` mix/lerp | f32 lerp x*(1-t)+y*t | none (fir_mac32 0.05); T3 p=0.68/T2 0.24 | 2-tap MAC shape, fixed unrolled scalar; rounding-order | UNCLEAR, no reuse |
| R03 | T3 | odin-webgl `:1024-1050` mat4FromQuat | f32 polynomial, 9 prods mul/add only | none; T3 p=0.88 exit-0 (only exit-0) | pure mul32/add32/sub32 composition; fixed 4x4 layout needs local P1 | UNCLEAR, no reuse |
| R04 | T3 | csgp4 `csgp4.h:1797-1842` dscom/resonance-coeffs | f64 chained 2x2 rotation-like mul/add, 1 div | none (cmul64 0.02); T3 p=0.87 SEL | richest scalar overlap (cmul64 shape, real coeffs); full local proof | **UNCLEAR** (Vallado-derived, author unsure) — no backport w/o clearance |
| R05 | T3 | csgp4 `:2245-2275` secular-update | f64 drift + t^2..t^4 drag polys, 1 cos+1 sin | none; T3 p=0.86 SEL | Horner chains from mul/add P1; gap=COS/SIN proofs | UNCLEAR |
| R06 | T3 | csgp4 `:807-826` gstime | f64 cubic poly + fmod->[0,2pi) | none; T3 p=0.79 | cubic mul/add P1; gap=FMOD fold + quadrant branch | UNCLEAR |
| R07 | T3 | odin-webgl `:649-652` normalize | f32 div-by-length | none (div32 0.10); T3 p=0.75 | div32+magsq sub-steps; gap=zero-length P4 | UNCLEAR, no reuse |
| R08 | T3 | odin-webgl `:953-971` mat4LookAt | f32 normalize/cross/dot->mat4 | none (~0); T3 p=0.73 | big local proof; scalar arith P1/P4 only | UNCLEAR, no reuse |
| R09 | T3 | csgp4 `:2009-2039` dpper/lunisolar-periodics | f64 sin/cos product combos | none; T3 p=0.71 | fir_mac/dot-like combo over transcendental products; gap=SIN/COS | UNCLEAR |
| R10 | T3 | csgp4 `:2441-2494` shortperiod-orient | f64 sqrt/div/atan2 chains + 3x3 rot | none; T3 p=0.71 | matvec overlap; gap=SQRT/ATAN2/SIN/COS + div-nonzero | UNCLEAR |
| R11 | T3 | csgp4 `:2405-2425` Kepler-iteration | f64 Newton-like, sin/cos+div, <=10 iters | T3 p=0.63/T4 0.37 | sin/cos + convergence + P4 tem5 divisor | UNCLEAR |
| R12 | T3 | odin-webgl `:628-639+711-712` cross+tripleProduct | f32/i32 6-mul/3-sub + dot-cross | none (cmul32 0.02); T3 p=0.60 | scalar mul/sub/add only; no cross proof; P1 | UNCLEAR, no reuse |
| R13 | T3 | odin-webgl `:605-620` length+distance | f32 sum-sq+sqrt (JS Math.sqrt) | none (mag_fma 0.03); T3 p=0.55/T4 0.39 | mag lacks sqrt tail; JS-import sqrt unmodeled; P4/P6 | UNCLEAR, no reuse |
| R14 | T3 | odin-webgl `:673-709` reflect+refract | f32 dot-reflect + eta/sqrt/select | none (biquad spurious 0.01); T3 p=0.54/T4 0.44 | branches+sqrt+JS sqrt; dot/mul/add sub-steps | UNCLEAR, no reuse |
| R15 | T4 | vpxcoding `vpxcoding.h:288` vpx_read | u32 range-decode 1-bit + renorm(clz/table) | none; T4 p=0.51/T3 0.45 (margin 0.06 — most flippable) | all-new (interval-split + clz renorm + invariants); P3 judged non-covering | BSD-3-Clause, no copyleft; libvpx PATENTS file absent — confirm upstream |
| R16 | T4 | csgp4 `:3007-3028` jday | f64 calendar->Julian FLOOR/div chains | T4 p=0.60/T3 0.39 | FLOOR/div calendar arith outside all kernels+P1-P10 | UNCLEAR |
| R17 | T4 | odin-webgl `:1101-1159` quatFromMat+quatMulVec3 | f32 4-way max-index branch + sqrt/div + cross | T4 p=0.58/T3 0.42 | data-dep branches + sqrt/div; scalar sub-steps | UNCLEAR, no reuse |
| R18 | T4 | vpxcoding `probabilitytree.h:119` ComputeExpectedCost | entropy -sum(log(p)/log2*count), f32+libm | none (fir_mac32 0.02); T4 p=0.58/T3 0.41 (soft, offline helper) | transcendental log, no coverage | MIT footer; mixed-permissive repo |
| R19 | T4 | odin-webgl `:973-998` mat4Rotate | f32 Rodrigues, sin/cos via JS Math | T4 p=0.61/T3 0.38 | sin/cos unmodeled; FMA-ish sub-steps | UNCLEAR, no reuse |
| R20 | T4 | vpxcoding `:142` GenerateProbabilities | f32 freq sums->f64 chance->u8 quantize | none; T4 p=0.63 | float-sum error bounds + u8 quantization mapping | MIT footer |
| R21 | T4 | odin-webgl `:923-950` mat4Perspective/Infinite/Ortho3d | f32 projection + tan() via JS | T4 p=0.64/T3 0.36 | transcendental tan unmodeled; div sub-steps | UNCLEAR, no reuse |
| R22 | T4 | vpxcoding `:387` vpx_write | u32 range-encode 1-bit + renorm + carry prop | T4 p=0.68 | all-new incl carry loop (source TODO 'How to prove x>=0?') + pos<=size | BSD-3-Clause |
| R23 | T4 | odin-webgl `:1062-1099` quatDot/Nlerp/Slerp | f32 slerp: branch + acos/sin/div via JS | T4 p=0.72 | branches + acos/sin unmodeled; nlerp sub-steps | UNCLEAR, no reuse |
| R24 | T4 | vpxcoding `:204` vpx_reader_fill | 8B/4B BE load + bit-count + EOS marker | T4 p=0.76 | all-new (endian load + count<->buffer, decrypt-callback) | BSD-3-Clause |
| R25 | T4 | vpxcoding `:184+203` TreeRead/WriteSym | MSB-first implicit-tree symbol walk via vpx_read/write | T4 p=0.90 SEL | composes only gap kernels; needs tree-index invariant + callee contracts | MIT footer |
| R26 | T4 | quickpic `svg-tool.tsx:11-70` scaleSvg+convertToPng | f64 w/h multiply + Canvas2D raster/toDataURL | none (mul64 0.26); T4 p=0.69 | raster/resample/color-convert inside browser engine; nothing portable | MIT (Theo Browne 2024) |
| R27 | T4 | quickpic `square-tool.tsx:26-50` letterbox | f64 max/centering + fillRect/drawImage blit | T4 p=0.90 SEL | blit/composite browser-delegated; nothing to backport | MIT |
| R28 | T4 | quickpic `rounded-tool.tsx:48-67` rounded-clip | f64 rounded-rect path + clip + drawImage | T4 p=1.0 SEL | tessellation/AA inside browser; zero hand-written DSP (12-file sweep + grep = 0 hits) | MIT |
| R29 | T4 | odin-sdl2 `sdl_audio.odin:33-124` audio-format helpers | u16 bitmask predicates + AudioCVT resample descriptor struct | none; T4 p=1.0 SEL | predicates are 1-line bit tests; real resample math is SDL2-internal C foreign decls, out of scope; 34 .odin files all FFI bindings | NO root license; sdl2.odin zlib header; DLL LICENSEs cover bundled binaries only; no GPL/LGPL/AGPL/MPL in heads |
| R30 | N/A | raycasting `index.html:1-10` + `README.md:1-3` | 10-line redirect to tsoding.github.io/koil | no code, no Jev calls | successor out of shard | UNCLEAR (no LICENSE/headers, single commit) — all-rights-reserved |

## Escalation

- **G1 transcendentals** (blocks R05,R09-R11,R13,R18-R19,R21,R23 + csgp4 K3): sin/cos/tan/acos/log/atan2/fmod have zero dsp_core coverage; JS-Math-import variants additionally need an f64-foreign-sqrt/trig Rattle model — recommend new libm-fragment proof family or explicit out-of-scope ruling.
- **G2 shape mismatch fixed-unrolled vs looped kernels** (R01,R02,R12): fir_mac32/mag/cmul runners-up (p<=0.08) suggest a fixed-width unrolled-dot/lerp/cross lemma family would promote top T3s toward T2; P1-algebra + P4-finiteness glue is the reusable core (reus 0.13-0.30).
- **G3 sqrt/div/floor tails + branches + convergence** (R07,R10,R11,R13,R14,R16,R17): div-by-varying, zero-length normalize, FLOOR calendar arith, data-dep branches, Kepler <=10-iter convergence — scalar P1/P4 fragments cover sub-steps only; needs div-nonzero + iteration-proof patterns.
- **G4 integer/bitwise domain absent** (R15,R22,R24,R25,R20): VPX interval-split/clz-renorm/carry-prop/endian-load/tree-walk need an all-new integer-proof family (P3 judged non-covering); flippable R15 (margin 0.06) needs human T3-vs-T4 call.
- **G5 foreign-delegated execution = unprovable in-repo** (R26-R29 + webgl GLSL shaders + index.js GL/Math shims, SDL2 C internals): browser Canvas2D/GPU/SDL2/JS-Math do the real math — no Rattle kernel or backport target; Tier 4 by construction.
- **G6 license blocks reuse regardless of tier**: odin-webgl UNCLEAR (no license at all), csgp4 UNCLEAR (Vallado-derived, author-unsure), raycasting UNCLEAR, odin-sdl2 no-root-license — NO code/spec/constant copying from these four; vpxcoding (BSD-3+MIT, confirm missing libvpx PATENTS text) and quickpic (MIT) are the only permissive shards, and both are Tier 4.

## Unresolved

- Flippable tier votes (all exit-2 needs_review): vpx_read T4 .51/T3 .45; webgl length .55/.39, reflect/refract .54/.44, quatFromMat T4 .58/T3 .42, mat4Rotate T4 .61/T3 .38; csgp4 Kepler T3 .63/T4 .37, jday T4 .60/T3 .39, shortperiod/dpper .71/.29, gstime .79; webgl dot carries T2 mass 0.31 (only try=[fir_mac32] kernel).
- Unscored-but-inspected: webgl GLSL shaders (GPU) + index.js shims (WASM/GL glue, T4 by construction); csgp4_simple.h fused sgp4init_simple (batched same math); csgp4 init-only dsinit/sgp4init/initl/TLE-parsers (non-DSP); vpxcoding bittester/optimalfinder bench mains.
- License follow-ups: vpxcoding libvpx PATENTS/AUTHORS grant text absent — confirm upstream; odin-sdl2 mpg123 license body beyond head unread (third-party DLL license, doesn't touch Odin sources).
