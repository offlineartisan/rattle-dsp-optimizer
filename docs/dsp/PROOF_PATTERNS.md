# Reusable Verified DSP Proof Patterns & Engineering Lessons

This catalog distills the **10 concrete, domain-agnostic verification patterns** already mechanized with **0 axioms** across this repository, plus the microarchitectural and numerical pitfalls discovered while building them. Every pattern links directly to working Rattle + AnTT code so new DSP domains can adapt the proof skeletons directly instead of starting from scratch.

---

## Part I — The 10 Mechanized DSP Proof Patterns

### Pattern 1: Causal Block-Diagram Algebra & Traced-Prop Feedback
- **Problem**: Composing multi-channel signal graphs with feedback without channel-arity bugs, algebraic (zero-delay) loops, or semantics-breaking graph rewrites.
- **Proof technique**:
  - Index signal diagrams dependently by input/output channel counts (`Box : ℕ → ℕ → Type 0`).
  - Define feedback (`proc_trace`, Faust `~`) via finite prefix approximations diagonalized at `suc t` through an explicit unit delay `z1`. Prove prefix stabilization (`trace_stabilizes`), fixed-point satisfaction (`trace_fixed_point`), **uniqueness** (`trace_unique` — proving zero algebraic loops), and causality preservation (`trace_causal`).
  - Prove Flownomial rewrite laws (associativity, interchange, delay coalescing `@(d1) : @(d2) ≡ @(d1 + d2)`) and tie executable AST optimizers and buffer evaluators directly to the stream semantics.
- **Working references**:
  - `prototypes/p01_bda_traced_prop_router/specs/Bda.antt`
  - `prototypes/p01_bda_traced_prop_router/lemmas/TracedProp.antt`
  - `prototypes/p01_bda_traced_prop_router/lemmas/PropLaws.antt`
  - `prototypes/router_floor/compiler/crate/src/passes/bda_normalize.rs`

### Pattern 2: Faithful $\mathbb{Z} \hookrightarrow \mathbb{Q}$ Ring Reflection for Exact DSP Equivalences
- **Problem**: Proving multi-step polynomial identities over signed integers (`RattleIntegers.Integer.ℤ`) — such as state-space transformations, lookahead recurrences, Hadamard energy conservation, or dual-number ring laws — by hand is tedious and brittle.
- **Proof technique**:
  - Define a faithful embedding `to_rat : ℤ → ℚ` and prove injectivity (`to_rat_inj`) and homomorphisms (`to_rat_add`, `to_rat_sub`, `to_rat_mul`, `to_rat_neg`).
  - Reduce any polynomial identity over `ℤ` to a one-line call to AnTT's rational ring solver (`RattleFloats.Solve.Rat.ring`).
- **Working references**:
  - `prototypes/router_floor/fast_dsp_math/lib/proofs/ZRing.antt`
  - `prototypes/router_floor/fast_dsp_math/lib/proofs/Theorems.antt`
  - `prototypes/p10_verified_statespace_microopt/lib/proofs/Theorems.antt`

### Pattern 3: Cousot-Cousot Feedback Intervals + Bitmask Bounds-Check Elision
- **Problem**: Single-pass interval analysis assigns `[-inf, +inf]` to every recursive feedback variable (`RecPrev`), forcing runtime index clamping (`saturate_index`) and array bounds checks on modulated delay lines, circular buffers, and FIR taps.
- **Proof technique**:
  - Run a compile-time Cousot-Cousot fixed-point interval analyzer with threshold widening, post-fixpoint soundness verification (`F(X) ⊆ X`), contraction narrowing, correlated convex-combination (`lerp`) recognition, and branch-sensitive `Select` refinement.
  - Pair power-of-2 ring buffers (`cap = 2^k`, `mask = cap - 1`) with `native.Bits.bit_and-two-pow-sub-one` and `bit_and-le_right` to prove `(write + cap - d) & mask ≡ (write + cap - d) % cap` and `< cap`.
  - Result: **zero runtime bounds checks and zero saturation clamps** (measured `3.08×` faster delay reads in `p03`).
- **Working references**:
  - `prototypes/p03_verified_interval_delay_lines/dsp/proofs/Delay.antt`
  - `prototypes/p03_verified_interval_delay_lines/analyzer/src/lib.rt`
  - `prototypes/router_floor/compiler/crate/src/passes/interval_fixpoint.rs`

