# `dsp_core`: proofs that libraries share

[`proofs/dsp_core`](../../proofs/dsp_core/) (part of the standalone [`proofs/`](../../proofs/README.md) Bazel module `rattle_dsp_proofs`) is a proved Rattle crate that DSP libraries — in external forks under `~/code/rattle-scratchpad/<FORK>/rattle_opt/` — depend on instead of reproving the same facts. It holds two kinds of thing:

- **Kernels with contracts.** Rattle functions such as `cmul_fma_f32x8`, each with an exact IEEE-754 contract (0 ULP) that names the operation order it performs. A caller's proof cites `known.<call>.ensures` and is done.
- **Specs and lemmas.** AnTT definitions (`lane_f32`, `cmul32`, …) and lemmas (canonicalization, SIMD lane extraction, the ℤ → ℚ embedding) that a crate imports into its own specs and proofs.

Before `dsp_core`, no library's proofs depended on another's: the same 8 canonicalization lemmas were copied into 20 libraries, and the lane definitions into 13.

## What's in it

| Module | Contents |
|---|---|
| `src/lib.rt` (Rattle) | Scalar binary32/64: `add32/64`, `sub32/64`, `mul32/64`, `div32/64`, `neg32/64`, `cmul32/64`, `conj_cmul32/64`, `fir_mac32/64`. SIMD complex (non-FMA): `cmul_f32x8`, `cmul_f32x4`, `cmul_f64x4`, `conj_cmul_f32x8`, `conj_cmul_f32x4`, `conj_cmul_f64x4`. SIMD complex (FMA): `cmul_fma_f32x8`, `cmul_fma_f32x4`, `cmul_fma_f64x4`, `cmul_dot_fma_f32x8`, `cmul_dot_fma_f32x4`, `cmul_fnmadd_f32x8`, `cmul_fnmadd_f32x4`, `cmul_fnmadd_f64x4`, `conj_cmul_fma_f32x8`, `conj_cmul_fma_f32x4`, `conj_cmul_fma_f64x4`, `magsq_fma_f32x8`, `mag_fma_f32x8`. SIMD FIR (non-FMA): `fir_mac_f32x8`, `fir_mac_f64x4`. Biquad steps: `biquad_df1_step32/64`, `biquad_df2_step32/64`, `biquad_df2t_step32/64`, `biquad_df2t_ma_step32/64`, `biquad_df1_f32x8`, `biquad_df1_f64x4`, `biquad_df2_f32x8`, `biquad_df2_f64x4`, `biquad_df2t_f32x8`, `biquad_df2t_f64x4`, `biquad_df2t_ma_f32x8`, `biquad_df2t_ma_f64x4`. All `#[inline(always)]`. |
| `Rattle.dsp_core.specs` | Lanes: `lane_f32`, `clane_f32`, `lane_f64`, `clane_f64`, `lane_z`. Complex: `cmul32/64`, `conj_cmul32/64`, `cmul_fma32/64`, `cmul_dot_fma32`, `cmul_fnmadd32/64`, `conj_cmul_fma32/64`, `magsq_fma32`, `mag_fma32`, and ℚ forms `cmul_q_re/im`, `conj_mul_q_re/im`, `magsq_q`. Biquad: `biquad_df1_32/64`, `biquad_df2_32/64`, `biquad_df2t_32/64`, `biquad_df2t_ma32/64`, `biquad_df1_q`, `biquad_jury_p1`, `biquad_jury_pm1`, `biquad_lyapunov_det`. |
| `…specs.Lemmas.Canon` | `add/sub/mul/div-canon-l/r`, `add/sub-neg-canon-l`, `fma-canon-a`, `fma-canon-c`, `fma-neg-canon-c`, `sqrt-canon`, `canon-idem`, `canon-neg`, `rounded-canon`, and the rule set `canon` holding all of them. Format-generic, so they serve binary32 and binary64. |
| `…specs.Lemmas.SimdLanes` | Lane `l` of a binary32 SIMD result: `simd_f32_op`, `simd_mul`, `simd_mul_cc/cr/rc`, `simd_add_cc/rc/cr`, `simd_sub_cc/rc/cr`, `simd_div`, `simd_div_cc/cr/rc`, `simd_neg`, `simd_abs`, `simd_cmp`, `simd_lt`, `simd_le`, `simd_mask_bin`, `simd_select`, `simd_cast`, `simd_fma`, `simd_sqrt`; integer lanes `simd_z_op`, `simd_z_map`; `get_or-map-lt`, `get_or_replicate`, `splat_lane_eq`. |
| `…specs.Lemmas.SimdLanes64` | The binary64 forms: `simd_op64`, `simd_mul64`, `simd_mul64_cc/cr/rc`, `simd_add64_cc/rc/cr`, `simd_sub64_cc/rc/cr`, `simd_div64`, `simd_div64_cc/cr/rc`, `simd_neg64`, `simd_abs64`, `simd_cmp64`, `simd_lt64`, `simd_le64`, `simd_select64`, `simd_cast64`, `simd_fma64`, `simd_sqrt64`. |
| `…specs.Lemmas.ComplexLanes` | One lane of a SIMD complex multiply equals the scalar spec, for any width: `cmul_simd_lane`, `cmul64_simd_lane`, `conj_cmul_simd_lane`, `conj_cmul64_simd_lane`, `cmul_fma_lane`, `cmul_fma64_lane`, `cmul_dot_fma_lane`, `cmul_fnmadd_lane`, `cmul_fnmadd64_lane`, `conj_cmul_fma_lane`, `conj_cmul_fma64_lane`. |
| `…specs.Lemmas.ComplexAlgebra` | ℚ facts: `|ab|² = |a|²|b|²`, commutativity and associativity of the complex product, Hermitian symmetry, `|ka|² = k²|a|²`. |
| `…specs.Lemmas.BiquadAlgebra` | ℚ Jury/Lyapunov stability & steady-state identities: `biquad_jury_product_q`, `biquad_jury_sum_q`, `biquad_jury_diff_q`, `biquad_lyapunov_det_factor_q`, `biquad_df1_dc_residual_q`, `biquad_df1_nyq_residual_q`. |
| `…specs.Lemmas.BiquadLanes` | Lane extraction lemmas for SIMD biquads: `biquad_df1_f32_lane`, `biquad_df1_f64_lane`, `biquad_df2_f32_lane`, `biquad_df2_f64_lane`, `biquad_df2t_f32_lane`, `biquad_df2t_f64_lane`, `biquad_df2t_ma_f32_lane`, `biquad_df2t_ma_f64_lane`. |
| `…specs.Lemmas.ZRing` | The faithful embedding `to_rat : ℤ → ℚ` with `to_rat_inj`, `to_rat_add/sub/mul/neg/pos/negsuc` and the rule set `z_to_rat` (Pattern 2 of [PROOF_PATTERNS.md](PROOF_PATTERNS.md)). |

