# Native-Language Backport & Multi-Target Verification Reference

Read this file at Step 4 (`stage: backport`) before modifying the target library's own source files.

The goal of the backport stage is to transfer every sound, portable algorithmic, layout, and vectorization discovery made in Rattle back into the **library's own language** (C, C++, Rust, Python/C-ext, etc.) with **zero Rattle dependencies**, while verifying every build backend and execution environment recorded in `rattle_opt/TARGET_SHEET.md`.

> Remember: Rattle proofs cover the x86-64 Linux kernels under `rattle_opt/` only — **never** call a C, C++, or Rust backport "formally verified".

---

## 1. Optimization triage taxonomy

Classify every kept optimization from `rattle_opt/FLOW_LEDGER.md` into Bucket A or Bucket B before writing native code:

### Bucket A — Backportable to the library's native language

| Optimization class | C / C++ realization | Rust realization | Parity & target guardrails |
|---|---|---|---|
| **Algorithmic & blocking upgrades** (4×4 register-blocked matmul, 4-RHS back-substitution, radix/butterfly restructure, state-space / Lookahead-K) | Clean C99/C11 or C++ helpers with `restrict` / contiguous inner loops | Safe slice loops / `chunks_exact` | Preserve exact summation order for Regime B (`-ffp-contract=off`); audit ARM64 default FP contraction |
| **Row-major / SoA scratch & transposition** | Transposed scratch buffers with unit-stride inner loops (`restrict` pointers) | Contiguous per-lane arrays / `Vec<T>` | Check stack usage via `gcc -fstack-usage`; fall back to heap above cutoff |
| **Small bounded stack scratch** | Fixed stack buffer below cutoff `n <= N_STACK` with heap fallback above | Small stack arrays `[T; N]` with heap fallback | **Verify real-world hit rate**; never bloat wrapper frames (`filter`, `smoother`) when real workloads exceed cutoff |
| **Precomputed LUTs & hoisted invariants** | Precompute once in plan/init struct; hoist loop-invariant loads | Precompute in `Plan::new` | Must match exact bit-level formula |
| **Power-of-2 bitmask rings & exact fixed-point** | `idx & (cap - 1)`, `int64_t` Q-format accumulators | `idx & (cap - 1)`, `i64` accumulators | Verify no signed overflow (UBSan clean in C/C++) |
| **Vectorization** | Auto-vectorizable unit-stride loops first; arch-gated intrinsics only if upstream accepts them and fallback exists | `chunks_exact(N)` first; `is_x86_feature_detected!` / NEON behind `#[cfg]` | Guard behind target feature detection; keep scalar path exact and clean |

### Bucket B — Rattle-only (proof-gated or backend-specific)

Document explicitly in `rattle_opt/FLOW_LEDGER.md` and do not force into upstream code:
- Proof-discharged bounds-check / `NotNan` / `IsFinite` guard elimination where the native language would need unverified `unsafe` or UB assumptions.
- Zero-axiom verified AVX-512 `asm fn` kernels (EVEX `{k}` opmasks / register-pinned 32-`zmm` loops).
- Machine-code functional refinement verdicts (`x86-model`) themselves.

---

## 2. Native-language backport guardrails

1. **Zero Rattle coupling on PR branches.** Upstream source files must compile with the library's own build system alone (`cmake`, `cargo`, `meson`, `make`) with zero Rattle headers, Bazel files, or `.so` libraries. Keep `rattle_opt/` strictly on branch `rattle-opt`.
2. **Match upstream language standard & style.** Respect the exact C/C++/Rust edition (`-std=c99`/`-std=c11`, C++17/20, `no_std`, MSRV), `const`-correctness, `extern "C"`, and formatter (`clang-format --dry-run --Werror`, `cargo fmt --check`).
3. **Zero sanitizer or warning regressions.** Pass the project's warning gate (e.g. `-Wall -Wextra -Wshadow -Werror=conditional-uninitialized`) and ASan+UBSan (`-fsanitize=address,undefined`) on all modified code and new regression tests.
4. **Dual-backend API & test parity.** When the project has multiple backends (e.g. LAPACK/Accelerate/OpenBLAS vs internal LU, SIMD vs scalar), run the full test suite on **every** backend and make new unit tests valid on all of them (e.g. `assert(matinv(a, n) != 0)`, never assuming internal-only error codes like `-1`).
5. **Scope exactness claims honestly.** Under Regime B, verify `0 ULP` with `-ffp-contract=off` AND inspect default Clang/arm64 contraction behavior (`zig cc -target aarch64-linux-musl` + `qemu-aarch64-static`, plus linked Apple Silicon Mac when reachable). Revert tiny micro-optimizations (like `ecef2pos` `dot(r, r, 2)` inlining) whose FP contraction drift outweighs their gain.
6. **Stack frame discipline.** Run `gcc -O3 -fstack-usage` against baseline on every modified C/C++ file. Never leave unused multi-KB stack buffers in wrapper functions.

---

## 3. Multi-arm pinned benchmark protocol

Measure on a pinned CPU core (`taskset -c 0` on Linux; quiet wall-clock/monotonic medians on macOS) over at least **20 rounds** after warm-up, comparing all relevant arms on identical deterministic inputs:

| Arm | What it measures |
|---|---|
| `upstream-shipped` (pre-patch) | Unmodified upstream code built with its default flags on the target backend (e.g. internal LU, or LAPACK/Accelerate/OpenBLAS when comparing default builds) |
| `native-backport` | Your clean native-language patch built with identical compiler & flags |
| `rattle-base` (FFI, x86-64 Linux) | Proved scalar Rattle kernels called via `lib<slug>_rattle.so` |
| `rattle-opt` (FFI, x86-64 Linux) | Proved AVX2/SIMD Rattle kernels called via `lib<slug>_rattle.so` (reference ceiling) |
| `alt-backend` (if applicable) | Alternate shipped backend (e.g., `LAPACK=ON` / Apple Accelerate / OpenBLAS) so end-to-end vs backend-specific impact is transparent |

Record in `rattle_opt/FLOW_LEDGER.md`:
- Per-kernel and subtotal median timings (µs or ns), speedup vs `upstream-shipped`, and backport capture % of `rattle-opt`.
- Exact machine, OS, CPU model, compiler version, compile flags, and backend for **every** table — never mix Linux x86-64 and Apple Silicon numbers in one unlabeled column.
- Explicit attribution of any remaining `rattle-opt` vs `native-backport` gap (Bucket B mechanism or `objdump -d` evidence).
