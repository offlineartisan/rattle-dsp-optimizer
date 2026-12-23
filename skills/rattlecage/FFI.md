# Portable Proofs & Direct Native-Language FFI Reference

Read this file at Step 2 (`stage: rattle-base`) when scaffolding `rattle_opt/` inside a direct fork (`~/code/rattle-scratchpad/<FORK-NAME>/rattle_opt/`).

---

## 1. Consuming portable shared proofs (`@rattle_dsp_proofs//dsp_core`)

Every fork's `rattle_opt/` is its own small Bazel module consuming `@rattle` and `@rattle_dsp_proofs` from `$RATTLE_DSP` without copying `dsp_core` or any other library's code.

### `rattle_opt/MODULE.bazel`

```starlark
module(name = "<slug>_rattle_opt")

bazel_dep(name = "rattle")
local_path_override(
    module_name = "rattle",
    path = "/home/offlineartisan/rattle/rattle",
)

bazel_dep(name = "rattle_dsp_proofs")
local_path_override(
    module_name = "rattle_dsp_proofs",
    path = "/home/offlineartisan/rattle/proofs",
)

bazel_dep(name = "rules_cc", version = "0.2.18")
bazel_dep(name = "rules_rust", version = "0.74.0")
bazel_dep(name = "rules_shell", version = "0.8.0")

# Copy the pinned rust.toolchain(...) block from $RATTLE_DSP/proofs/MODULE.bazel
# (rules_rust reads toolchain configuration from the root module only).
```

On another x86-64 Linux checkout path, override without editing `MODULE.bazel`:

```sh
bazel test \
  --disk_cache="${RATTLE_BAZEL_DISK_CACHE:-$HOME/.cache/rattle-bazel-disk-cache}" \
  --override_module=rattle="$RATTLE_DSP/rattle" \
  --override_module=rattle_dsp_proofs="$RATTLE_DSP/proofs" \
  @rattle_dsp_proofs//dsp_core:dsp_core_test //...
```

### `rattle_opt/.bazelrc`

```ini
build --@rules_rust//rust/toolchain/channel=nightly
build --incompatible_strict_action_env
build --keep_going
test --test_output=errors
try-import /home/offlineartisan/rattle/rattle/user.bazelrc
try-import %workspace%/.bazelrc.local
```

> **Java note:** If Bazel fails in `@local_jdk` on a machine with `mise` Java shims, ensure `rattle/user.bazelrc` sets `build --repo_env=JAVA_HOME=/usr/lib/jvm/java-27-openjdk` (or pass `--repo_env=JAVA_HOME=...`).

### `rattle_opt/<crate>/BUILD.bazel`

```starlark
load("@rattle//bazel:rules.bzl", "rattle_library", "rattle_test")

rattle_library(
    name = "<slug>_opt",
    deps = [
        "//base:<slug>_base",
        "@rattle//library/std",
        "@rattle_dsp_proofs//dsp_core",
    ],
    visibility = ["//:__subpackages__"],
)

rattle_test(
    name = "<slug>_opt_test",
    size = "small",
    crate = ":<slug>_opt",
)
```

In `.rt` and `.antt` files, crate and module names stay identical (`use dsp_core::{...};`, `from Rattle.dsp_core.specs...`) regardless of Bazel repository name.

### Bridge target (`rattle_opt/BUILD.bazel`)

```starlark
load("@rattle//bazel:rules.bzl", "rattle_exports", "rattle_join", "rattle_library")
load("@rules_cc//cc:cc_binary.bzl", "cc_binary")

rattle_library(
    name = "<slug>_bridge",
    deps = [
        "//base:<slug>_base",
        "//opt:<slug>_opt",
        "@rattle//library/std",
    ],
)

rattle_exports(name = "exports", crate = ":<slug>_bridge")

cc_binary(
    name = "image",
    linkshared = True,
    linkopts = ["-fuse-ld=bfd"],
    tags = ["manual"],
    deps = [":exports"],
)

rattle_join(
    name = "lib<slug>_rattle.so",
    crate = ":<slug>_bridge",
    image = ":image",
    o3 = True,
    whole_program = True,
)
```

