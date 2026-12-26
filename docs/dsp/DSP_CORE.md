# `dsp_core`: proofs that libraries share

[`proofs/dsp_core`](../../proofs/dsp_core/) (part of the standalone [`proofs/`](../../proofs/README.md) Bazel module `rattle_dsp_proofs`) is a proved Rattle crate that DSP libraries — in external forks under `~/code/rattle-scratchpad/<FORK>/rattle_opt/` — depend on instead of reproving the same facts. It holds two kinds of thing:

- **Kernels with contracts.** Rattle functions such as `cmul_fma_f32x8`, each with an exact IEEE-754 contract (0 ULP) that names the operation order it performs. A caller's proof cites `known.<call>.ensures` and is done.
- **Specs and lemmas.** AnTT definitions (`lane_f32`, `cmul32`, …) and lemmas (canonicalization, SIMD lane extraction, the ℤ → ℚ embedding) that a crate imports into its own specs and proofs.

Before `dsp_core`, no library's proofs depended on another's: the same 8 canonicalization lemmas were copied into 20 libraries, and the lane definitions into 13.

## What's in it

| Module | Contents |
|---|---|
| `src/lib.rt` (Rattle) | Scalar binary32/64: `add32/64`, `sub32/64`, `mul32/64`, `div32/64`, `neg32/64`, `sqrt64_total`, `cmul32/64`, `conj_cmul32/64`, `cmul_fma32/64`, `conj_cmul_fma32/64`, `cmac_fma32/64`, `fir_mac32/64`, `fir_mac_fma32/64`, `dot3_fma32/64`, `dot4_fma64`. Safe SIMD slice load/store helpers: `load_f64x4`/`store_f64x4`, `load_f32x8`/`store_f32x8`, `load_u32x8`/`store_u32x8`, `load_u64x4`/`store_u64x4`. SIMD complex (non-FMA & FMA, AVX2 & AVX-512): `cmul_f32x8/f32x4/f64x4`, `conj_cmul_f32x8/f32x4/f64x4`, `cmul_fma_f32x8/f32x4/f32x16/f64x4`, `cmul_dot_fma_f32x8/f32x4`, `cmul_fnmadd_f32x8/f32x4/f64x4`, `conj_cmul_fma_f32x8/f32x4/f32x16/f64x4`, `cmac_fma_f32x8/f32x4/f32x16/f64x4/f64x8`, `magsq_fma_f32x8`, `mag_fma_f32x8`. SIMD FIR (non-FMA & FMA) and fused 3D/4D dot: `fir_mac_f32x8/f64x4`, `fir_mac_fma_f32x8/f64x4`, `dot3_fma_f32x8/f64x4`, `dot4_fma_f64x4`. FFT & R2C kernels: `dft2_32/64/f32x8/f32x16`, `dit_butterfly_fma32/64/f32x8/f32x16`, `r2c_unpack_fma32/64/f32x8/f32x16`, `r2c_pack_fma32/64/f32x8/f32x16`. Transcendental & audio utilities: `cw_reduce_fma*`, `exp_horner5_fma*`, `exp_estrin5_fma*`, `tanh_rational*`, `hypot_core_fma*`, `crossfade_fma32/64/f32x8/f32x16/f64x4/f64x8`, `s16_to_f32_scale_f32x8/f32x16`, `mix_add_f32x8/f32x16`. Biquad steps: `biquad_df1/df2/df2t/df2t_ma` (scalar & SIMD). Spatial indexing, cell hashing & PRNG primitives: `expand_bits2_u32`, `morton32_scalar`, `expand_bits2_u32x8`, `expand_bits2_u64`, `morton64_scalar`, `expand_bits2_u64x4`, `clamp_axis_u32`, `xorshift64_step_scalar`, `xorshift64_step_u64x4_mul`, `xorshift64_jump256`. Executable schedule/index primitives: `fdl_slot_idx`, `fdl_advance_idx`, `subframe_range`, `two_adic_triggers`, `bf_indices`, `bitrev_u32`, `clamp_i16_i32`. All `#[inline(always)]` except out-of-line `xorshift64_jump256`. |
| `Rattle.dsp_core.specs` | Lanes & constants (`Lanes`: `zero32`, `zero64`, `U32_MOD`, `U64_MOD`, `lane_f32/f64/z`, `clane_f32/f64`), Complex (`cmul*`, `cmac*`, `conj_cmul*`, `magsq*`), Biquad (`biquad_*`, Jury/Lyapunov), Dot/FIR (`fir_mac32/64`, `fir_mac_fma32/64`, `dot3_fma32/64`, `dot4_fma64`, `fir_mac_q`, `dot3_q`, `dot_seq_q`, `dot_lane4_q`), CSR (`u32_at`, `valid_csr`), Morton (`shl32/64`, `expand2_u32/u64`, `morton32/64_spec`), CellHash (`magic52_64`, `axis_bin`), XorShift64 (`XORSHIFT64_DEFAULT_SEED`, `XORSHIFT64_MULT`, `xorshift64_init`, `xorshift64_step_state`, `xorshift64_mul`, `xorshift64_output`, `xorshift64_state_after`, `xorshift64_seq`, `xorshift64_step_vec`, `xorshift64_mul_vec`), Exp/Hypot (`cw_reduce_*`, `exp_*`, `tanh_rational*`, `hypot_core_*`), FFT (`dft2_*`, `dit_butterfly_*`), R2C FFT (`r2c_unpack_*`, `r2c_pack_*`, `r2c_dc/nyq_q`, `bitrev`, `bf_lo/hi`), Schedule (`two_adic_period/phase`, `subframe_lo/hi/work/total_work`, `ir_tile_idx`, `fdl_slot/advance`), Crossfade (`crossfade_q/fma32/fma64`), PCM (`clamp_i16_z`, `s16_to_f32_*`), WaitFreeSlot (`BankState`, `SlotAction`, `ValidPerm`, `step_publish`, `step_acquire`, `run_trace`). |
| `…specs.Lemmas.Canon` | `add/sub/mul/div-canon-l/r`, `add/sub-neg-canon-l`, `fma-canon-a/b/c`, `fma-neg-canon-c`, `sqrt-canon`, `canon-idem`, `canon-neg`, `rounded-canon`, `lt_canon_l/r`, `le_canon_l/r`, `canon_cond`, `cond_canon_l`, and the rule set `canon`. Format-generic, so they serve binary32 and binary64. |
| `…specs.Lemmas.SimdLanes` | Lane `l` of a binary32 SIMD result: `simd_f32_op`, `simd_mul`, `simd_mul_cc/cr/rc`, `simd_add_cc/rc/cr`, `simd_sub_cc/rc/cr`, `simd_div`, `simd_div_cc/cr/rc`, `simd_neg`, `simd_abs`, `simd_cmp`, `simd_lt`, `simd_le`, `simd_mask_bin`, `simd_select`, `simd_cast`, `simd_fma`, `simd_sqrt`; integer lanes `simd_z_op`, `simd_z_map`, `u_bin_lane`, `u_splat_lane`; slice element indexing `elem_lane_f32_rec`, `elem_lane_f32`; `get_or-map-lt`, `get_or_replicate`, `splat_lane_eq`. |
| `…specs.Lemmas.SimdLanes64` | The binary64 forms: `simd_op64`, `simd_mul64`, `simd_mul64_cc/cr/rc`, `simd_add64_cc/rc/cr`, `simd_sub64_cc/rc/cr`, `simd_div64`, `simd_div64_cc/cr/rc`, `simd_neg64`, `simd_abs64`, `simd_cmp64`, `simd_lt64`, `simd_le64`, `simd_select64`, `simd_cast64`, `simd_fma64`, `simd_sqrt64`, plus `elem_lane_f64_rec`, `elem_lane_f64`. |
| `…specs.Lemmas.ComplexLanes` | Width-generic lane extraction for SIMD complex multiply & 4-FMA complex MAC: `cmul_simd_lane`, `cmul64_simd_lane`, `conj_cmul_simd_lane`, `conj_cmul64_simd_lane`, `cmul_fma_lane`, `cmul_fma64_lane`, `cmul_dot_fma_lane`, `cmul_fnmadd_lane`, `cmul_fnmadd64_lane`, `conj_cmul_fma_lane`, `conj_cmul_fma64_lane`, `cmac_fma_lane`, `cmac_fma64_lane`. |
| `…specs.Lemmas.ComplexAlgebra` | ℚ facts: `|ab|² = |a|²|b|²`, commutativity and associativity of the complex product, Hermitian symmetry, `|ka|² = k²|a|²`, and planar CMAC linearity/commutativity/distributivity. |
| `…specs.Lemmas.BiquadAlgebra` | ℚ Jury/Lyapunov stability & steady-state identities: `biquad_jury_product_q`, `biquad_jury_sum_q`, `biquad_jury_diff_q`, `biquad_lyapunov_det_factor_q`, `biquad_df1_dc_residual_q`, `biquad_df1_nyq_residual_q`. |
| `…specs.Lemmas.BiquadLanes` | Lane extraction lemmas for SIMD biquads: `biquad_df1_f32_lane`, `biquad_df1_f64_lane`, `biquad_df2_f32_lane`, `biquad_df2_f64_lane`, `biquad_df2t_f32_lane`, `biquad_df2t_f64_lane`, `biquad_df2t_ma_f32_lane`, `biquad_df2t_ma_f64_lane`. |
| `…specs.Lemmas.DotLanes` | Lane extraction lemmas for SIMD FMA FIR MAC and fused 3D dot products: `fir_mac_fma_f32_lane`, `fir_mac_fma_f32x8_lane`, `fir_mac_fma_f64_lane`, `fir_mac_fma_f64x4_lane`, `dot3_fma_f32_lane`, `dot3_fma_f32x8_lane`, `dot3_fma_f64_lane`, `dot3_fma_f64x4_lane`. |
| `…specs.Lemmas.DotAlgebra` | Four-way striped dot products over ℚ, full blocks (`dot_4way_eq_seq_q`), [arbitrary lengths](#reductions-distances-polynomials-and-rings) and the binary64 prefix recurrence (`dot_seq64_step`). |
| `…specs.Lemmas.FftAlgebra` | ℚ radix-2 involution & Parseval, unit-twiddle DIT butterfly Parseval (`dit_butterfly_parseval_q`) and inversion (`dit_butterfly_inv_*`), and $W_8$ twiddle factoring. |
| `…specs.Lemmas.R2cFftAlgebra` | ℚ Hermitian R2C unpack/pack involution & Parseval conservation, DC/Nyquist involution & Parseval, universal bit-reversal involution & injectivity (`bitrev_involution`, `bitrev_acc_*`), and Cooley-Tukey butterfly index bounds & pairwise disjointness (`bf_lo_hi_disjoint`). |
| `…specs.Lemmas.ScheduleAlgebra` | ℕ 2-adic disjoint residue theorem (`two_adic_disjoint_residues`, `two_adic_disjoint_pos`, `two_adic_gardner_causal`), sub-frame work telescoping (`subframe_covers_all`), bijective IR partition tiling, FDL circular ring bijection & zero-copy rotation shift (`fdl_advance_age_shift`), and power-of-2 bitmask modulo (`bit_and_two_pow_sub_one`). |
| `…specs.Lemmas.WaitFreeSlotAlgebra` | Universal 4-bank wait-free crossfade permutation invariant (`trace_preserves_valid`), zero-data-race safety (`wait_free_zero_data_race`) over arbitrary concurrent interleavings, and handoff liveness (`publish_handoff`, `acquire_handoff`). |
| `…specs.Lemmas.CrossfadeAlgebra` | ℚ partition of unity, 1-FMA lerp equivalence, endpoint/constant preservation, convexity/zero-overshoot bounds, and discrete ramp unity. |
| `…specs.Lemmas.PcmConvertAlgebra` | ℤ/ℚ saturating `i16` clamp bounds & idempotence, normalized `s16 * (1/32768) ∈ [-1, 1]`, and exact rational round-trip. |
| `…specs.Lemmas.ExpAlgebra` / `HypotAlgebra` | Horner ≡ Estrin polynomial identity and overflow-safe hypot algebraic scaling over ℚ. |
| `…specs.Lemmas.ZRing` | The faithful embedding `to_rat : ℤ → ℚ` with `to_rat_inj`, `to_rat_add/sub/mul/neg/pos/negsuc` and the rule set `z_to_rat` (Pattern 2 of [PROOF_PATTERNS.md](PROOF_PATTERNS.md)). |
| `…specs.Lemmas.ErrorLinear`, `ErrorReals`, `ErrorFloats`, `Near`, `Estimate` | Format-generic Regime C forward-error toolkit (`binary32` and `binary64`, standalone with zero `ray_tracer/optics` dependency; adapted from Anthropic's Apache-2.0 Rattle ray-tracer lemmas): real linear-inequality solver `linear`, real-order helpers (`bit`, `by_squares`, `gap_of_squares`), single-rounding model (`Rounds`, `rounding_error`, `finite_of_canon`), `Near size error a x` (`ulp`, `Fits`, `Near-of-canon`, `Near-self`/`literal`/`round`/`int`/`neg`/`cast`/`add`/`sub`/`mul`/`mul_add`/`add_product`/`div`/`sqrt`, `div_undone`), and composable `Estimate` (`Allows`, `check`, `rule`, `rule₁`, `rule₂`, `given`, `literal`, `cast`, `negated`, `root`, `add`, `sub`, `mul`, `mul_add`, `add_product`, `div`). |
| `…specs.Lemmas.ErrorExamples` | Worked Regime C forward-error theorems composing `Near`/`Estimate` directly with `dsp_core`'s IEEE-754 specs (including across `canonicalize` via `Near-of-canon`): `fir_mac32_near`, `fir_mac_fma32_near`, `fir_mac_fma64_near`, `fir_mac_fma32_canon_near`, `dot3_fma32_near`, `dot3_fma64_near`, `dot3_fma32_canon_near`. |

## Reductions, distances, polynomials and rings

Import the specs from `Rattle.dsp_core.specs` and the lemmas from `Rattle.dsp_core.specs.Lemmas.<module>`. The `_q` identities justify regrouping in exact rational arithmetic. Floating-point code must also match the operation order in its IEEE contract. For error bounds, the `_canon_near` lemmas accept the kernel's `canonicalize result ≡ …` postcondition directly.

| Use | Shared entry points and scope |
|---|---|
| Arbitrary-length SIMD dot | [DotAlgebra](../../proofs/dsp_core/lemmas/DotAlgebra.antt) proves `dot_4way_n_eq_seq_q` and `dot16_eq_seq_q` for every length, including zero. The 16-element schedule finishes with whole four-lane vectors and a scalar tail. `dot_tail_eq_seq_q` continues any sequential prefix. |
| Squared Euclidean distance | [L2Algebra](../../proofs/dsp_core/lemmas/L2Algebra.antt) proves `l2sqr_simd32_eq_seq_q` for 32-element blocks, remaining eight-lane vectors and a scalar tail, plus symmetry and zero self-distance. [L2Bounds](../../proofs/dsp_core/lemmas/L2Bounds.antt) bounds **one** binary32 update by `l2_step_fma32` or `l2_step_nofma32`, including the subtraction. Each has its own range hypotheses. |
| Minimum distance | [SqrtMono](../../proofs/dsp_core/lemmas/SqrtMono.antt) provides `sqrt64_mono_le`, `sqrt64_lt_implies_lt` and `min_sqrt_val_eq_sqrt_min_val`. For a nonempty list satisfying `ValidSq` and `AllValidSq` (finite, nonnegative, in range), taking a single binary64 square root after the minimum preserves the minimum value. Rounding can introduce ties. The selected index and the sign of zero can differ. |
| Horizontal sum | `hsum4_f64x4` adds adjacent pairs first. [ErrorExamples](../../proofs/dsp_core/lemmas/ErrorExamples.antt) proves `hsum4_f64_near` with error at most `4e + 8 ulp(binary64) s` for four `Near s e` inputs when `16e + tiny ≤ s` and `4s ≤ huge`. It also provides `fir_mac64_near` and `dot4_fma64_near`. |
| Polynomial evaluation | [ExpAlgebra](../../proofs/dsp_core/lemmas/ExpAlgebra.antt) proves Estrin and Horner agree over ℚ for degrees 5–8. [PolynomialBounds](../../proofs/dsp_core/lemmas/PolynomialBounds.antt) bounds the evaluation error of the unfused kernels `poly5_estrin64` through `poly8_estrin64` against the exact real polynomial. For finite inputs with absolute argument ≤ 1, coefficients bounded in magnitude by `sc`, `2 tiny ≤ sc` and `(degree + 3) sc ≤ huge`, the bounds are respectively 32, 42, 53 and 68 times `ulp(binary64) sc`. Approximation error is separate. |
| Bulk ring operations | [RingAlgebra](../../proofs/dsp_core/lemmas/RingAlgebra.antt) proves `two_seg_read_eq_read_seq` and `two_seg_write_eq_queue_buf` for a sequential overwrite-oldest ring of natural numbers. A positive backing length `cap` gives `cap - 1` usable slots. Reads cover counts below `cap`. For writes longer than `cap`, use `rb_queue_buf_skip_prefix` before splitting the copy. Compute head and tail from the **original** length using `rb_queue_head_closed` and `rb_queue_tail_closed`. |
| Squared norm | [`self_dot64(x, n)`](../../proofs/dsp_core/src/lib.rt) and `dot_seq64(x, x, n)` have the same canonicalized result for a valid prefix. Both start at +0 and fold left with a separately rounded binary64 multiply and add. |

For example, a caller can show that either vector schedule computes the same exact dot product by composing two public lemmas.

```antt
from Prim.Native.Nat use ℕ
from reals.Rational.Rat use ℚ
from std.Path use sym, ◌∙◌, ◌≡◌
from Rattle.dsp_core.specs use dot16_q, dot_4way_q
from Rattle.dsp_core.specs.Lemmas.DotAlgebra use dot16_eq_seq_q, dot_4way_n_eq_seq_q

pub same : (x y : ℕ → ℚ) (n : ℕ) → dot16_q x y n ≡ dot_4way_q x y n
same x y n = dot16_eq_seq_q x y n ∙ sym (dot_4way_n_eq_seq_q x y n)
```

### Proof provenance

These generalizations come from original Rattle and AnTT work in the following fork revisions. Native implementations, data layouts and FFI harnesses stay in the forks. The new regression tests use hand-computed dyadic values and IEEE-754 rounding boundaries. The licenses here identify the source repositories.

| Proof | Pinned source |
|---|---|
| Dot tails, vector schedules and reductions | [DAQP](https://github.com/offlineartisan/daqp/blob/d2efc164bf5830bb1aae914edf5ac3f818eb013c/rattle_opt/opt/proofs/DotContract.antt) (MIT), [ndarray](https://github.com/offlineartisan/ndarray/blob/5d460667ad4be395aa9fadc9ac1c1bfde96bea28/rattle_opt/opt/proofs/Lib.antt) and [sprs](https://github.com/offlineartisan/sprs/blob/7afba16cdbb647f2b7efe984f8a91933d8c38536/rattle_opt/opt/proofs/CsrTheorems.antt) (MIT or Apache-2.0) |
| Squared distance | [hnswlib](https://github.com/offlineartisan/hnswlib/blob/6853c739e785de81968e17dbe681c26da90426e0/rattle_opt/opt/proofs/L2Contract.antt) (Apache-2.0) |
| Rounded square root and minimum | [KISS-ICP](https://github.com/offlineartisan/kiss-icp/blob/107f1f994b8fe48abe916dc68beff32ba478ab78/rattle_opt/opt/proofs/SqrtMono.antt) (MIT) |
| Estrin evaluation | [statrs](https://github.com/offlineartisan/statrs/blob/55035ca6ca4e82c0d48bb0d106904a5ad5962b6c/rattle_opt/opt/specs/Lib.antt) (MIT) |
| Split ring operations | [Ring-Buffer](https://github.com/offlineartisan/Ring-Buffer/blob/bcafeb1bcf11ef3670cb21f92beb12995d7beac1/rattle_opt/opt/proofs/RingLemmas.antt) (MIT) |
| Self-dot specialization | [LIBSVM](https://github.com/offlineartisan/libsvm/blob/e4025482af1289ea1ff8a7c6a79d539f72678ee1/rattle_opt/src/lib.rt) (BSD-3-Clause) |

## Sibling package: `math_f64` (`@rattle_dsp_proofs//math_f64`)

[`proofs/math_f64`](../../proofs/math_f64/) (promoted from Kokkos, `Apache-2.0 WITH LLVM-exception`) depends on `//dsp_core` with zero duplicates and provides proved, total, 0-axiom AVX2+FMA `f64x4` transcendental kernels with bit-exact (`0 ULP`) scalar ≡ SIMD parity:

- **`exp`**: `exp_f64_scalar`, `exp_core_single_f64x4`, `exp_f64_batch_scalar`, `exp_f64_batch_floor` (`exp64_spec`, `FloorExp64Fast`).
- **`tanh`**: `tanh_f64_scalar`, `tanh_core_branchless_f64x4`, `tanh_f64_batch_scalar`, `tanh_f64_batch_floor` (`tanh64_spec`).
- **`hypot`**: `hypot_f64_scalar`, `hypot_core_fma_f64x4`, `hypot_f64_batch_scalar`, `hypot_f64_batch_floor` (`hypot64_spec`, `FloorHypot64Fast`).
- **`log`**: `log_f64_scalar`, `log_core_fast_f64x4`, `log_f64_batch_scalar`, `log_f64_batch_floor` (`log64_spec`, `FloorLog64Fast`).

`bazel build //dsp_core:all //math_f64:all` and `bazel test //dsp_core/... //math_f64/...` pass with 0 axioms. Planted-bug checks (a swapped operand in the FMA multiply, `sub` turned to `add` in `cmul32` and in `sub64`, a wrong FMA operand in `magsq`, a wrong product in `cmul_f32x8`, swapped operands in `div32`, unfused mul+add replacing FMA in `dot3_fma_f32x8`, and a tightened Regime C error bound in `dot3_fma32_near`) were each refused by the build. A cancellation regression test (`test_dot3_fma_cancellation`) verifies that `dot3_fma32`, `dot3_fma_f32x8`, and `fir_mac_fma32` recover exact `2^-24` (`0x3380_0000`) where unfused rounding collapses to `0.0`.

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
