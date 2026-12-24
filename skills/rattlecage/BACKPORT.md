# Native-Language Backport & Multi-Target Verification Reference

Read this file at Step 4 (`stage: backport`) before modifying the target library's own source files, and §5 again whenever two or more branches or PRs are in flight.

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
| **Precomputed LUTs & hoisted invariants** | Precompute once in plan/init struct; hoist loop-invariant loads | Precompute in `Plan::new` | Must match exact bit-level formula; generate from a script (§2.7) |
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
7. **Every numerical constant has a derivation.** For each magic number, shift, iteration count and LUT, write in a source comment or `FLOW_LEDGER.md`:
   - the formula it comes from and the input range it holds for
   - the largest intermediate value, including the rounding addend, against the limit of its type on the narrowest target ABI
   - the error bound with every rounding step counted (table quantization, truncated shifts, final rounding)

   Generate each LUT from a small script kept beside the tests or in the patch, and have a check regenerate the table and compare every entry. Write clamps into the formula: a published `libfixmath` table formula gave 256 for a last entry that is stored as 255.

---

## 3. Tests that go _red_

### Correctness fixes come first and travel alone

A **correctness fix** changes an output that was wrong. An **optimization** leaves every output inside the Step 1 _contract_. When one edit does both, split it. For each defect, wherever in the workflow you found it:

1. Write a regression test in the library's own test suite and run it on **unmodified upstream**. It must go _red_ for the reason you claim. Save the failing output in `FLOW_LEDGER.md`.
2. Apply the fix as its own commit on its own topic branch, and run the same test to green.
3. Rebase the optimization onto the fix and refreeze the _oracle_ for the affected inputs, so speedups are measured against correct code.

If you cannot make the test go _red_ on upstream, you have not shown a defect. Reclassify the edit as an optimization or drop it.

### Planted-bug check for native tests

Step 3 plants bugs in the Rattle kernels. Do the same to the native patch, because a passing suite may never reach the new code. List every correction, guard, clamp, fallback branch, dispatch path and constant the patch adds or relies on. For each one, remove or corrupt it, confirm that the library's **own** suite goes _red_, and restore it. Where the suite stays green, add the input that catches it. Record each mutation and the test that caught it.

Choose inputs from the algorithm rather than at random: values just below and above each branch or correction threshold, the largest size each stage supports, and inputs that leave a non-zero remainder. These survived our own `libfixmath` suites: deleting the final `r--` of a Newton `sqrt`, a `log2` fraction loop tested almost only on powers of two, and an FFT branch for `stage > 14` when the tests stopped at `N = 2048`.

### Two references: compatibility and accuracy

Compare each output with both references, because they answer different questions:

| Reference | Question | Wording it supports |
|---|---|---|
| **Previous implementation** (the frozen _oracle_) | Did any output change? | "No differences found over `<inputs>` in `<configurations>`" |
| **Independent reference** (exact integer or rational arithmetic, MPFR or `mpmath`, computed without the library's code or ours) | Is each output right? | "Maximum error `<e>`; `<n>` outputs closer to the reference, `<m>` farther" |

Compare output by output. Report the number of differing outputs, the largest difference, and the raw input and all three values for the worst cases. A digest, average or tolerance check hides the individual misses that reviewers find. A result can be more accurate and still incompatible: report it as a behavior change, and let the maintainer decide.

---

## 4. Benchmark and cost protocol

### Arms

Measure on a pinned CPU core (`taskset -c 0` on Linux; quiet wall-clock/monotonic medians on macOS) over at least **20 rounds** after warm-up, comparing all relevant arms on identical deterministic inputs:

| Arm | What it measures |
|---|---|
| `upstream-shipped` (pre-patch) | Unmodified upstream code built with its default flags on the target backend (e.g. internal LU, or LAPACK/Accelerate/OpenBLAS when comparing default builds) |
| `native-backport` | Your clean native-language patch built with identical compiler & flags |
| `rattle-base` (FFI, x86-64 Linux) | Proved scalar Rattle kernels called via `lib<slug>_rattle.so` |
| `rattle-opt` (FFI, x86-64 Linux) | Proved AVX2/SIMD Rattle kernels called via `lib<slug>_rattle.so` (reference ceiling) |
| `alt-backend` (if applicable) | Alternate shipped backend (e.g., `LAPACK=ON` / Apple Accelerate / OpenBLAS) so end-to-end vs backend-specific impact is transparent |

### Configurations and inputs

Run the **default configuration first**. It is what users get, and its result is the headline. Then cover the options in `TARGET_SHEET.md` §1.3:

| Axis | Values |
|---|---|
| Caches and memoization | enabled and disabled |
| Rounding | every mode the library offers (e.g. default and `NO_ROUNDING`) |
| Inputs | a small set that repeats (cache hits), a large varied set (cache misses), and a real workload trace when one exists |
| Compiler | GCC and Clang, at the library's default flags |

Check parity in every cell. An arm that loses in any cell is a regression to fix or to state in the PR. Our `libfixmath` `log` patch was benchmarked only with caches off. In the default build it bypassed a cache and took 189 ns instead of 111 ns on repeated inputs.

### Complete cost

Measure on every target the change reaches, before and after, with the library's release flags:

| Cost | How to measure |
|---|---|
| Execution time | The arms above. On a simulated MCU, report instruction or cycle counts and label them simulated |
| Linked code size | `size` on a minimal **linked** program that calls the function. Object files omit runtime helpers |
| Runtime helpers | Diff `nm` of the two linked programs for new symbols such as `__clzsi2`, `__divdi3` or `__udivmodsi4` |
| Stack | `-fstack-usage` frames summed along the deepest call path, for the smallest and largest supported input |
| Maintenance | Lines added, new options, duplicated logic, and target-specific branches |

If a change wins on one target and loses on another, scope it to the winner. On an ATmega64, a CLZ-based `sqrt` start made the object file smaller, but the linked program grew from 662 to 682 bytes and ran about 10% more instructions.

### Record in `rattle_opt/FLOW_LEDGER.md`

- Per-kernel and subtotal median timings (µs or ns), speedup vs `upstream-shipped`, and backport capture % of `rattle-opt`.
- Exact machine, OS, CPU model, compiler version, compile flags, library configuration, input set, and backend for **every** table — never mix Linux x86-64 and Apple Silicon numbers in one unlabeled column.
- Explicit attribution of any remaining `rattle-opt` vs `native-backport` gap (Bucket B mechanism or `objdump -d` evidence).

---

## 5. Validate the complete series

Branches that pass alone can conflict, duplicate each other or undo a recent upstream fix. Do this before handoff, before staging any PR, and again after upstream moves:

1. `git fetch upstream`. Read what merged since your base and every open PR that touches the same files, ours and other people's.
2. Create a throwaway `series-check` branch from the current upstream base and merge every branch of ours that is still open, in the order we would send them.
3. Resolve overlaps in the topic branches. Keep upstream's newer fix and its regression tests, and give each helper one definition that every branch shares.
4. On the combined result, rerun the whole check script: tests in every configuration, target ABIs, parity, planted bugs, benchmarks and cost.

Our four split `libfixmath` PRs carried two versions of one CLZ helper and reintroduced a phase overflow that upstream had just fixed.

**Done when** the combined branch passes on the current upstream commit, that commit hash is in `FLOW_LEDGER.md`, and no helper is defined twice.