> **Important:** `rattle_join` alone skips library proofs (`//base`, `//opt`, `//:<slug>_bridge`). Always run `bazel test @rattle_dsp_proofs//dsp_core:dsp_core_test //base:... //opt:...` **and** `bazel build //:<slug>_bridge //:lib<slug>_rattle.so`.

---

## 2. Rattle C ABI rules & header generation (`rattle_opt/include/<slug>_rattle.h`)

When a Rattle bridge function is exported as `#[unsafe(no_mangle)] pub extern "C" fn ...`:

| Rattle parameter type | C ABI parameter(s) in `<slug>_rattle.h` |
|---|---|
| `u32`, `i32`, `u64`, `i64`, `usize`, `f32`, `f64` | `uint32_t`, `int32_t`, `uint64_t`, `int64_t`, `size_t`, `float`, `double` |
| `x: &[f64]` | `const double *x_ptr, size_t x_len` |
| `x: &mut [f64]` | `double *x_ptr, size_t x_len` |
| `x: &[f32]` / `&mut [f32]` | `const float *x_ptr, size_t x_len` / `float *x_ptr, size_t x_len` |
| `x: &[i16]` / `&mut [i16]` | `const int16_t *x_ptr, size_t x_len` / `int16_t *x_ptr, size_t x_len` |

Every exported header must:
- Wrap declarations in `#ifdef __cplusplus extern "C" { #endif` so both C and C++ hosts include it cleanly.
- Document every `requires` precondition (non-NULL, non-aliasing, minimum slice lengths, dimension bounds) directly above each prototype.
- Export paired `*_base` and `*_opt` functions so one native harness verifies `upstream C/C++` vs `rattle_base` vs `rattle_opt` side by side.

---

## 3. Calling `lib<slug>_rattle.so` from each host language

### C / C++

```sh
cp rattle_opt/bazel-bin/lib<slug>_rattle.so rattle_opt/build/
cc -O3 -std=c11 -fno-fast-math -ffp-contract=off -Wall -Wextra \
   -Iinclude -Irattle_opt/include \
   rattle_opt/c_harness/test_rattle_ffi.c src/<target>.c \
   -Lrattle_opt/build -Wl,-rpath,"$PWD/rattle_opt/build" -l<slug>_rattle -lm \
   -o rattle_opt/build/test_rattle_ffi
./rattle_opt/build/test_rattle_ffi
```

For C++ hosts, swap `cc -std=c11` for `c++ -std=c++17` (or the repo's C++ standard) and include `"<slug>_rattle.h"` directly.

### Rust

Link the shared object from a scratchpad-only `build.rs` (`println!("cargo:rustc-link-search=native=..."); println!("cargo:rustc-link-lib=dylib=<slug>_rattle"); println!("cargo:rustc-link-arg=-Wl,-rpath,...");`) and declare matching `unsafe extern "C"` prototypes with `(ptr, len)` pairs (passing `s.as_ptr(), s.len()`). Never add Rattle build dependencies to the library's default Cargo features or PR branch.

### Python (`ctypes`)

```python
import ctypes, numpy as np
lib = ctypes.CDLL("rattle_opt/build/lib<slug>_rattle.so")
lib.<slug>_rattle_kernel_opt.argtypes = [
    ctypes.POINTER(ctypes.c_double), ctypes.c_size_t,
    ctypes.POINTER(ctypes.c_double), ctypes.c_size_t,
]
lib.<slug>_rattle_kernel_opt.restype = ctypes.c_int32
```

Pass contiguous NumPy arrays via `arr.ctypes.data_as(ctypes.POINTER(ctypes.c_double)), arr.size` to compare Python/C-extension upstream routines directly against proved Rattle kernels.