`bazel build //dsp_core:all` and `bazel test //dsp_core/...` pass with 0 axioms. Six planted bugs (a swapped operand in the FMA multiply, `sub` turned to `add` in `cmul32` and in `sub64`, a wrong FMA operand in `magsq`, a wrong product in `cmul_f32x8`, swapped operands in `div32`) were each refused by the build.

## Using it from an external fork or crate

1. In `<FORK>/rattle_opt/MODULE.bazel`, declare `bazel_dep(name = "rattle_dsp_proofs")` pointing at `$RATTLE_DSP/proofs` (see [`proofs/README.md`](../../proofs/README.md) and [`skills/rattlecage/FFI.md`](../../skills/rattlecage/FFI.md)).
2. Add the dependency in `BUILD.bazel`: `deps = ["@rattle_dsp_proofs//dsp_core", "@rattle//library/std"]`.
3. Call the kernels from Rattle: `use dsp_core::{add32, cmul_fma_f32x8};`. To keep a kernel in your own crate's API, write `pub use dsp_core::cmul_f32x8;`.
4. In `specs/Lib.antt`, re-export instead of redefining: `pub from Rattle.dsp_core.specs use clane_f32, cmul32, lane_f32`. Then `specs.cmul32` in your contracts is the same function as in the kernel's, and the kernel's `ensures` closes your goal with no unfolding.
5. In proofs, import lemmas: `from Rattle.dsp_core.specs.Lemmas.Canon use canon` and put `canon` in `default_tactic`; import lane lemmas from `SimdLanes`, `SimdLanes64` or `ComplexLanes` by name.
6. Include `"$RATTLE_DSP/proofs/dsp_core/"` in your zero-axiom grep and `@rattle_dsp_proofs//dsp_core:dsp_core_test` in your `bazel test` line, so your verdict covers everything it relies on.

`from` lines must stand above every declaration of a file, so put the re-export with the other imports.

## Rule for new work

Before proving a lemma or writing a small kernel, look in `dsp_core`; for a hot kernel, `python3 docs/dsp/tools/jev_proof_match.py match <file>` shortlists the entry to try (see [JEV_PROOF_MATCH.md](JEV_PROOF_MATCH.md)). After adding or changing a `dsp_core` kernel, run `python3 docs/dsp/tools/jev_proof_match.py pilot` to check the matcher still picks the known answers. When something you need already exists in another library, move it into `dsp_core` and make both libraries import it, rather than copying it a second time — **except from copyleft repos**: `dsp_core` is MIT, so never copy or lightly refactor code, specs, constants, or test vectors from GPL/LGPL/AGPL/MPL forks into `dsp_core` (follow the cleanroom gate in [LICENSING.md](LICENSING.md) and [`rattlecage-copyleft`](../../skills/rattlecage-copyleft/SKILL.md)). Each operation order is a separate entry: `cmul32`, `cmul_fma32` and `cmul_dot_fma32` compute the same ℚ value but round differently, and a bit-exact contract names exactly one.

