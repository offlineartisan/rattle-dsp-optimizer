# Wave 14 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`tsoding/midpoint-circle-visualization`, `tsoding/stb_image_js`,
`cnlohr/epaper_projects`, `cnlohr/cnsky`, `t3dotgg/astro-image-gen`, `cnlohr/lamenet`).
Clones: `/tmp/rattle_dsp_scout/wave14/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

R01–R36: 8x T3, 28x T4. NO Tier 1/2. Best reusable in batch 0.28 (R01 lerp).
Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| R01 | T3 | midpoint `2021/main.rs:64+85` lerp+blend_naively | f32 lerp a+(b-a)*p per RGB ch + u32 pack, Rust | none (fir_mac32 0.06); T3 p=0.51 nr (T2 .39) | scalar sub32/mul32/add32 cover lerp body; unpack/pack + float->int casts new | MIT |
| R02 | T3 | stb_image_js `stb_image.h:3071-3076` dequantize | elementwise data[i]*=dequant[i] x64, C short*u16 wasm32 | none (mul32 0.07); T3 p=0.64 nr | per-lane mul matches mul32 op; no vector/loop proof, needs P9/P3 lifting | dual MIT/Unlicense, repo MIT |
| R03 | T3 | midpoint `:64+69` lerp+blend_gamma_corrected | f32 lerp of squared ch + sqrt/ch | none; T3 p=0.64 nr | sqrt lowering + int-square prologue outside dsp_core except mag path (not reusable) | MIT |
| R04 | T3 gap-leaning | midpoint `:101` fill_solid_aa_circle | 3x3 f32 supersample dist test + coverage count/9 + blend cb | none (magsq 0.02); T3 p=0.46 vs T4 .43 near-tie nr | control-heavy accum + callback dispatch; P9 n/a | MIT |
| R05 | T3 | stb_image_js `:1744-1748` compute_y | luma (r*77+g*150+b*29)>>8 3-tap int dot | none (biquad .09, fir_mac32 .03); T2 p=0.59 CONFLICTS -> kept T3 | nearest fir_mac32 but op order/taps+shift differ; variant proof needed | dual MIT/Unlicense, repo MIT |
| R06 | T3 | stb_image_js `:3503-3525` resample_row_hv_2 | 2x2 chroma upsample (3*near+far)>>2/>>4 | none; T3 p=0.44 nr | no resample/interp kernel; short-MAC-like only | dual MIT/Unlicense, repo MIT |
| R07 | T3 | cnsky `mandelbrot.c:148-159` main loop | fixed-point complex-square z=z^2+c int32 Q20>>12 + mag^2 escape | none; T3 p=0.91 margin .83 | per-op >>12 shifts + escape test around cmul32/magsq shapes; needs P5-style window proof | repo MIT; RV32IMA soft-core |
| R08 | T3 | stb_image_js `:3658-3681` YCbCr_to_RGB_row | 3x3 fixed-point color matrix MAC + >>20 + clamp | none; T2 p=0.50 CONFLICTS -> kept T3 | per-pixel add(mul) lines only; matrix+shift+clamp needs local proof | dual MIT/Unlicense, repo MIT |
| R09 | T4 | cnsky `hashwithoutsine.cginc:30-52` chash11/chash12 | fract-multiply integer-free hash, HLSL f32 | none; T4 p=0.93 | hash/noise, not signal processing | per-file MIT header clean; GPU shader |
| R10 | T4 | epaper `squeepaper.c:311` TestPattern gradient | 4-bit color ramp int32 mul/div | none; T4 p=0.94 | scalar int test-pattern arith, div32-adjacent but display-streaming | MIT; AVR/xtensa/ESP32/RISC-V |
| R11 | T4 | cnsky `star_texture_maker.c:112-141` BAMS quantize | double angle/mag scale+clamp+pack to BAMS, C gcc -O2 -lm | none; T4 p=0.96 | offline data-prep scaling, not hot DSP loop | MIT; x86-64 host tool |
| R12 | T4 | midpoint `:45` fill_solid_circle | int squared-dist raster test, Rust i32 | none; T4 p=0.90 sel | integer arith unproved (P5 fixed-point does not cover i32 raster) | MIT |
| R13 | T4 nr | midpoint `:130` draw_hollow_circle | float midpoint stepping + 8-way plot, Rust f32 | none (add32 .02); T4 p=0.64 nr (T3 .34) | sequential data-dependent stepping; P1/P7/P8 n/a | MIT |
| R14 | T4 nr | stb_image_js `:4636-4742` paeth + PNG unfilter | Paeth predictor + sub/up/avg byte unfilter | none; T4 p=0.42 nr (agree tier, low conf) | predictive byte filter, no catalog overlap | dual MIT/Unlicense, repo MIT |
| R15 | T4 | cnsky `csgp4_simple.cginc:1414-1436` Kepler solver | Newton-Raphson Kepler <=10 iters sin/cos per step | none; T4 p=0.91 | iterative nonlinear solve; no catalog kernel | **UNCLEAR Vallado license** (header L1-3), do not lift; GPU shader |
| R16 | T4 | cnsky `Stars-GLPOINT.shader:83-96` vert | BAMS -> sincos -> RA/Dec unit vec + mag unpack, HLSL f32 | none; T4 p=0.93 | spherical-to-cartesian transform; no trig kernels | MIT; GPU vertex shader |
| R17 | T4 | cnsky `tanoise.cginc:176-194` tanoise3 | 3x3 matrix-scramble + smoothstep + 2 tex lookups + lerp noise | none; T4 p=0.96 | texture-fetch noise; no MAC/filter structure | per-file MIT-X11/NewBSD/CC incl CC0 clean; GPU pixel shader |
| R18 | T4 | stb_image_js `:2428-2522` IDCT_1D/idct_block | AAN fixed-point 8x8 IDCT butterfly, C int32 | none; T2 p=0.38 CONFLICTS (margin .02, undecided) -> kept T4 | no DCT/butterfly kernel; P5 windows applicable locally | dual MIT/Unlicense, repo MIT |
| R19 | T4 | epaper `converter.c:18` depalette | nearest-palette argmin over 8 RGB, sum of 3 int32 squares | none; T4 p=0.96 | argmin + widen + 3-tap SoS; magsq_fma wrong dtype/shape; needs new int32 small-vec proof | MIT; x86-64 offline converter; stb v2.26 PD input |
| R20 | T4 | epaper `converter.c:86` pack loop | 4bpp nibble pack 600-wide rows | none; T4 p=1.0 | packing/shift-OR streaming, not arith DSP; no P1-P10 | MIT |
| R21 | T4 | epaper `tools/crc7.cc:8` CRC table/add | CRC-7 table (poly 0x89) + bytewise GF(2) accum | none; T4 p=1.0 | checksum/GF(2) outside dsp_core scope | hazelnusse/crc7 URL attribution, no in-file header; root MIT |
| R22 | T4 | epaper `base.c:147` frame waveform loop | drive-waveform sequencer: 16-char LUT + pause bitmask + nibble-double | none; T4 p=1.0 | LUT/sequencing control; P9/P3 inapplicable | MIT; CH32V003 RISC-V |
| R23 | T4 | epaper `user_main.c:132` timer100ms FSM | chunked 1-bit two-plane streaming fill 200B/tick | none; T4 p=1.0 | control-flow/state-machine byte fill, no DSP math | MIT; ESP8266 xtensa |
| R24 | T4 | cnsky `csgp4_simple.cginc:1438-1510` sgp4init_simple | J2 short-period corr + orient vecs + r/v output, SGPF trig/poly | none; T4 p=0.91 | sin/cos/atan2/sqrt orbit math; no trig/poly kernels | **UNCLEAR Vallado license**, do not lift; GPU compute/geometry |
| R25 | T4 | cnsky `:1281-1310` dpper periodics | sin/cos series + secular polys | none; T4 p=0.87 | trig series; no FIR/biquad/cdet structure | **UNCLEAR Vallado license**; GPU shader |
| R26 | T4 | cnsky `QuadradicBezier.cginc:22-50` ResolveBezierGeometry | quadratic-bezier ribbon hull via cross/normalize/2D-cross | none; T4 p=0.99 | vector geometry; no catalog overlap | MIT; GPU geometry shader |
| R27 | T4 | stb_image_js `:2001-2044` build_huffman | JPEG Huffman table build (sizes/codes/maxcode/fast LUT) | none; T4 p=0.85 sel agree | entropy/table logic, zero arith-DSP overlap | dual MIT/Unlicense, repo MIT |
| R28 | T4 | lamenet `lamenet.c:45-91` TXF/MakeLE32 | deadline busy-wait sched + LE32 pcap pack + send + pop | none; T4 p=1.0 (pattern_reuse=true p=0.55 nr) | wall-clock spin + syscalls + byte pack; shifts not DSP | MIT; x86-64 Linux + MIPS OpenWRT |
| R29 | T4 | lamenet `:136-151` watcher | periodic random all-stop outage | none; T4 p=1.0 | timing/outage control thread, no signal arith | MIT |
| R30 | T4 | midpoint `:21+33` stripes+checker | usize div/mod test patterns | none; T4 p=0.97 sel | NONE WORTH PROVING; test scaffolding, not DSP | MIT |
| R31 | T4 | midpoint `2016/main.rs:97` midpoint stepping | int recurrence y/err updates | none; T4 p=0.87 sel | integer exact recurrence unproved; P5 telescoping not a fit | MIT |
| R32 | T4 nr | stb_image_js `:2208-2261` jpeg_decode_block | Huffman decode + dequant MAC into zigzag block | none; T4 p=0.58 nr agree-tier | bitstream parsing; only isolated dequant MAC reusable-adjacent (see R02) | dual MIT/Unlicense, repo MIT |
| R33 | T4 | epaper `squeepaper.c:193` SPITransfer (+3 copies) | MSB-first 8-bit soft-SPI bit-bang GPIO | none; T4 p=1.0 | bit-serial GPIO protocol, no arith kernel | MIT; AVR/ESP8266/ESP32/CH32V003 |
| R34 | T4 | lamenet `:93-112` HandleSend | sched-delay queue insert | none; T4 p=0.95 | stochastic delay + malloc/list + gettimeofday, no DSP arith | MIT |
| R35 | T4 | lamenet `:114-130` rxfn1/rxfn2 | Bernoulli drop + uniform jitter | none; T4 p=1.0 (pattern_reuse=true p=0.54 nr) | rand()%N stochastic control flow; trivial int compares only | MIT |
| R36 | T4 NO-KERNEL | astro-image-gen `image.png.ts:4-47` | PNG gen fully API-delegated: puppeteer screenshot on headless Chromium | none; gap p=1.0 | NO LOCAL KERNEL; raster+PNG inside Chromium; nothing to backport | **UNCLEAR/UNLICENSED**, no LICENSE/pkg field; treat proprietary, do not copy |

## Escalation

- **Catalog gaps worth new proofs (recurring shapes)**: fixed-point int32 MAC/dot+shift+clamp family (stb luma R05, YCbCr R08, resample R06, mandelbrot P5-window R07); elementwise vector-mul loop lifting P9/P3 (stb dequant R02); int32 small-vec sum-of-squares+argmin (epaper depalette R19); AAN IDCT butterfly fixed-point (stb R18, needs P5 windows); scalar lerp+pack/cast chain (midpoint R01/R03).
- **Out-of-scope for dsp_core (do not escalate)**: entropy/bitstream (R27/R32), CRC/GF(2) (R21), GPIO/SPI/state-machine/byte-pack (R20/R22/R23/R28/R29/R33/R34/R35), GPU trig/orbit/geometry/noise (R09/R15-R17/R24-R26), raster integer recurrences (R12/R13/R31), test scaffolding (R30), API-delegated no-kernel (R36).
- **License blocks**: cnsky SGP4 R15/R24/R25 UNCLEAR-Vallado (never lift); astro R36 unlicensed (never copy); epaper R21 crc7 upstream unverified. All other shards MIT/dual-MIT-Unlicense clean, no CONTRIBUTING/CLA/AI-policy in any shard.
- **Recommendation**: no backports from this batch; strongest prove-locally seeds are R01 (lerp), R02 (dequant loop), R05+R08 (fixed-point dots) if dsp_core extends to image-codec integer kernels.

## Unresolved

- Tier ambiguities: midpoint K2 T3 .51 vs T2 .39; K4 T3 .46 vs T4 .43 near-tie (gap-leaning); K5 T4 .64 vs T3 .34; stb k1/k2/k8 decide-T2 vs match-none conflicts (kept T4/T3/T3 per match); stb k3/k6 decide-T3 vs match-none (kept T3 structural); lamenet pattern_reuse coin-flips rxfn p=0.54 / TXF p=0.55 nr with unanimous T4 tiers.
- Unscored paths: midpoint save_as_ppm (pure I/O); stb SSE2/NEON variants (inactive for shipped wasm32 build); epaper esp8266/esp82xx + ch32/ch32fun submodules empty (content+licenses unverified) + no dithering kernel exists (depalette has no error diffusion); cnsky tle2image/csv2image (csgp4/ submodule empty) + h264funserver (h264fun/ empty) + flexcrt/BitsSelect (judged obvious T4, unscored) + cnsky-basis stale duplicate; astro scaffold fully inspected, nothing else; lamenet librawp socket-only, no DSP.
- **Incident**: midpoint shard cleanup `rm -rf /tmp/jev_proof_match` deleted siblings' shared match traces; midpoint live calls used --out after. Verified: per-shard traces under /tmp/rattle_dsp_scout/<shard>/dsp_core/ are intact — no recorded evidence lost.
