# Pure-Rust Backport & 4-Way Verification Reference (`rattlecage-synth`)

Read this file at Step 5 (`stage: backport`) before modifying the default pure-Rust GEDK engine. For an original instrument without an upstream project, use the three GEDK builds and report only comparisons with a real baseline.

The goal of the _backport_ stage is to make the **ordinary, zero-Rattle pure-Rust build** as fast as sound, maintainable Rust allows — transferring every algorithmic, layout, and vectorization discovery made during Rattle optimization — while giving an honest, measurement-backed accounting of any speedup that remains Rattle-only.

## 1. Optimization triage taxonomy

Before editing code, classify every kept optimization from `FLOW_LEDGER.md` into one of two buckets:

### Bucket A — Backportable to pure Rust

Transfer all of these into the default pure-Rust GEDK build:

| Optimization class | Pure-Rust realization | Parity note |
|---|---|---|
| **Algorithmic upgrades** (whole-transform staging, radix/butterfly restructure, state-space / Lookahead-K scan, sparse Jacobian skipping) | Direct safe Rust implementation in engine modules | Verify exact operation order for Regime B (`0 ULP` without FP contraction) or rational error bound for Regime C |
| **Precomputed LUTs** (twiddle plans, bit-reversal tables, window/mel/DCT tables, filter coefficient tables) | Precompute once in `Bank::build` / `Plan::new` | Must match the exact bit-level formula used in Rattle |
| **Zero-allocation hot paths** | Preallocated scratch structs / reusable buffers on engine state | Verify `0` hot-path allocations under `profile_execution` |
| **Data layout (AoS → SoA)** | Contiguous per-lane `Vec<f32>` / `[[f32; N]]` arrays | Enables auto-vectorization and eliminates gather/scatter |
| **Coarse-grained loop fusion** | Fuse adjacent passes (e.g., overlap-add + render + shift/clear; distance + score + argmin) into one loop over hot L1 buffers | Watch FMA contraction (`mul_add` vs `a * b + c`) under Regime B |
| **Power-of-2 bitmask ring buffers** | `cap.is_power_of_two()`, `idx & (cap - 1)` with assert/slice sizing outside the inner loop | LLVM often elides inner bounds checks when slice length == `cap` is asserted up front |
| **Exact fixed-point telescoping** | `i64`/`u64` Q-format accumulators replacing drifting `f64` sliding sums | Preserves 0 LSB drift in pure Rust too |
| **Vectorization** | Auto-vectorizable fixed-width inner chunks (`chunks_exact(8)`), or safe `#[cfg(target_arch = "x86_64")]` AVX2/AVX-512 wrappers behind `is_x86_feature_detected!` with scalar fallback | Match exact lane arithmetic order when under Regime B; prefer safe auto-vectorizable slices first, reach for `std::arch` intrinsics only when LLVM misses the vectorization past noise |

### Bucket B — Rattle-only (proof-gated or backend-specific)

Document these explicitly in `FLOW_LEDGER.md` while keeping the pure-Rust build safe and self-contained:

- **Proof-discharged bounds-check / clamp elision** where safe Rust cannot prove index bounds to LLVM without `get_unchecked` (keep safe Rust bounds-checked unless the user explicitly approves audited `unsafe`, and measure the exact delta).
- **Zero-axiom verified `asm fn` AVX-512 `zmm` kernels** (EVEX `{k}` opmasks, `{1toN}` broadcast, register-pinned 32-`zmm` zero-spill loops verified against `x86-model`).
- **Proof-discharged `NotNan` / `IsFinite` guard elimination** where safe Rust would require runtime NaN checks or clamping to uphold the same guarantee.
- **Machine-code functional verdict (`x86-model`)** itself — pure Rust shares the speed wins from Bucket A, while `--features rattle` retains the formal AnTT + machine-code verdict.

## 2. Pure-Rust backport guardrails

1. **Preserve zero Rattle coupling.** The default Cargo build (`cargo build --offline --release` with no `--features rattle`) compiles with zero Bazel, Rattle, or `.so` dependency, and remains self-contained for standalone ZIP / BEAM OTP export.
2. **Preserve the original baseline for 4-way benchmarking.** Snapshot the Step 2 baseline source (`orig_snapshot/`) before editing so the 4-way benchmark always compiles and measures the real untouched Step 2 baseline on the same machine and compiler.
3. **Keep `--features rattle` working and comparable.** Keep the `<SLUG>_RATTLE=rust|<kernel>|all|opt` runtime dispatch intact so every Rattle kernel still diffs directly against the updated pure-Rust path and the frozen _oracle_.
4. **Prevent silent FMA/reassociation drift.** Under Regime B (`0 ULP`), verify every backported kernel byte-for-byte against the _oracle_ (`cmp` on raw sample/feature buffers). Use explicit `mul_add` only where the _contract_ specifies FMA.
5. **Never call the pure-Rust backport "verified".** The formal proof covers the Rattle crates only.

## 3. Unified 4-way pinned benchmark protocol

Run all four configurations in **one benchmark invocation** on the same pinned CPU core (`taskset -c <cpu>`), using seeded shuffled round order (at least 11–21 rounds after warm-up, one process per run):

| Variant | What it measures |
|---|---|
| `upstream-shipped` | The _shipped_ build recorded at Step 1: upstream source with its own default flags and runtime dispatch (or the distro library), called through a thin FFI harness at the recorded call shape. This is the reference for every headline speedup. |
| `gedk-rust-orig` | Untouched Step 2 GEDK pure-Rust conversion (compiled with the same `rustc`, `-C opt-level=3`, `codegen-units=1`) |
| `gedk-rattle-opt` | GEDK + `--features rattle` with all kept proved `opt_*` Rattle kernels (`<SLUG>_RATTLE=opt`) |
| `gedk-rust-backport` | Step 5 default pure-Rust GEDK build (zero Rattle dependency) with all Bucket A optimizations backported |

### Evidence rules

[`../rattlecage/BACKPORT.md`](../rattlecage/BACKPORT.md) §2.7 (constants and LUTs), §3 (_red_ tests, planted bugs, two references) and §4 (configurations, inputs, complete cost) apply to ports as written. For an original synth, apply them with the frozen first engine as the previous implementation.

### Required verification before timing

1. Run the deterministic _parity_ harness on the three GEDK builds against the frozen _oracle_:
   - Regime A: `0` LSB difference across every output and long-horizon window.
   - Regime B: `cmp` exits `0` (`0` differing bytes across all rendered samples, features, state dumps, and meters, on non-contracted builds).
   - Regime C: max absolute/ULP error `≤ ε`, `0` NaNs/Infs, and long-horizon silence/drift check passes.
   For `upstream-shipped`, record its max difference from the _oracle_ instead of gating on it: a `-ffast-math` or dispatched-SIMD build legitimately differs.
2. Record raw per-round timings (`timings.csv`) and machine/compiler/git-commit metadata (`run.json`).
3. Summarize in `FLOW_LEDGER.md` with per-kernel and end-to-end tables (speedup vs `upstream-shipped` as headline, vs `gedk-rust-orig` as port gain, backport capture %, and Bucket B gap attribution).
