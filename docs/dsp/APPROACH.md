# Our Approach to Verified Digital Signal Processing

## 1. The Thesis: Audio Was the Incubator, DSP Is the Domain

Most of our early prototypes in this repository (`prototypes/`) look like music software — filters, delay lines, reverbs, synthesizers, parametric EQs, spectral grain matchers, and audio routers.

Music was an unusually good testbed because a single real-time audio graph forces almost every hard systems and numerical problem into one room at once:

- **Strict real-time execution**: zero heap allocations, zero panics, bounded per-block work, deterministic execution.
- **Deep feedback recurrences**: IIR filters, resonant loops, and delay networks where a single stray `NaN`, sign flip, or pole outside the unit circle blows up immediately.
- **Data- and task-level parallelism**: wide SIMD lanes, multi-channel state layouts, and multi-core DAG scheduling.
- **Spectral and block transforms**: FFTs, windowing, overlap-add, and feature-space search.
- **Online adaptation and live mutation**: differentiable filters, projected gradient descent, and topology hot-swapping without losing parameter state.

What we discovered by building these systems is bigger than audio: **Rattle + AnTT + `x86-model` is exceptionally good at uncovering formal proofs for DSP algorithms — and those proofs actively unlock higher performance rather than fighting it.**

Everything we have proven is fundamentally about **causal discrete-time stream operators over bounded finite state**. Whether those samples represent acoustic pressure, a drone IMU's angular velocity, baseband I/Q radio samples, ECG voltages, motor phase currents, or high-rate sensor telemetry, the mathematical machinery and verification workflow are the same.

---

## 2. Why This Workflow Uncovers DSP Proofs So Effectively

General-purpose software verification often struggles with unbounded dynamic state, opaque external I/O, and poorly specified intent. DSP sits at the exact opposite pole:

1. **Closed-world, finite-state, total computation.**
   A DSP kernel is almost always a `#[total]` transition function $(s_{t+1}, y_t) = F(s_t, x_t, \theta)$ over fixed-size state buffers, power-of-2 ring buffers, and bounded frames. Termination measures are trivial (frame index or stage count), heap allocation is zero in inner loops, and specifications are short mathematical formulas rather than pages of prose.
2. **Rich, decidable algebraic structure.**
   DSP transformations — delay coalescing, Direct-Form II $\leftrightarrow$ state-space conversion, Hillis-Steele lookahead scans, Walsh-Hadamard butterflies, dual-number chain rules, and slice partitioning — are identities over polynomial rings ($\mathbb{Z}, \mathbb{Q}$) and linear arithmetic ($\mathbb{N}$). AnTT's `omega`, rational linear solver (`lin`), and ring reflection (`ring`) discharge huge families of DSP equivalences constructively with zero axioms.
3. **Numerical hazards are first-class in the type/proof system.**
   In ordinary C or Rust, IEEE-754 `NaN` propagation, silent floating-point drift in sliding windows, or out-of-bounds delay taps are runtime bugs you hope tests catch. In Rattle, floating-point operations demand `NotNan` (or explicit `MaybeNan`), and array accesses demand static index proofs. That friction is a **proof-discovery engine**: whenever a proof gets stuck, it exposes a missing physical or numerical invariant (a missing gain contraction, an unguarded `NaN` path, a non-passive rounding mode, or an unbounded feedback index).
4. **Proofs pay for themselves in machine code.**
   Statically discharging index bounds and finiteness invariants *deletes* runtime bounds checks, index saturation clamps, and `NaN` guards from inner loops. Proving algebraic rewrites (lookahead, state-space normalization, sparsity, register-resident fusion) unlocks transformations that break hardware recurrence latency floors — and Rattle's verified `-O3` backend and `asm fn` refinement carry those guarantees all the way down to x86-64 machine bytes.

---

## 3. The Two-Floor Proof Ladder

Trying to prove a high-level DSP property (like stability or lookahead equivalence) directly on raw SIMD machine instructions in one leap is painful. Across our prototypes, a clean **three-layer separation ("Two-Floor Proof Ladder" + ISA refinement)** emerged consistently:

