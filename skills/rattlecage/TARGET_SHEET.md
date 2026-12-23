# Target Sheet & Cross-Platform Verification Reference

Read this file at Step 1 (authoring `rattle_opt/TARGET_SHEET.md`) and Step 4 (running cross-target, stack-frame, and linked-hardware checks).

Every target claim, exactness claim, and benchmark must trace directly to a build configuration recorded in `rattle_opt/TARGET_SHEET.md` and executed by `rattle_opt/scripts/check.sh` (or a linked remote machine).

---

## 1. Required `TARGET_SHEET.md` sections

Create `rattle_opt/TARGET_SHEET.md` before writing proofs or patches. Fill every section from the repo's actual files (`CONTRIBUTING.md`, `.github/workflows/`, `CMakeLists.txt`, `CMakePresets.json`, `Cargo.toml`, `meson.build`, distro packaging):

1. **Repository & upstream policy**
   - Upstream URL, fork URL, **root license and per-file SPDX/license headers** of every target file and included header (plus any optional copyleft build flags such as `-D*_GPL` or FFTW; if any copyleft or unclear license applies, complete the `License & Copyleft Boundary` block from [`rattlecage-copyleft`](../rattlecage-copyleft/SKILL.md)), **PR base branch** (e.g. `develop` vs `main`), branch prefixes, formatter + pinned version, compiler warning gates (`-Werror=shadow`, etc.), sanitizer presets, AI policy, changelog & authorship requirements, regression guards.
2. **Intended execution environments & build matrix**
   - Table with columns: `Target / Preset | Hot-Path Backend | Compiler / Arch | Default FP Contraction | Stack Constraints | Verification Method (native / emulated / linked hardware)`.
   - Explicitly inspect whether default desktop builds dispatch to external BLAS/LAPACK (Apple Accelerate, OpenBLAS, MKL), hand-tuned SIMD (NEON/AVX2/AVX-512), or the portable scalar path (WASM, embedded, `-DUSE_LAPACK=OFF`).
3. **Shipped-build impact truth table**
   - Name exactly which targets execute each file you plan to touch, and which targets bypass it. Never claim end-to-end gains on a backend that bypasses your code.
4. **Numerical & cross-backend API contract**
   - Regime A / B / C, plus any cross-backend API differences (e.g. `matinv` returning positive `info` under LAPACK vs `-1` internally; `m <= 0` edge cases).
   - Under Regime B, explicitly distinguish `-ffp-contract=off` (0 ULP) from default compiler FP contraction (`-ffp-contract=on` on Apple Clang / arm64).
5. **Stack frame budget**
   - Baseline stack usage of touched functions (`gcc -fstack-usage`), caller stack constraints (e.g. embedded threads, WASM stack size), and hard/warn thresholds.
6. **Role of Rattle on each target**
   - x86-64 Linux: proved Rattle kernels + direct C FFI oracle/ceiling.
   - ARM64 / macOS / WASM / MCU: native-language backport ships; Rattle is x86-64 reference only.

---

## 2. Two-tier stack frame audit (`gcc -fstack-usage`)

Run `gcc -O3 -std=c11 -fstack-usage -c` on every modified C/C++ translation unit at baseline (`pre`) and candidate (`cand`), parsing the generated `.su` files:

- **Hard fail:**
  - Any function whose stack frame grows by **`> 32 KB`**, OR
  - Any high-level wrapper / estimation entry point whose real-world problem sizes commonly exceed a fixed stack-scratch cutoff (e.g., `filter`, `filter_`, `smoother` in GNSS where `n > 32`) exceeding **`4 KB`**.
- **Explicit review warning (`WARN`):**
  - Any function whose stack frame grows by **`> 8 KB`**. Must verify that the stack fast path is actually hit in real workloads and that worst-case nested call depth stays well within caller thread stacks.

Pattern (see `MRTKLIB/rattle_opt/scripts/check_pilot.sh` §6):