### Pattern 4: Dyadic IEEE-754 `fl_stays` Inductive Finiteness & BIBO Stability
- **Problem**: Naive floating-point error propagation accumulates rounding slack on every sample, which breaks inductive bounds over unbounded streams.
- **Proof technique**:
  - Define rational magnitude predicates `BoundedQ lim x = IsFinite x × abs (val x) ≤ℚ lim`.
  - Choose **dyadic limits** (`127/128`, `125/128`, `1/64`, powers of 2) that are *exact* in `binary32`/`binary64` (`Held` / `fl-nat`).
  - Use monotonicity of IEEE-754 rounding (`RattleFloats.Proofs.Held.fl_stays`): if $|r| \le B$ and $B$ is exactly representable, then $|\mathrm{fl}(r)| \le B$ with **zero slack**.
  - This yields infinite-horizon IEEE-754 `IsFinite`/`NotNan` and BIBO invariants (e.g., `SchroederComb` $|y| \le 128$, 1-pole smoothers unit-ball invariance $|y| \le 1$, Adam/clipper guards, and verified `zmm` kernel preconditions).
- **Working references**:
  - `prototypes/p03_verified_interval_delay_lines/dsp/proofs/Floats.antt`
  - `prototypes/router_floor/unified_router/zmm_kernels/proofs/FloatBounds.antt`
  - `prototypes/router_floor/diff_dsp/lib/src/lib.rt`

### Pattern 5: Exact Fixed-Point Telescoping Windows (Zero-Drift Integrators)
- **Problem**: Sliding-window running sums (`acc = acc - old + new`) in `f32`/`f64` suffer irreversible floating-point cancellation drift. Over 10M samples, naive `f64` RMS drifts to `-8.42e-11` during silence — crashing `sqrt(acc)` into `NaN`!
- **Proof technique**:
  - Represent bounded samples in Q-format integers (`|x| ≤ 2^21`, `x^2 ≤ 2^42`) inside a power-of-2 ring supporting arbitrary window lengths $1 \le N \le \text{cap}$.
  - Maintain the exact structural invariant `acc ≡ list_sum (ring_window buf cap write N)`.
  - Prove `old ≤ acc` (since `old` is the head of the active window $\implies$ zero unsigned underflow) and `acc_new ≤ N · 2^42 < 2^64` (zero overflow), plus exact equivalence to full recomputation (**0 LSB drift forever**, and `1.44×` faster than naive `f64`).
- **Working references**:
  - `prototypes/p03_verified_interval_delay_lines/dsp/src/rms.rt`
  - `prototypes/p03_verified_interval_delay_lines/dsp/proofs/Rms.antt`

### Pattern 6: Energy, Passivity, Lyapunov Ellipsoid & Jury Stability Proofs
- **Problem**: Proving a resonant filter, matrix feedback network, or online adaptive controller cannot blow up — even under quantization or live parameter updates.
- **Proof techniques**:
  - **Discrete Lyapunov ellipsoid**: Prove the exact polynomial identity $V(A\mathbf{x}) \equiv a_2 V(\mathbf{x})$ for $V(x_1, x_2) = x_1^2 + a_1 x_1 x_2 + a_2 x_2^2$, lifting it to an inductive IEEE-754 resonator bound (`BiQuadDF2`, `BiQuadSS`).
  - **Orthogonal mixing & passive damping**: Prove $\|H_4 \mathbf{v}\|_2^2 \equiv 4\|\mathbf{v}\|_2^2$ and $\|g \cdot (H_4/2)\mathbf{v}\|_2^2 \le \|\mathbf{v}\|_2^2$ for $|g| \le 1$.
  - **Passive quantization**: Prove magnitude truncation satisfies $|\mathrm{trunc}(x, S)| \le |x|$ (and explicitly prove a counterexample showing floor rounding injects energy on negative values).
  - **Jury / Schur-Cohn projection**: Prove that clamping $(a_1, a_2)$ into $|a_2'| \le R < 1$ and $|a_1'| \le 1 + a_2' - \varepsilon$ guarantees $P(\pm 1) \ge \varepsilon > 0$, zero real roots with $|z| \ge 1$, complex pole radius $r^2 \le R < 1$, and idempotence on already-safe parameters.
- **Working references**:
  - `prototypes/p10_verified_statespace_microopt/lib/proofs/Theorems.antt`
  - `prototypes/p10_verified_statespace_microopt/lib/proofs/FloatBounds.antt`
  - `prototypes/p08_simd_autodiff_adaptive_dsp/lemmas/JuryLaws.antt`
  - `prototypes/router_floor/fast_dsp_math/lib/proofs/Theorems.antt`