```mermaid
flowchart TD
    L1["Layer 1: Exact Mathematical & Structural Floor (ℕ, ℤ, ℚ, Streams)<br/>Causality, arity, DF2 ≡ State-Space, Lookahead ≡ Scalar,<br/>Jury/Lyapunov/Passivity, Dual Ring, DAG Acyclicity & Disjoint Slices"]
    L2["Layer 2: Concrete Numerical & Memory Floor (IEEE-754 / Q-Fixed / Bitmasks)<br/>Dyadic fl_stays bounds, NotNan/IsFinite, Exact Q-format telescoping,<br/>Cousot-Cousot feedback intervals, Bitmask index < 2^k, 0-ULP or ≤ε error bounds"]
    L3["Layer 3: Silicon & ISA Floor (Rattle -O3 / Verified asm fn / x86-model)<br/>Zero-check SIMD loops, zero-spill AVX-512 zmm kernels, EVEX {k}/{1toN},<br/>Backend refinement proofs against formal x86-model (0 axioms)"]
    L4["Empirical Hardware Verification (Outside the Formal Theorem)<br/>objdump spill/ud2 audit, profile_execution cycles/IPC/cache/allocs,<br/>10M-sample drift/parity checks, CCD pinning & spin-barrier jitter tests"]

    L1 --> L2 --> L3 --> L4
```

### Layer 1 — Exact Mathematical & Structural Floor
Prove the DSP law once in pure mathematics (exact $\mathbb{N}$, $\mathbb{Z}$, $\mathbb{Q}$, and discrete-time streams) without floating-point noise:
- **Composition & causality**: Block-diagram arity laws, zero algebraic loops, unique feedback fixed points (`TracedProp`).
- **Realization & parallelization equivalences**: DF-II $\equiv$ MIMO state-space, Cytomic SVF $\equiv$ linear state-space, scalar recurrence $\equiv$ clustered lookahead-$K$ Hillis-Steele scan.
- **Stability & energy laws**: Orthogonal mixing matrices, passive truncation vs. energy-creating floor rounding, Jury/Schur-Cohn polynomial root bounds, discrete Lyapunov ellipsoids.
- **Sensitivity & concurrency laws**: Forward-mode dual-number ring + chain rule + non-homomorphic merge interleaving $\chi(r,c)$; disjoint frame partitioning + ranked DAG acyclicity + zero-bloat pipelining.

> **Practical trick**: Embed $\mathbb{Z} \hookrightarrow \mathbb{Q}$ faithfully (`ZRing.antt`) so exact integer DSP specs get one-line ring reflection via AnTT's rational `ring` solver.

### Layer 2 — Concrete Numerical & Memory Floor
Bridge exact math to finite machine representations explicitly — **never silently assume IEEE-754 behaves like $\mathbb{R}$**:
- **Pick the right numerical contract** (Section 5 below): bit-exact IEEE-754 (`0 ULP`), rational error-bounded reassociation (`≤ ε`), or exact fixed-point integers (`0 LSB drift`).
- **Use dyadic bounds for zero-slack inductive IEEE-754 invariants**: Choose limits that are exact IEEE-754 values (powers of two or dyadic fractions like $127/128$, $125/128$, $1/64$). Combined with rounding monotonicity (`RattleFloats.Proofs.Held.fl_stays`), an inductive bound holds for *infinite* streams without accumulating rounding slack.
- **Close feedback intervals statically**: Use Cousot-Cousot fixed-point interval analysis (widening + post-fixpoint check + narrowing) so recursive signals produce tight finite bounds that discharge power-of-2 bitmask indexing `(write + cap - d) & (cap - 1) < cap` with zero runtime checks.

### Layer 3 — Silicon & ISA Floor
Compile Layer 2 to peak hardware throughput without dropping proofs:
- Start with portable `#![total]` Rattle + explicit `core::simd` (`f64x4`, `f32x8`) in isolated `#[inline(never)]` bank kernels with contiguous slice/array arguments (avoiding AoS struct loads that poison auto-vectorization and cause spills).
- When register pressure (e.g., 16 `%ymm` registers) or missing compiler fusion still leaves performance on the table, write a **`#[total] asm fn` AVX-512 `zmm` kernel** with a zero-axiom AnTT proof against Rattle's formal assembly semantics.
- When the formal assembly model itself lacks an ISA encoding needed for a real DSP pattern (as happened with AVX-512 float opmasking `{k}`, embedded broadcast `{1to8}`/`{1to16}`, and SAE), **extend Rattle's backend refinement proofs** ([`rattle/compiler/backend/refinement/`, in our patch](../../toolchain/avx512-evex.patch)) rather than adding an axiom or falling back to unverified C.

---

## 4. The 5-Stage Proof-Driven DSP Development Loop

Every new DSP primitive or pipeline follows a repeatable five-stage loop:

