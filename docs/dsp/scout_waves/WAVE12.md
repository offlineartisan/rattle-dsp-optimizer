# Wave 12 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`cnlohr/charlesvideotools`, `cnlohr/cilbox`, `cnlohr/androidusbtest`,
`cnlohr/esp32-apll-test`, `cnlohr/ch570_inram_advertiser`, `cnlohr/ch570funprog`).
Clones: `/tmp/rattle_dsp_scout/wave12/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

15 ranked: 1x T3, 14x T4. Zero Tier 1/2 drop-in. Zero exit-1 errors.

## Ranked candidates (easiest -> hardest)

| Rank | Tier | Repo / location | DSP op | Match / Jev | Glue or gap | License flag |
|---:|---|---|---|---|---|---|
| 1 | T3 | charlesvideotools `timemix/timemixlapse.c:162-197` got_video_frame | temporal boxcar avg over speedup_ratio RGB24 frames + rounded int divide | none p=0.99; decide T2 p=0.45 nr (T3 .35, T4 .18) — kept T3 conservative | pixel-loop tiling + u8->u32 widening; gaps: runtime argv divisor (P3 bound + div0 exclusion), rounding-mode vs div32, overflow bound 255*ratio, frame reset | **MIXED/UNCLEAR**: timemix files unheaded, no root LICENSE; vendored XOSD **LGPL-2.1+**; do not lift w/o clearance |
| 2 | T4 nr | cilbox `TestCilboxable.cs:1259` MatrixMultiplyWork | dense MxM 20x20 f32, C# net8.0 | AMBIGUOUS fir_mac32 p=0.53 vs none p=0.45, reus 0.18; T4 p=0.68 nr | inner k-loop real dot-MAC but row-times-STRIDED-column + buffer rotation; transpose/gather glue + new proof | MIT; test-harness perf workload only, not shipped DSP |
| 3 | T4 | cilbox `:1196` RunDiscreteFourier | naive O(N^2) DFT, MathF.Sin/Cos per-element twiddles | none p=0.93; T4 p=1.0 sel | no DFT/FFT/trig kernel; twiddles synthesized per element, not cmul_dot; full new proof | MIT; perf workload only |
| 4 | T4 | androidusbtest `test.c:367` HSVtoHEX | HSV->RGB piecewise-linear f32 + fmod wrap + scale | none; T4 p=1.0 | no MAC/filter/cmul/div structure; P4-style finiteness only if reused | no root LICENSE; header-only MIT/x11-or-NewBSD, permissive |
| 5 | T4 | androidusbtest `test.c:165` LED fill loop | per-frame 20x RGBA fill + time-fade + byte pack | none; T4 p=1.0 | graphics/LED packing loop, no DSP kernel structure | same header-only MIT |
| 6 | T4 nr | ch570_inram_advertiser `isler.h:264` RFEND_TXTune | 3-point RF cal + TXCTUNE_CO linear interp (dCO*k)/N, nibble-packed | none p=1.00; T4 p=0.86 | bespoke one-shot cal over MMIO; sub-expression (dCO*k)/N could revisit mul32/div32 at stricter pass | **UNCLEAR/UNLICENSED** — zero license text; CH570 RISC-V only |
| 7 | T4 | ch570funprog `uart_cdc.c:44-52` uart_config | UART baud divisor ((10*CLK/8/baud)+5)/10, u32 | none; T4 p=0.93, is_dsp=false | single config-time divisor, not a div32-reuse kernel | MIT root; CH570 RISC-V only |
| 8 | T4 nr | ch570_inram_advertiser `isler.h:389` Advertise | BLE adv packet craft + TMR TX timing | none p=1.00; T4 p=1.00 | control/packet-assembly over radio MMIO, no DSP arithmetic | UNCLEAR; CH570 only |
| 9 | T4 | esp32-apll-test `aplltest.c:419` tick loop + ISR `:85-88` | throughput bytes/s + 8x8 I2S RX reg cycling | none; T4 p=1.0 | FreeRTOS/ISR/HW-counter harness; trivial mul-by-const, not a proof target | header-only MIT-x11/NewBSD; ESP32 Xtensa only |
| 10 | T4 | ch570_inram_advertiser `broadcaster.c:35-87` SysTick pacing | advance=60MHz/3.0 + wraparound-tolerant i32 deadline spin | none (div32 0.01); T4 p=1.0 | scalar init-time div + timer spin, wrong precision/semantics for div32 | UNCLEAR; CH570 only |
| 11 | T4 | esp32-apll-test `aplltest.c:107` APLL SDM programming | sdm0/1/2/o_div via REGI2C+RTC_CNTL, EFUSE check, poll loop | none; T4 p=1.0 | MMIO/RTC/REGI2C/EFUSE/ROM-delay unmodelled; div32/mul32 cover only comment formula, not emitted code | header-only MIT-x11/NewBSD; ESP32 bare-metal ONLY |
| 12 | T4 | ch570_inram_advertiser `isler.h:243` RFEND_TXCTune | channel_map lookup + TXTUNE_CTRL packing + poll/timeout + mask extract | none; T4 p=1.0 | MMIO control/poll, P3-adjacent bitmasking, no numeric kernel | UNCLEAR; CH570 only |
| 13 | T4 | ch570funprog `bitbang_rvswdio_ch57x.h:362-388` MCFReadReg32 | bit-serial 32x shift-accumulate + XOR parity, u32 int-only | none; T4 p=1.0, is_dsp=false | protocol bit-bang + GPIO timing, no P1-P10 pattern | MIT root; CH570 only, zero float ops in shard |
| 14 | T4 | ch570funprog `uart_cdc.c:146-171` uart_process_tx | USB->UART ring-buffer FIFO drain + 4B-align wrap | none; T4 p=1.0, is_dsp=false | data movement only; P9 N/A (single-threaded ISR-gated); skip | MIT root; CH570 only |
| 15 | T4 hardest | ch570_inram_advertiser `isler.h:441` Frame_RX | RX radio config sequence (1M/2M, filter clamp, addr/CRC, mode entry) | none; T4 p=1.0 | pure register-config; author notes RX path does not fully work | UNCLEAR; CH570 only |

## Escalation

- **Catalog gaps worth new proofs**: (a) DFT/FFT + per-element trig-synthesis twiddle MAC (cilbox :1196) and strided/transposed real-matmul dot-MAC (cilbox :1259, fir_mac32-adjacent); (b) rounded-integer-divide normalize (acc+r/2)/r with runtime divisor + overflow bound (timemix) as P3/runtime-bound-div candidate; (c) linear-interp (dCO*k)/N nibble packing (RFEND_TXTune) IF sub-expression pass confirms reuse.
- **Explicit non-targets**: all MMIO/control/poll/packet-config sequences (APLL SDM, TXCTune, Advertise, Frame_RX), bit-bang/parity, FIFO byte-copy, HSV/LED graphics packing, ISR/throughput harness — no MAC/filter/transform structure, prove-locally-or-skip.
- Only rank 1 (timemix T3) is a near-term rattle_opt candidate — but license-blocked (see below).

## Licenses

- charlesvideotools **MIXED/UNCLEAR** — timemix files unheaded + vendored **LGPL-2.1+** XOSD + no root LICENSE; needs clearance before any lift.
- ch570_inram_advertiser **UNCLEAR/UNLICENSED** — zero license text; treat as unlicensed for backport.
- cilbox MIT (multi-attribution: cnlohr + Jb Evain opcodes + Novell Cecil-derived + Merlin MSDF MIT) + unexplained binary blobs (msdfgen.exe, genall.exe via wine) — non-license flag.
- androidusbtest + esp32-apll-test: permissive header-only MIT-x11/NewBSD, no root file, no copyleft.
- ch570funprog: clean MIT root.
- No CONTRIBUTING/CLA/DCO/AI-policy/CoC in any shard; cilbox README invites bug PRs.

## Unresolved

- Rank-1 tier ambiguity: match none p=0.99 vs decide T2 p=0.45 nr (T3 .35); kept T3 conservative — reviewer call on T2 vs T3.
- Matmul ambiguity (cilbox :1259): fir_mac32 p=0.53 vs none p=0.45 + T4 p=0.68 nr — strided access + rotation block drop-in; T4 recorded, fir_mac composition conceivable with transpose glue + new proof.
- ch570_inram_advertiser K1/K3 reusable-noul nr (p=0.39/0.23, value=false) despite match none p=1.00 — stricter sub-expression pass could revisit (dCO*k)/N loop.
- Unscored bodies: ch570funprog ch32fun submodule empty; androidusbtest rawdrawandroid submodule empty; charlesvideotools RGB24->YUV420P delegated to libswscale sws_scale (no local snippet).
