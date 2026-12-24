# Wave 4 scout results (read-only, Jev/typesafe)

Shards: all 6 scored (`cmuratori/computer_enhance`, `cmuratori/meow_hash`,
`bisqwit/TinyDeflate`, `bisqwit/tokumaru`, `raysan5/rpng`, `raysan5/rres`).
Clones: `/tmp/rattle_dsp_scout/wave4/`. Traces: `/tmp/rattle_dsp_scout/<shard>/`.

43/43 Tier 4 Gap, ZERO Tier 1/2/3, ZERO matched proofs (match none p 0.88-1.00,
reusable 0.04-0.09 except CE-k1 0.20). Integer/codec/crypto/parser wave — no
float-DSP overlap with dsp_core.

## Ranked candidates (easiest -> hardest, all T4)

| Rank | Repo / location | DSP op | Match / Jev | Gap | License flag |
|---:|---|---|---|---|---|
| R01 | rpng `src/rpng.h:610` paeth_predictor | int p=a+b-c + 3x abs + argmin, loop-free | none p1.00, T4 p0.80 | add32/sub32 cover sub-step only; prove no-overflow+select | zlib |
| R02 | TinyDeflate `gunzip.hh:403-413` lbase/dbase/dbits/lbits | deflate int table arith | none p1.0, T4 p0.96 | trivial int proofs; add32/sub32 ranked p0.0 | Zlib header+README, no LICENSE file |
| R03 | rpng `:2224` compute_crc32 | table IEEE CRC32 u32 loop | none p1.00, T4 p1.00 | no CRC/GF(2) entry; prove table-vs-poly-division | zlib |
| R04 | rres `src/rres.h:1005` rresComputeCRC32 | same CRC32 loop, -O3 | none p1.0, T4 p1.0 | dedupe: one CRC proof covers R03+R04 | MIT |
| R05 | rpng `:2929` sdefl_adler32 (+batched sinfl_adler32) | Adler-32 mod-65521, 8x unrolled | none p1.00, T4 p0.95 | add32 covers adds only, not mod/NMAX structure | MIT-or-Unlicense, zlib-compatible |
| R06 | rpng `:1557` unindex_image_data (+PLTE/tRNS) | indexed->RGBA palette gather | none p1.00, T4 p1.00 | gather/index-bounds absent from catalog | zlib |
| R07 | TinyDeflate `:121-139` RandomAccessBitArrayBase::Get | unaligned bitfield extract u64 | none p1.0, T4 p0.98 | P3 bitmask-elision thematically near only | Zlib |
| R08 | tokumaru `tokumaru.cc:49-61` ExtractColor/IdenticalRows | 2bpp planar extract + row compare | none p1.0, T4 p1.0 | no bit-unpack proof | Zlib (README+header, no LICENSE file) |
| R09 | rres `qoi.h:426` qoi_encode | QOI delta encode + 64-entry hash | none p1.0, T4 p0.96 | float cmul/fir = no overlap | MIT vendored (Szablewski) |
| R10 | rres `qoi.h:561` qoi_decode | QOI opcode-dispatch decode | none p0.99, T4 p0.70 nr | branchy byte codec; soft ambiguity | MIT vendored |
| R11 | TinyDeflate `:654-687` DeflateBitCache::GetBits | LSB-first varlen bitstream reader | none p1.0, T4 p1.0 | new bitstream-reader proof; P3 closest | Zlib |
| R12 | tokumaru `:200-221` CompressTiles/PutBits | MSB-first bitstream writer | none p1.0, T4 p1.0 | no bit-packing proof; P3 is bounds-check not bitstream | Zlib |
| R13 | rpng `:3206` sinfl_decode + bit-reader | 64-bit bitbuf + 2-level Huffman decode | none p1.00, T4 p0.99 | bitbuf invariant + table/code correspondence | MIT-or-Unlicense |
| R14 | TinyDeflate `:689-718` HuffRead | canonical Huffman symbol decode | none p1.0, T4 p1.0 | no dsp_core codec kernels | Zlib |
| R15 | tokumaru `:223-256` GetBit/Get2Bits + followup | MSB-first reader + 2-bit pivot VLC | none p1.0, T4 p0.99 | no VLC-decode counterpart | Zlib |
| R16 | rpng `:2048` filter-select + apply `:2103-2122` | per-scanline 5-filter SAD + argmin | none p1.00, T4 p0.92 | magsq/mag are f32 energy not u8 SAD | zlib |
| R17 | rpng `:2170-2198` unfilter loop | PNG unfilter 4 modes per pixel | none p0.99, T4 p0.86 | u8 wrap semantics + bounds; P3 future only | zlib |
| R18 | TinyDeflate `:313-361` CreateHuffmanTree | length counting + offset sort | none p1.0, T4 p1.0 | new sort/counting-table proof | Zlib |
| R19 | tokumaru `:257-275` tile/row loop | RLE row-repeat + adaptive VLC + repack | none p1.0, T4 p0.99 | control+table-lookup, not arithmetic | Zlib |
| R20 | TinyDeflate `:1171-1275` outputcopy | LZ77 overlapping copy + 32KB ring | none p1.0, T4 p0.99 | P2 ring-reflection nearest pattern, no kernel | Zlib |
| R21 | rpng `:3345` sinfl LZ match copy | overlapping LZ copy, SSE2/NEON/u64/RLE/byte paths | none p1.00, T4 p1.00 | per-path overlap-safety + dispatch; P8/P10 N/A | MIT-or-Unlicense |
| R22 | rres `lz4.c:1823` LZ4_decompress_generic | LZ4 block decode + wild copies | none p1.0, T4 p0.99 | goto-heavy; P9 inapplicable (match overlap) | BSD-2-Clause vendored (Collet); root MIT |
| R23 | rpng `:2826` sdefl_fnd | LZ77 hash-chain match finder | none p1.00, T4 p1.00 | hash-bucket invariant + longest-match argmax | MIT-or-Unlicense |
| R24 | TinyDeflate `:1059-1084` Gunzip main loop | inflate: literal + len/dist + LZ77 dispatch | none p1.0, T4 p1.0 | whole-loop inflate proof | Zlib |
| R25 | rres `:905-926` CDIR entry loop | packed entry parse, strided walk | none p0.99, T4 p1.0 | pointer-chasing parser | MIT |
| R26 | rres `:1069` rresLoadResourceChunkData | CRC-gated chunk split + memcpy dispatch | none p1.0, T4 p0.99 | validation+memcpy, no arith kernel | MIT |
| R27 | tokumaru `:70-140` CompressWholeBlock | histogram + followup sort/encode + tile loop | none p1.0, T4 p1.0 | no P1-P10 fit (P5 is fixed-point not counting) | Zlib |
| R28 | tokumaru `:142-198` block splitting + dijkstra.hh | OpenMP bit-cost matrix + shortest-path split | none p1.0, T4 p0.99 | P9 is data-parallelism not task/DAG search | Zlib |
| R29-35 | meow_hash `meow_hash_x64_aesni.h` MIX/SHUFFLE/injest/mixdown/absorb/seed | AES-NI+SSE2 u64x2 mix, finalization, tail injest, lane cascade, 256B absorb, seed expand | none p1.00, T4 p0.97-0.99 | no AES-round/integer-SIMD proof; P3 covers masking idea only | zlib, no copyleft |
| R36 | rres `aes.c:538` AES_CTR_xcrypt_buffer | AES-256-CTR keystream xor loop | none p1.0, T4 p0.99 | cipher rounds, zero DSP overlap | **UNCLEAR-FOR-FILE** (tiny-AES-c, no header); root MIT |
| R37-41 EXCLUDED | computer_enhance sum loops / haversine / Horner / AVX2 Horner / transpose | u32 reduction, f64 haversine+minimax, 4-wide FMA, AoS->SoA+predicated loop | T4 p0.58-0.98 (2 needs_review) | no transcendental/poly-eval proof exists | **PROPRIETARY Computer Enhance License, AI-training PROHIBITED — NO backport/quote/reuse at all** |
| R42 OOS | tokumaru `decompress.s:350-388` | 6502 asm VLC decode + planar pack | none p1.0, T4 p0.99 | 6502 NOT Rattle-executable (P10 is x86) | Zlib; 'Copyright presumably Tokumaru?' hedge |
| R43 NOOP | tokumaru `graphics.cc:180-198` GetTileByte | constexpr bitmap packer | none p1.0, T4 p1.0 | compile-time only | Zlib |