```mermaid
flowchart LR
    S1["1. Measure Floor &<br/>Prototype (Tier 0)"] --> S2["2. Choose Numerical<br/>Contract"]
    S2 --> S3["3. Prove Algebraic &<br/>Stability Laws"]
    S3 --> S4["4. Lower & Optimize<br/>Under Proof"]
    S4 --> S5["5. Disasm, Counter &<br/>Drift Audit"]
    S5 -- "Gap vs Silicon Floor?" --> S3
```

1. **Measure the Silicon Floor & Prototype Fast (Tier 0).**
   Before writing a single proof line, establish:
   - What is the hardware physics floor for this workload (recurrence latency in `cyc/sample`, FMA port limit, L1/L2/L3/DRAM bandwidth, inter-core sync latency)? See `ROOFLINE.md`.
   - Does the algorithm actually behave well on real signals? Use `rattle build --unproved --incremental` (`~1–3.7 ms` edit latency) or a reference oracle alongside deterministic tests and `NaN`-poisoned buffer probes (as in `synth_lab/`).
2. **Choose the Numerical Contract Explicitly.**
   Decide up front which of the three numerical regimes the target domain requires (Section 5). Write the AnTT `specs/` predicates *before* optimizing the implementation.
3. **Prove Structural, Algebraic & Stability Invariants (0 Axioms).**
   Mechanize the exact-math theorems in `lemmas/` / `proofs/` and connect them to `requires`/`ensures` contracts on `#![total]` Rattle functions. Let failed proof obligations expose missing stability constraints, edge-case `NaN`s, or underflow/overflow risks.
4. **Optimize Against the Roofline Without Weakening the Contract.**
   Apply algebraic and layout transformations justified by the hardware floor:
   - Recurrence-bound scalar IIR? $\to$ Prove **State-Space** or **Lookahead-$K$ Hillis-Steele** equivalence.
   - Bounds-check or clamp-bound delay/FIR? $\to$ Prove **Cousot-Cousot interval + bitmask** invariants.
   - Multi-channel / multi-parameter throughput-bound? $\to$ Pack into **SoA explicit SIMD** or **sparse `DualN` SIMD lanes**.
   - Register-spill or inter-stage memory-traffic bound? $\to$ Fuse into **zero-spill AVX-512 `zmm` `asm fn`** kernels.
   - Multi-core scaling bound? $\to$ Partition into **proved disjoint slices + acyclic `-pipe P` DAG** on **cache-domain-pinned spin workers**.
5. **Close the Non-Semantic Gap Empirically.**
   Verify everything formal semantics does *not* cover:
   - **Disassembly audit (`objdump -d`)**: check `0` `%rsp` spills, `0` `ud2`/panic traps, `0` unintended `call`s, and expected SIMD/FMA instructions.
   - **Hardware telemetry (`profile_execution`)**: pin to known cores/CCDs; record median cycles/sample, IPC, cache misses, branch misses, and `0` hot-path heap allocations.
   - **Long-horizon numerical & differential audits**: verify `0 ULP` (or bounded error) against independent references and run multi-million-sample transient-to-silence stress tests to catch drift or denormal cliffs.

---

## 5. Choosing the Right Numerical Contract

One of the sharpest lessons from our prototypes is that **there is no single "right" numerical spec for DSP**. Mixing regimes implicitly causes either brittle proofs or subtle bugs. Every verified DSP module should explicitly declare which of these three contracts it targets:

| Contract Regime | What AnTT Proves | When to Use It | Repo Example |
|---|---|---|---|
| **A. Exact Fixed-Point (`ℤ` / Q-format)** | Exact integer/rational identity, zero overflow, zero underflow, **0 LSB drift forever** | Sliding-window integrators/RMS/CIC filters, phase accumulators, exact bit-identical embedded/control math, Jury stability projection | `p03` `FixedRms`, `p01` Q16.16, `p08` `project_jury_q30` |
| **B. Bit-Exact IEEE-754 (`0 ULP`)** | Output bits match an exact `RattleIeee.Arithmetic` formula (`add`/`sub`/`mul`/`mul_add`, no unproved reassociation) | Drop-in verified acceleration of an existing reference engine, FFT butterflies, deterministic multi-thread reductions, SIMD lane-for-lane vectorization | `kissfft` `opt_fft`, `router_floor/compiler` `strict`, `rf_asm_kernels` |
| **C. Algebraic Equivalence + Bounded IEEE-754 Error / Stability** | Exact equivalence over $\mathbb{Z}/\mathbb{Q}$ *plus* IEEE-754 `IsFinite`/`NotNan`, inductive amplitude/Lyapunov/Jury bounds, and (where needed) closed-form rational error bounds (`≤ ε`) | Breaking hardware recurrence walls (Lookahead-$K$, State-Space, FMA fusion, smoother reassociation, branchless faithful transcendentals `≤ 1 ULP`) | `p10` `BiQuadSS` & smoothers, `fast_dsp_math`, `diff_dsp` |