What stays per library: loop invariants, termination measures, buffer-length facts, and contracts over the library's own data layout. Proof reuse also says nothing about speed; that is still measured against the _shipped_ build per the flow skill.

## Migrated so far

All 26 finished DSP-flow libraries depend on `dsp_core`. Together they dropped 2,931 lines of copied specs, lemmas, kernels and proofs and added 462 lines of imports. The duplicate scan finds no copy of anything `dsp_core` provides left in any of them. Every library's `./dsp_flow/<slug>/check` passed after its migration (proofs and tests with 0 axioms over the library and `dsp_core`, pure-Rust tests, every `<SLUG>_RATTLE` selector, parity), and `bazel test` over all 26 plus `//dsp_core/...` passes together.

Where a migration changed Rattle source, the library's `.so` disassembly was compared before and after, and was identical every time: the kernels are `#[inline(always)]`, so moving them changes where they are proved, not the code that runs. Elsewhere only specs and proofs changed.

| Library | Lines (+/−) | Disassembly | Library | Lines (+/−) | Disassembly |
|---|---|---|---|---|---|
| volk | +15 / −256 | identical | csdr | +21 / −65 | identical |
| kissfft | +35 / −436 | identical | futuredsp | +21 / −73 | identical |
| sonora | +27 / −374 | identical | pocketsdr | +30 / −77 | identical |
| cmsis_dsp | +30 / −203 | identical | scopehal_filters | +21 / −56 | identical |
| libpower | +10 / −170 | proofs only | savgol_filter | +15 / −58 | identical |
| speexdsp | +22 / −138 | identical | uf_ahrs | +15 / −48 | identical |
| arrus_das | +30 / −124 | identical | obspy_signal | +15 / −48 | identical |
| osclet | +55 / −124 | identical | silent_ear | +11 / −52 | proofs only |
| rubato | +23 / −109 | identical | radar_toolkit | +8 / −49 | proofs only |
| libfixkalman | +2 / −85 | proofs only | vqf | +11 / −37 | proofs only |
| fluxkit | +5 / −85 | proofs only | wavelib | +10 / −33 | proofs only |
| fusion_ahrs | +5 / −85 | proofs only | tinympc | +9 / −31 | proofs only |
| liquid_dsp | +5 / −85 | proofs only | pcodec | +11 / −30 | proofs only |

Besides lemma files, some libraries now reuse `dsp_core` theorems under their old names: rubato's FFT norm theorem and arrus_das's demodulation norm theorem are both `cmul_norm_multiplicative_q`, and arrus_das's `demod_f32x8` now calls `cmul_f32x8`.

## What to move next

[`tools/dup_scan.py`](tools/dup_scan.py) groups every AnTT declaration across `proofs/dsp_core/` and any external fork `--extra <FORK>/rattle_opt` directories you pass, flagging duplicates of `dsp_core` and repeated declarations across libraries. Run `python3 docs/dsp/tools/dup_scan.py --min 2 --extra ~/code/rattle-scratchpad/<FORK>/rattle_opt`.

`dsp_core` v1.2 added what the migrating agents found missing most often: scalar binary64 helpers, `div32`, the `div` and `fma-canon-a` canonicalization lemmas, `simd_mul_rc`, and the binary64 lane lemmas. No library uses these yet; the local copies they replace (`add64` alone appears in about 16 libraries) can move in a second pass. Those local copies have no `ensures`, so switching to `dsp_core`'s gives their callers more facts, not fewer.

Candidates that need one agreed statement before libraries can share them, from the agents' reports:

| Candidate | Libraries |
|---|---|
| Non-FMA power `re² + im²` | sonora, speexdsp |
| Quaternion specs and theorems (Hamilton's four-square identity, associativity, conjugates) | fusion_ahrs, uf_ahrs, vqf |
| Float constants and helpers `fzero`, `fhalf`, `fone`, `ftwo`, `at`, `raw_at`, `canon3`, `finite_to_not_nan` | fluxkit, fusion_ahrs, libpower, sonora |
| `Vec2Q/Z`, `Vec3Q/Z`, `dot2_q/z` | fluxkit, fusion_ahrs, libpower |
| Pair-based complex `CpxQ`/`CpxZ` and their theorems | liquid_dsp, sonora |
| Small ℚ constants `q2`, `q3`, `q4`, `q10`, `qhalf` | brainflow, cmsis_dsp, qdft, rubato, savgol_filter, wavelib, libpower, sonora |
| Bounds-elimination `all_lt`, `fetch_pos` and their proofs | rubato, qdft |
| Two's-complement round trips (`signed_unsigned_eq`, `wrapped_sub_add`, …) | osclet, alp, zfp |
| Q15 saturation `ssat16_z`, `ssat16_i64` | cmsis_dsp |
| Jury / Schur–Cohn stability block (`Q30_ONE`, `InJurySafe`, `jury_*`) | libpower, and two music prototypes |
| Casts `f32_to_f64`, `f64_to_f32`, `usize_to_f32/f64` | arrus_das, obspy_signal, csdr, scopehal_filters, silent_ear |