### Pattern 7: Breaking Recurrence Latency Walls (State-Space & Lookahead-$K$ Hillis-Steele)
- **Problem**: Hardware FMA latency imposes a hard scalar wall on recursive IIRs (on Zen 4: `4.00 cyc/sample` for 1-pole, `7.00 cyc/sample` for DF2T biquad).
- **Proof technique**:
  - **Linear State-Space Normalization**: Flatten multi-stage linear recurrences (DF-II, Cytomic SVF) into $\mathbf{x}[n+1] = A\mathbf{x}[n] + B u[n],\; y[n] = C\mathbf{x}[n] + D u[n]$, shortening the critical path and proving exact step & stream equivalence over $\mathbb{Z}/\mathbb{Q}$.
  - **Clustered Lookahead-$K$ + Hillis-Steele Prefix Scan**: Unroll $K \in \{4, 8\}$ samples into a loop-independent SIMD prefix FIR plus a single state update $A^K \mathbf{x} + \mathbf{p}$, proving exact equivalence to $K$ sequential scalar steps over $\mathbb{Z}$ and $\mathbb{Q}$ (`lookahead4_hs_equiv_scalar_q`, `ss_la4_equiv_df2_z`).
  - Result: single-stream mono 1-pole drops to **`0.78 cyc/sample` (6.42 GSPS)** and mono resonant biquad drops to **`2.49 cyc/sample` (1.93 GSPS)** — beating the scalar hardware latency wall while keeping `≤ 2 ULP` parity over 10M samples.
- **Working references**:
  - `prototypes/router_floor/fast_dsp_math/lib/proofs/Theorems.antt`
  - `prototypes/router_floor/compiler/crate/src/passes/lookahead_1p.rs`
  - `prototypes/router_floor/compiler/crate/src/passes/simd_soa.rs`

### Pattern 8: SIMD-Packed Forward-Mode Autodiff & Sparse Cascaded Jacobians
- **Problem**: Computing exact sensitivities $\partial y / \partial \theta_1, \dots, \partial y / \partial \theta_N$ for real-time adaptive filtering or online system identification via wire expansion causes scalar explosion and lane-mixing hazards at graph merges.
- **Proof technique**:
  - Pack $\langle s, \nabla_\theta s \rangle$ directly into a typed SIMD vector (`Dual4 = f64x4`, `Dual8 = f64x8`, `Dual16 = f32x16`) so lane 0 is primal and lanes $1..N$ are tangents — making cross-lane mixing structurally impossible.
  - Prove dual-number ring laws, chain rule, delay commutation, recursive total-derivative homomorphism, and non-homomorphic merge interleaver $\chi(r,c)$ lane separation.
  - For cascaded stages (e.g., 3-band EQ / multi-section filters), exploit **block-lower-triangular sparsity** so upstream stages skip zero tangent lanes while proving `0 ULP` parity against dense `Dual16` (`6.15×` faster than scalar AD).
- **Working references**:
  - `prototypes/p08_simd_autodiff_adaptive_dsp/lemmas/DualLaws.antt`
  - `prototypes/p08_simd_autodiff_adaptive_dsp/lemmas/InterleaverLaws.antt`
  - `prototypes/router_floor/fast_dsp_math/README.md`

### Pattern 9: Disjoint-Slice Concurrency, Acyclic Ranked DAGs & Zero-Bloat Pipelining
- **Problem**: Parallelizing block-based DSP graphs across cores risks data races, deadlocks/cycles, non-deterministic float reductions, and $P\times$ instruction-cache bloat from duplicated pipeline kernels.
- **Proof technique**:
  - Prove partition bounds, strict disjointness (`slice_end N P j ≤ slice_start N P k` for `j < k`), full coverage, and unique frame ownership for `slice_range(N, P, k)`.
  - Prove `UnchangedOutside` frame-preservation contracts on every kernel slice, composing with strict disjointness to prove concurrent slice writes are non-interfering (`theorem_disjoint_slices_non_interfering`).
  - Certify DAG acyclicity via monotone rank witnesses (`AcyclicByRanks` $\implies \neg\text{DirectedPath } u\ u$), prove zero-bloat `-pipe P` expansion reuses constant kernel IDs (`rank'(t·P + k) = rank[t]·P + k`), and prove CSR table bounds + lock-free WSQ ring indexing (`& 511`).
- **Working references**:
  - `prototypes/p09_work_stealing_dag_pipeline/core/proofs/Partition.antt`
  - `prototypes/p09_work_stealing_dag_pipeline/core/proofs/Dag.antt`
  - `prototypes/p09_work_stealing_dag_pipeline/core/proofs/Kernels.antt`
  - `prototypes/router_floor/engine/README.md`

