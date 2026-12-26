# Portable Rattle DSP Proof Collection (`rattle_dsp_proofs`)

This directory is a standalone Bazel module (`module(name = "rattle_dsp_proofs")`) holding reusable, general-purpose Rattle DSP kernels, AnTT specs, and 0-axiom proofs under the [MIT License](../LICENSE). Library-specific proofs stay in each library's fork (`~/code/rattle-scratchpad/<FORK>/rattle_opt/`); general primitives shared across libraries live here.

> **Copyleft boundary:** Never copy code, specs, constants, comments, or test vectors from a GPL, LGPL, AGPL, or MPL repository into `proofs/dsp_core/`. Additions must be cleanroom math / IEEE-754 / permissive work with provenance recorded per [docs/dsp/LICENSING.md](../docs/dsp/LICENSING.md) and [`rattlecage-copyleft`](../skills/rattlecage-copyleft/SKILL.md).

## Packages

| Package | Contents |
|---|---|
| `//dsp_core` | Proved scalar/AVX2/AVX-512 binary32 & binary64 arithmetic, safe SIMD slice load/store helpers (`load/store_{f64x4,f32x8,u32x8,u64x4}`), total `sqrt64_total`, complex multiply/CMAC/conjugate/magnitude, unfused & FMA FIR MAC and fused 3D/4D dot (`Dot`, `DotLanes`, `DotAlgebra`), CSR validity (`Csr`), 30-bit/63-bit 3D Morton Z-order encoding (`Morton`), magic-$2^{52}$ `floor→u32` cell-hash axis binning (`CellHash`), GF(2)$^{64}$ jump-ahead `XorShift64*` primitives (`XorShift64`), DF1/DF2/DF2T biquads, radix-2/DIT butterflies & R2C Hermitian unpack/pack, crossfade & PCM conversion, executable schedule/bit-reversal/clamp primitives, canonicalization (`Canon` incl. `lt/le/cond`), SIMD lane extraction (`SimdLanes`, `SimdLanes64`, `ComplexLanes`, `BiquadLanes`, `DotLanes`), exact algebra (`ComplexAlgebra`, `BiquadAlgebra`, `DotAlgebra`, `FftAlgebra`, `R2cFftAlgebra`, `ScheduleAlgebra`, `WaitFreeSlotAlgebra`, `CrossfadeAlgebra`, `PcmConvertAlgebra`, `ExpAlgebra`, `HypotAlgebra`), ℤ → ℚ ring embedding (`ZRing`), and the format-generic Regime C forward-error toolkit (`Near`, `Estimate`, `ErrorFloats`, `ErrorLinear`, `ErrorReals`, `ErrorExamples`). See [docs/dsp/DSP_CORE.md](../docs/dsp/DSP_CORE.md). |
| `//math_f64` | Proved binary64 AVX2+FMA SIMD transcendentals (`exp`, branchless monotonic `tanh`, overflow-safe `hypot`, `log`) with 0-ULP scalar ≡ `f64x4` parity, exporting scalar, `f64x4` core, scalar-batch, and 16-wide floor-batch entrypoints (`{exp,tanh,hypot,log}_f64_*`), deduplicated against `//dsp_core` (promoted from Kokkos, `Apache-2.0 WITH LLVM-exception`). |

The [reduction, distance, polynomial and ring catalogue](../docs/dsp/DSP_CORE.md#reductions-distances-polynomials-and-rings) covers arbitrary-length SIMD dot products, squared distance, rounded square-root minima, horizontal sums, Estrin evaluation, bulk ring operations and binary64 self-dot. It includes a cross-crate proof example and the assumptions behind the error bounds.

## Test standalone

From `proofs/` (requires x86-64 Linux with AVX2 and a built `../rattle/build/rattle`, see [building the toolchain](../README.md#building-the-toolchain)):

```sh
cd proofs
bazel test --disk_cache="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}" //dsp_core/... //math_f64/...
```

## Consume from an external fork

In `<FORK>/rattle_opt/MODULE.bazel`:

```starlark
bazel_dep(name = "rattle")
bazel_dep(name = "rattle_dsp_proofs")
```

Point Bazel at your local `rattlecage` checkout via `local_path_override` or CLI flags:

```sh
bazel test \
  --disk_cache="$HOME/.cache/rattle-bazel-disk-cache" \
  --override_module=rattle="$RATTLE_DSP/rattle" \
  --override_module=rattle_dsp_proofs="$RATTLE_DSP/proofs" \
  @rattle_dsp_proofs//dsp_core:dsp_core_test //...
```

In `<FORK>/rattle_opt/<crate>/BUILD.bazel`:

```starlark
rattle_library(
    name = "my_opt",
    deps = [
        "@rattle_dsp_proofs//dsp_core",
        "@rattle//library/std",
    ],
)
```

Rattle source (`use dsp_core::{...};`) and AnTT imports (`from Rattle.dsp_core.specs...`) stay identical across repos.