---

## 6. Three Explicit Trust Tiers

Real engineering requires fast iteration *and* rock-solid deployment, plus interop with existing Rust/C ecosystems. We separate artifacts into three explicit trust tiers and **never blur which tier an artifact sits in**:

| Tier | Build Configuration | What Is Proved | Where It Fits |
|---|---|---|---|
| **Tier 0 — Exploratory** | `proved = False` or `rattle build --unproved --incremental` | Type/borrow safety + empirical probes (`NaN`-poisoned buffers, determinism, timing) only | Rapid algorithm/dynamics discovery (`synth_lab`), interactive live-coding preview (`live_router` `< 4 ms` edits) |
| **Tier 1 — Verified Core + Audited Boundary** | Core crate `proved = True` (0 axioms); thin FFI/OS shell either `proved = False` (`rattle_join` `.so`) or conditional verdict with audited `.verdict.axioms` | Pure DSP math, memory safety, stability, and slot/scheduling logic are 0-axiom proved; FFI pointers, host lifetimes, or OS syscalls (`sched_setaffinity`) are explicitly isolated & audited | Incremental adoption inside existing Rust/C hosts (`clap_plugin`, `p05`, `p06`), pinned multi-core runtimes (`engine/pinned_bench`) |
| **Tier 2 — End-to-End 0-Axiom Machine-Code Verdict** | `proved = True`, `o3 = True`, `whole_program = True`, `fallback = False`, `0 unsafe`, `0 axioms` | Complete machine-code verdict down to `x86-model` across the entire linked binary | Standalone high-assurance DSP pipelines, verified kernels, compilers, and routers (`p01`, `p03`, `p08`, `p09`, `p10`, `rf_asm_kernels`, `rf_math_lib`, `rf_comp_bench`, `rf_uni_router`) |

---

## 7. Honest Scope & Current Constraints

A methodology is only trustworthy if it states its boundaries plainly (see also [`rattle/docs/THREAT_MODEL.md`](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)):

1. **What formal verdicts DO establish**: functional correctness against the AnTT specification, memory safety, absence of panics/`ud2`, absence of unhandled `NaN`s and integer overflow, termination (`#[total]`), and machine-code semantics refinement against `x86-model` (under its stated CPU and Linux assumptions).
2. **What formal verdicts do NOT yet establish**:
   - **Real-time deadline / WCET guarantees**: Proofs do not bound wall-clock nanoseconds, OS preemption, IRQ latency, or cache misses. That requires dedicated core pinning, spin-wait scheduling, and hardware counter profiling.
   - **Stack and heap exhaustion freedom**: Rattle models stack/heap overflow as aborts rather than ruling them out in contracts yet. Keeping inner loops zero-allocation and flat-stack mitigates this empirically, not yet formally.
   - **Constant-time / side-channel security**: Termination is proved; timing invariance is not.
   - **Real hardware vs. `x86-model`**: The processor and Linux models are extensively tested, not proved against physical silicon.
3. **Target architecture today**: Rattle currently targets **`x86_64-linux`** (no ARM/RISC-V/bare-metal MCU backend yet). For non-audio DSP today, that directly covers x86 edge compute, industrial PCs, robotics onboard computers, SDR/RF host processing, scientific instrumentation/DAQ, and server-side streaming pipelines. For MCU targets, the exact AnTT specifications and fixed-point/stability proofs still serve as machine-checked algorithm blueprints until freestanding targets exist.
4. **FFI & hot-reload mechanics**: Crossing C/Rust FFI carries measurable costs and constraints (`FromC` `_enter` stack-borrow takes `~38–41` cycles; `ToC` packed `extern "C"` struct takes `~11.5` cycles; Rattle `.so`s link with `-Wl,-z,nodelete`, retaining `~185 KiB` RSS per versioned reload). Design boundaries around block-batched packed structs rather than per-sample callbacks (see `live_router/README.md`).
5. **Research-preview disclaimer**: As stated in the root [`README.md`](../../README.md), Rattle and AnTT are un-audited research tools with known soundness holes in the checker/frontend. Treat this workflow as a rigorous engineering and research methodology, not a certified safety-critical toolchain (e.g., DO-178C / IEC 61508) without independent audit.