### Pattern 10: Zero-Spill Verified `asm fn` Kernels & ISA Model Extension
- **Problem**: High-live-state fused DSP stages overflow 16 AVX2 `%ymm` registers, causing stack spills or inter-stage L1d round-trips; meanwhile, hand-written assembly in C/Rust breaks formal guarantees.
- **Proof technique**:
  - Write `#[total] pub asm fn` kernels targeting all 32 AVX-512 `%zmm` registers + EVEX `{k}` opmasks and `{1toN}` embedded broadcasts, pairing each kernel with a pure IEEE-754 functional specification (`Stage2FusedPost`, `BqLa4Step`, `Eq3Dual16Pre`) and discharging `*-asm-by_hand` with 0 axioms against Rattle's `RattleAssembly` model.
  - When a needed x86 instruction/encoding (like EVEX float opmask `{k}`, `{1to8}` broadcast, or SAE) is missing from Rattle's assembly logic, add the encoding and prove `Decodes`, `Performs`, `DoesNotPreempt`, and `IsPlain` directly against `x86-model`.
- **Working references**:
  - `prototypes/router_floor/asm_fma_kernels/README.md`
  - `prototypes/router_floor/unified_router/zmm_kernels/src/lib.rt`
  - `rattle/logic/assembly/src/Mnemonics/Avx512.antt` in [our patch](../../toolchain/avx512-evex.patch)
  - `rattle/compiler/backend/refinement/assembly/lemmas/Direct/Floats.antt` in the same patch

---

## Part II — Hard-Won Engineering & Microarchitectural Lessons

These empirical findings from our hardware sweeps (`AMD Ryzen 9 7900X3D`, Zen 4, AVX-512) apply to *any* high-performance real-time DSP built on modern multi-chiplet CPUs:

1. **AoS struct field loads poison SIMD vectorization**: Loading per-lane state or coefficients from interleaved struct fields splits `f64x4` into 128-bit `xmm` unpacks and triggers `%rsp` spills. Isolating `#[inline(never)] #[total]` SIMD bank kernels with contiguous `&[VecTy; C]` / `&mut [VecTy; S]` arguments eliminated all spills and sped up `fx04` by `4.6×` and `fx06` by `4.0×` (`compiler/README.md`).
2. **Reassociation is register-pressure dependent**: On 1-pole smoothers, `si_smooth = (1-c)*x + c*y` beats `smooth3 = x + c*(y-x)` by `1.50×` (6 vs 9 cycles non-FMA) when registers are plentiful, *but* `smooth3` needs one fewer live constant and can win under high register pressure (`par(10, osc:smooth)`). Prove the exact reassociation error bound (`≤ 11/2^54`) once, then let pressure heuristics choose (`p10/README.md`).
3. **Never steal work across chiplet/L3 boundaries by default**: Cross-CCD stealing bounces cache lines over Infinity Fabric (`94–187 ns` per atomic op) and evicts large L3 working sets, costing **`2.5×`–`15×`** vs strict per-CCD work-stealing domains (`StrictCcd`). Pin large delay/buffer tanks to high-L3 domains (3D V-Cache delivered `3.16×–9.72×` bandwidth at 48–64 MiB) and small compute-bound pipelines to higher-boost cores (`engine/README.md`).
4. **Never use OS condvars/futexes or SMT oversubscription on hard-deadline worker pools**: Condvar broadcast wakeups showed `129 µs` p99 and `1.89 ms` max spikes (vs `143 ns` for a 6-thread intra-CCD spin barrier — **`56.8×`** lower latency), while busy-spinning SMT sibling threads collapsed throughput under any background preemption (`ROOFLINE.md`).
5. **Batch across FFI and pack arguments into `#[repr(C)]` structs**: Foreign callers entering Rattle (`FromC`) pay `~38–41` cycles for `_enter` stack-borrowing; Rattle calling Rust (`ToC`) drops from `39.1` cycles (10-word planar `extern "Rust"`) to `11.5` cycles with a single packed `#[repr(C)]` `extern "C"` struct. Keep FFI at block boundaries (`≥ 128` frames keeps FFI `< 1%`) (`live_router/README.md`).
6. **Beware `-Wl,-z,nodelete` for hot-reloaded Rattle `.so` modules**: Because `dlclose()` never unmaps a Rattle `.so`, tune `--table-space` and `--stack-size` (cutting virtual address growth by `156×`, to `+1.71 MiB/reload`) and budget `~185 KiB` RSS per live structural reload (`live_router/README.md`).
7. **Exact bit-identical FFT & feature pipelines beat hand-tuned Rust by 4–12× without relaxing precision**: In Samplebrain, moving from fine-grained per-stage calls to coarse-grained verified `f32x8` kernels (`opt_fft`, `opt_analyse`, `opt_search`, `opt_ola`, `opt_output`) delivered **`5.82×`** faster FFT and **`6.93×`** end-to-end speedup with **0 differing bytes across 8 MB of output** (measured in a GPL-licensed project that is not included in this repository).