## Escalation (gap families)

- **A integer/checksum (cheapest, recommend FIRST)**: R03+R04 CRC32 (one shared GF(2)-table proof covers both), R05 Adler-32, R01 Paeth, R02 deflate int tables.
- **B bitstream/entropy (largest, 9 kernels)**: R07 R08 R11-R15 R18. Needs bit-reader/writer invariants, Huffman/VLC correspondence, counting-sort build. R11/R12/R13 MSB-vs-LSB share proof shape.
- **C LZ/dictionary copy**: R20 R21 R22 R23 + R24 inflate loop (composes B+C). Needs overlap-safe copy, ring-window, hash-bucket invariant, longest-match argmax. R21 needs 4 per-path proofs.
- **D AES/cipher (8 kernels, SIMD-gated)**: R29-R36. Needs aesdec-round + u64-add + xor primitive first, then compositions; R36 scalar AES-CTR separate + unclear license.
- **E transcendental/poly-eval (EXCLUDED, informational)**: R38-R41 need nonexistent Horner/FMA/predicated-SIMD proofs; proprietary + AI-prohibited — do not touch.
- **F parsers/buffer glue (prove-last)**: R25 R26 R34 R35 + R27 R28 + R16 R17 R19 R09 R10. Control-heavy, low Rattle relevance; several dsp_hot-soft.

## Licenses

- computer_enhance **PROPRIETARY** (Molly Rocket, All Rights Reserved, no redistribution, AI-training explicitly prohibited) — shard excluded from any reuse.
- meow_hash zlib clean; TinyDeflate Zlib (header+README only, no LICENSE file); tokumaru Zlib (README+headers, no LICENSE file; 6502 asm provenance hedge).
- rpng zlib root + MIT-or-Unlicense sdefl/sinfl + CC0 benchmark images, clean.
- rres MIT root + BSD-2 LZ4 + MIT QOI + Monocypher BSD-2/CC0; **aes.c/aes.h no header = unclear-for-file**; example art CC BY-NC (assets only, not code).

## Unresolved

- computer_enhance k4/k5 needs_review — moot, shard excluded by license.
- rres qoi_decode T4 p0.70 (T3 0.2/T2 0.1); rpng all-9 soft ambiguity (noul 0.59-0.75); TinyDeflate dsp_hot-soft (0.29-0.71). None change Tier-4 verdicts.
- Unscored: rres DecompressData/ComputeMD5 (external raylib), RLE/LZMA2 + 15 named ciphers (enum-only), Monocypher (budget); tokumaru demo/main.s (hot path covered by k8).