```sh
gcc -O3 -std=c11 -Iinclude -fstack-usage -c src/foo.c -o /tmp/foo.o
cat /tmp/foo.su
```

---

## 3. Local cross-architecture emulation (`zig cc` + `qemu-aarch64-static`)

On an x86-64 Linux host without local ARM hardware, use `zig cc` (Clang/LLVM cross-compiler) + `qemu-aarch64-static` to catch **ARM64 Clang FP contraction** (`fmadd`) and endianness/ABI issues **before** opening a PR:

```sh
# 1. Default ARM64 Clang flags (FP contraction ON — reproduces Apple Clang arm64 FMA!)
zig cc -target aarch64-linux-musl -O3 -std=c11 -fno-fast-math \
    -Iinclude parity_harness.c src/foo.c -lm -o build/arm64_default

# 2. Strict non-contracted ARM64 flags (must be 0 ULP under Regime B)
zig cc -target aarch64-linux-musl -O3 -std=c11 -fno-fast-math -ffp-contract=off \
    -Iinclude parity_harness.c src/foo.c -lm -o build/arm64_nocontract

# 3. Execute baseline (--dump) and candidate (--compare) under QEMU user-mode emulation
qemu-aarch64-static build/base_default    --dump    build/ref_default.bin
qemu-aarch64-static build/cand_default    --compare build/ref_default.bin
qemu-aarch64-static build/base_nocontract --dump    build/ref_nocontract.bin
qemu-aarch64-static build/cand_nocontract --compare build/ref_nocontract.bin
```

For libraries shipping WebAssembly (`wasm32`), also run a compile check:

```sh
zig cc -target wasm32-wasi -O3 -std=c11 -fno-fast-math -Iinclude -c src/foo.c -o build/foo.wasm.o
```

**Rule:** QEMU emulation verifies **correctness and FP-contraction behavior only**. Never measure or report timing/speedups under QEMU.

---

## 4. Real ARM / macOS hardware testing via T3 Connect

When `TARGET_SHEET.md` includes Apple Silicon (macOS / Apple Clang / Apple Accelerate) or ARM Linux (Raspberry Pi / Cortex-A), check for linked real hardware before finishing Step 4:

1. Call `t3_environment_links` to list reachable linked machines (e.g. a MacBook Air or Raspberry Pi) and obtain its `environmentId`.
2. Call `orchestrator_capabilities({ environmentId })` to check available models on that host, and `t3_project_list({ environmentId })` to select a valid `projectId` (or use `t3_project_clone` + `t3_project_create` if setting up a persistent checkout of the fork there).
3. Dispatch a bounded, non-destructive verification & benchmark task via `delegate_task`:
   - Pass `target: { environmentId, projectId, providerInstanceId, model, options }`.
   - Run all temporary builds in `/tmp/<slug>-hw-check` (and delete `/tmp/<slug>-hw-check` afterward) so the host's other checkouts stay untouched.
   - Require the child to return:
     - Exact hardware & compiler identity (`uname -m`, `sysctl -n machdep.cpu.brand_string` or `/proc/cpuinfo`, `clang --version` / `gcc --version`)
     - Exact backend detected (e.g. `Matrix backend: LAPACK/BLAS (...Accelerate...)` vs `internal LU`) and `ctest` / unit test pass counts on **both** backends
     - Real hardware median timings (≥ 20 rounds after warm-up) comparing pre-patch vs backport on every relevant backend
     - Exact bit-diff & `max_abs` table under default flags vs `-ffp-contract=off`.
4. Record the remote machine's exact hardware label, compiler version, and measured results in `rattle_opt/FLOW_LEDGER.md`. If no ARM machine is linked/reachable, state plainly in `FLOW_LEDGER.md` and any upstream post that ARM was checked for correctness via `zig cc` + `qemu-aarch64-static` only, with no ARM speed claims.
