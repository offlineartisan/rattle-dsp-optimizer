#!/usr/bin/env bash
set -euo pipefail

# Self-contained bug-reproduction demo for rattlecage.
# Clones four upstream DSP repositories over HTTPS at pinned pre-fix commits,
# compiles small drivers against the real upstream headers/sources, verifies
# each bug before patching, applies the fix patch, and verifies the fix passes.
# Requires only git, a C/C++ compiler, and optionally rustc (no Rattle compiler).
#
# Environment variables:
#   DEMO_WORK      Optional directory for clones/builds (never deleted by this script).
#   DEMO_SKIP_X86  Set to 1 to skip x86-64 SSE2 checks (for testing non-x86 behavior).
#   DEMO_ARCH      Override detected uname -m (e.g. DEMO_ARCH=arm64).
#   DEMO_SKIP_RUST Set to 1 to skip optional Rust checks.
#   CC / CXX       Override C / C++ compilers.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DRIVERS_DIR="$SCRIPT_DIR/drivers"
PATCHES_DIR="$SCRIPT_DIR/patches"

CYCFI_Q_URL="https://github.com/cycfi/q.git"
CYCFI_Q_SHA="44e86296bbe0dc041cae0cd23bbccd9c5456ee66"
CYCFI_INFRA_URL="https://github.com/cycfi/infra.git"
CYCFI_INFRA_SHA="31fda36b1cf7729825dc9d78dc3f0b34f4ee4ef0"

SIGNALSMITH_URL="https://github.com/Signalsmith-Audio/dsp.git"
SIGNALSMITH_SHA="ca390d28c41ea5108a528e2e81faa4088f2f8ac8"

MINIAUDIO_URL="https://github.com/mackron/miniaudio.git"
MINIAUDIO_SHA="65c1fd32a5b89aa821eb4c50af189deacb5b7062"

DASP_URL="https://github.com/RustAudio/dasp.git"
DASP_SHA="d0892971a3b72dee9b3ff0d16f94b0962605e858"

die() {
    printf 'ERROR: %s\n' "$*" >&2
    exit 1
}

pick_tool() {
    local candidate
    for candidate in "$@"; do
        if [ -n "$candidate" ] && command -v "$candidate" >/dev/null 2>&1; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done
    return 1
}

QUICK=0
case "$#" in
    0) ;;
    1) case "$1" in
        --quick) QUICK=1 ;;
        -h|--help) echo "Usage: ./demo/run.sh [--quick]  (--quick runs only cycfi/q)"; exit 0 ;;
        *) die "Usage: ./demo/run.sh [--quick]" ;;
    esac ;;
    *) die "Usage: ./demo/run.sh [--quick]" ;;
esac

command -v git >/dev/null 2>&1 || die "git is required"
CC_BIN="not used"
CXX_BIN="$(pick_tool "${CXX:-}" c++ g++ clang++)" || die "a C++ compiler (c++, g++, or clang++) is required"
RUSTC_BIN=""
if [ "$QUICK" -eq 0 ] && [ "${DEMO_SKIP_RUST:-0}" != "1" ] && command -v rustc >/dev/null 2>&1; then
    RUSTC_BIN="$(command -v rustc)"
fi

HOST_ARCH="$(uname -m)"
EFFECTIVE_ARCH="${DEMO_ARCH:-$HOST_ARCH}"
RUN_X86=1
X86_SKIP_REASON=""
if [ "${DEMO_SKIP_X86:-0}" = "1" ]; then
    RUN_X86=0
    X86_SKIP_REASON="DEMO_SKIP_X86=1"
elif [ "$EFFECTIVE_ARCH" != "x86_64" ] && [ "$EFFECTIVE_ARCH" != "amd64" ]; then
    RUN_X86=0
    X86_SKIP_REASON="arch=$EFFECTIVE_ARCH (needs x86_64)"
fi

if [ "$QUICK" -eq 0 ] && [ "$RUN_X86" -eq 1 ]; then
    CC_BIN="$(pick_tool "${CC:-}" cc gcc clang)" || die "the SSE2 demo needs a C compiler"
fi

# Never delete a directory this script did not create.
CREATED_WORK=0
WORK=""
RUN_DIR=""
if [ -n "${DEMO_WORK:-}" ]; then
    if [ ! -d "$DEMO_WORK" ]; then
        mkdir -p "$DEMO_WORK"
    fi
    WORK="$(cd "$DEMO_WORK" && pwd)"
    RUN_DIR="$(mktemp -d "$WORK/rattle-demo.XXXXXX")"
else
    WORK="$(mktemp -d)"
    CREATED_WORK=1
    RUN_DIR="$WORK"
fi

cleanup() {
    if [ "$CREATED_WORK" -eq 1 ] && [ -n "$WORK" ]; then
        rm -rf "$WORK"
    fi
}
trap cleanup EXIT

mkdir -p "$RUN_DIR/tmp" "$RUN_DIR/bin"
export TMPDIR="$RUN_DIR/tmp"
export ASAN_OPTIONS="${ASAN_OPTIONS:-detect_leaks=0}"

fetch_pinned() {
    local dest="$1"
    local url="$2"
    local sha="$3"
    local got_sha
    local fetch_opts=(--depth 1)

    mkdir -p "$dest"
    git init -q "$dest"
    git -C "$dest" remote add origin "$url"
    # The envelope check needs just the headers. Skip the upstream audio archive.
    if [ -n "${4:-}" ] && git -C "$dest" sparse-checkout set --cone "$4" 2>/dev/null; then
        fetch_opts+=(--filter=blob:none)
    fi
    git -C "$dest" fetch -q "${fetch_opts[@]}" origin "$sha" ||
        die "Could not fetch $url. Check GitHub access or run ./start offline."
    git -C "$dest" checkout -q FETCH_HEAD
    got_sha="$(git -C "$dest" rev-parse HEAD)"
    if [ "$got_sha" != "$sha" ]; then
        die "expected $url at $sha, got $got_sha"
    fi
}

apply_git_patch() {
    local repo_dir="$1"
    local patch_file="$2"
    git -C "$repo_dir" apply --check "$patch_file"
    git -C "$repo_dir" apply "$patch_file"
}

declare -a SUMMARY_ROWS=()
add_summary() {
    SUMMARY_ROWS+=("$1|$2|$3|$4|$5")
}

RUSTC_LABEL="not used"
if [ -n "$RUSTC_BIN" ]; then
    RUSTC_LABEL="$(basename "$RUSTC_BIN")"
fi
printf 'rattlecage self-contained bug demo (no Rattle compiler required)\n'
printf 'Host arch: %s (effective: %s) | CC: %s | CXX: %s | rustc: %s\n' \
    "$HOST_ARCH" "$EFFECTIVE_ARCH" "$CC_BIN" "$CXX_BIN" "$RUSTC_LABEL"
if [ "$CREATED_WORK" -eq 0 ]; then
    printf 'Work dir (preserved): %s\n' "$RUN_DIR"
else
    printf 'Work dir (temporary): %s\n' "$RUN_DIR"
fi
printf '\n'

# ---------------------------------------------------------------------------
# 1. cycfi/q (PR #110, merged) -- portable C++20
# ---------------------------------------------------------------------------
CASES=4
if [ "$QUICK" -eq 1 ]; then CASES=1; fi
printf '[1/%d] cycfi/q (PR #110, merged) -- envelope follower fast_exp3 blow-up\n' "$CASES"
printf '  Cloning cycfi/q@%s and cycfi/infra@%s...\n' "${CYCFI_Q_SHA:0:12}" "${CYCFI_INFRA_SHA:0:12}"
Q_DIR="$RUN_DIR/cycfi_q"
INFRA_DIR="$RUN_DIR/cycfi_infra"
fetch_pinned "$Q_DIR" "$CYCFI_Q_URL" "$CYCFI_Q_SHA" q_lib/include
fetch_pinned "$INFRA_DIR" "$CYCFI_INFRA_URL" "$CYCFI_INFRA_SHA" include

printf '  Before fix (real q_lib/include/q/fx/envelope.hpp):\n'
"$CXX_BIN" -std=c++20 -O2 \
    -I"$Q_DIR/q_lib/include" -I"$INFRA_DIR/include" \
    "$DRIVERS_DIR/repro_cycfi_q.cpp" -lm -o "$RUN_DIR/bin/repro_cycfi_q_before"
Q_BEFORE_OUT="$("$RUN_DIR/bin/repro_cycfi_q_before" --expect-bug)"
printf '%s\n' "$Q_BEFORE_OUT"
grep -q "7.54x overshoot" <<< "$Q_BEFORE_OUT" || die "cycfi/q before output missing 7.54x overshoot"
grep -q "negative envelope" <<< "$Q_BEFORE_OUT" || die "cycfi/q before output missing negative envelope"
grep -q "sample 47" <<< "$Q_BEFORE_OUT" || die "cycfi/q before output missing sample 47 blow-up"

apply_git_patch "$Q_DIR" "$PATCHES_DIR/cycfi_q_pr110.patch"
printf '  After fix (PR #110 patch applied):\n'
"$CXX_BIN" -std=c++20 -O2 \
    -I"$Q_DIR/q_lib/include" -I"$INFRA_DIR/include" \
    "$DRIVERS_DIR/repro_cycfi_q.cpp" -lm -o "$RUN_DIR/bin/repro_cycfi_q_after"
Q_AFTER_OUT="$("$RUN_DIR/bin/repro_cycfi_q_after" --expect-fixed)"
printf '%s\n' "$Q_AFTER_OUT"
grep -q "finite, in \[0, 0.5\]" <<< "$Q_AFTER_OUT" || die "cycfi/q after output failed range check"
add_summary "cycfi/q (#110)" "${CYCFI_Q_SHA:0:12}" "7.54x spike, -inf @47" "finite in [0, 0.5]" "PASS"
printf '\n'

if [ -n "${DEMO_WORK:-}" ]; then
    # Capture the same 60-sample step response used by the offline walkthrough.
    "$RUN_DIR/bin/repro_cycfi_q_before" --samples > "$RUN_DIR/tmp/before"
    "$RUN_DIR/bin/repro_cycfi_q_after" --samples > "$RUN_DIR/tmp/after"
    paste -d, "$RUN_DIR/tmp/before" "$RUN_DIR/tmp/after" > "$RUN_DIR/envelope.csv"
    printf 'Before and after samples saved to %s/envelope.csv\n' "$RUN_DIR"
fi

if [ "$QUICK" -eq 1 ]; then
    printf 'PASS  cycfi/q #110 reproduced and fixed in C++. Run ./start install to try the skills.\n'
    exit 0
fi

# ---------------------------------------------------------------------------
# 2. Signalsmith-Audio/dsp (PR #2) -- portable C++11 + AddressSanitizer
# ---------------------------------------------------------------------------
printf '[2/4] Signalsmith-Audio/dsp (PR #2) -- Hadamard non-pow2 OOB (ASan) + 50%% energy loss\n'
printf '  Cloning Signalsmith-Audio/dsp@%s...\n' "${SIGNALSMITH_SHA:0:12}"
SS_DIR="$RUN_DIR/signalsmith_dsp"
fetch_pinned "$SS_DIR" "$SIGNALSMITH_URL" "$SIGNALSMITH_SHA"

printf '  Before fix (real mix.h):\n'
"$CXX_BIN" -std=c++11 -O1 -g -I"$SS_DIR" \
    "$DRIVERS_DIR/repro_signalsmith_static.cpp" -lm -o "$RUN_DIR/bin/repro_ss_static_before"
SS_STATIC_OUT="$("$RUN_DIR/bin/repro_ss_static_before")"
printf '%s\n' "$SS_STATIC_OUT"
grep -q "50.0% lost" <<< "$SS_STATIC_OUT" || die "Signalsmith static before output missing 50.0% loss"

"$CXX_BIN" -std=c++11 -O1 -g -fsanitize=address -I"$SS_DIR" \
    "$DRIVERS_DIR/repro_signalsmith_asan.cpp" -lm -o "$RUN_DIR/bin/repro_ss_asan_before"
set +e
SS_ASAN_OUT="$("$RUN_DIR/bin/repro_ss_asan_before" --trigger-oob 2>&1)"
SS_ASAN_RC=$?
set -e
if [ "$SS_ASAN_RC" -eq 0 ]; then
    die "Signalsmith ASan reproducer unexpectedly exited 0 on dynamic Hadamard(3)"
fi
grep -q "AddressSanitizer: heap-buffer-overflow" <<< "$SS_ASAN_OUT" \
    || die "Signalsmith ASan output missing heap-buffer-overflow"
grep -q "mix.h" <<< "$SS_ASAN_OUT" \
    || die "Signalsmith ASan stack trace did not reference mix.h"
SS_ASAN_SUMMARY="$(grep -m1 "SUMMARY: AddressSanitizer" <<< "$SS_ASAN_OUT" || grep -m1 "heap-buffer-overflow" <<< "$SS_ASAN_OUT")"
printf '  %s\n' "$SS_ASAN_SUMMARY"

apply_git_patch "$SS_DIR" "$PATCHES_DIR/signalsmith_dsp_pr2.patch"
printf '  After fix (PR #2 patch applied):\n'
if "$CXX_BIN" -std=c++11 -fsyntax-only -I"$SS_DIR" \
    "$DRIVERS_DIR/repro_signalsmith_static.cpp" 2>"$RUN_DIR/tmp/ss_static_after.err"; then
    die "patched Signalsmith static Hadamard<float, 3> unexpectedly compiled"
fi
grep -q "power of 2" "$RUN_DIR/tmp/ss_static_after.err" \
    || die "patched Signalsmith static_assert error did not mention 'power of 2'"
printf '  static Hadamard<float, 3>: rejected at compile time (power of 2 static_assert)\n'

# Verify standalone mix.h now includes <cmath> on its own.
printf '#include "mix.h"\nint main() { float v[4] = {1,2,3,4}; signalsmith::mix::Hadamard<float, 4>::inPlace(v); return 0; }\n' \
    > "$RUN_DIR/tmp/ss_standalone.cpp"
"$CXX_BIN" -std=c++11 -fsyntax-only -I"$SS_DIR" "$RUN_DIR/tmp/ss_standalone.cpp"

"$CXX_BIN" -std=c++11 -O1 -g -fsanitize=address -I"$SS_DIR" \
    "$DRIVERS_DIR/repro_signalsmith_asan.cpp" -lm -o "$RUN_DIR/bin/repro_ss_asan_after"
SS_AFTER_OUT="$("$RUN_DIR/bin/repro_ss_asan_after" --verify-fixed)"
printf '%s\n' "$SS_AFTER_OUT"
grep -q "0 OOB errors" <<< "$SS_AFTER_OUT" || die "Signalsmith after output missing 0 OOB errors"
add_summary "Signalsmith/dsp (#2)" "${SIGNALSMITH_SHA:0:12}" "ASan OOB + 50% loss" "static_assert + 0 OOB" "PASS"
printf '\n'

# ---------------------------------------------------------------------------
# 3. mackron/miniaudio (PR #1232) -- x86-64 SSE2 C
# ---------------------------------------------------------------------------
printf '[3/4] mackron/miniaudio (PR #1232) -- SSE2 f32->s16 missing [-1,1] clip & NaN wrap\n'
if [ "$RUN_X86" -eq 0 ]; then
    printf '  SKIPPED: ma_pcm_f32_to_s16__sse2 only runs on x86-64 (%s)\n' "$X86_SKIP_REASON"
    add_summary "mackron/miniaudio (#1232)" "${MINIAUDIO_SHA:0:12}" "skipped (x86-64 SSE2)" "$X86_SKIP_REASON" "SKIPPED"
else
    printf '  Cloning mackron/miniaudio@%s...\n' "${MINIAUDIO_SHA:0:12}"
    MA_DIR="$RUN_DIR/miniaudio"
    fetch_pinned "$MA_DIR" "$MINIAUDIO_URL" "$MINIAUDIO_SHA"

    printf '  Before fix (real miniaudio.h):\n'
    "$CC_BIN" -std=c11 -O3 -msse2 -I"$MA_DIR" \
        "$DRIVERS_DIR/repro_miniaudio.c" -lm -o "$RUN_DIR/bin/repro_miniaudio_before"
    MA_BEFORE_OUT="$("$RUN_DIR/bin/repro_miniaudio_before" --expect-bug)"
    printf '%s\n' "$MA_BEFORE_OUT"
    grep -q "+inf->-32768, NaN->-32768" <<< "$MA_BEFORE_OUT" \
        || die "miniaudio before output missing -32768 inversion"

    apply_git_patch "$MA_DIR" "$PATCHES_DIR/miniaudio_pr1232.patch"
    printf '  After fix (PR #1232 patch applied):\n'
    "$CC_BIN" -std=c11 -O3 -msse2 -I"$MA_DIR" \
        "$DRIVERS_DIR/repro_miniaudio.c" -lm -o "$RUN_DIR/bin/repro_miniaudio_after"
    MA_AFTER_OUT="$("$RUN_DIR/bin/repro_miniaudio_after" --expect-fixed)"
    printf '%s\n' "$MA_AFTER_OUT"
    grep -q "16/16 match clipped spec" <<< "$MA_AFTER_OUT" \
        || die "miniaudio after output did not confirm 16/16 match"
    add_summary "mackron/miniaudio (#1232)" "${MINIAUDIO_SHA:0:12}" "+inf/NaN -> -32768" "16/16 match spec" "PASS"
fi
printf '\n'

# ---------------------------------------------------------------------------
# 4. RustAudio/dasp (PR #207) -- portable Rust (optional if rustc installed)
# ---------------------------------------------------------------------------
printf '[4/4] RustAudio/dasp (PR #207) -- Bounded::get ignores self.start + no_std sqrt(+inf)\n'
if [ -z "$RUSTC_BIN" ]; then
    SKIP_RUST_REASON="rustc not found"
    if [ "${DEMO_SKIP_RUST:-0}" = "1" ]; then
        SKIP_RUST_REASON="DEMO_SKIP_RUST=1"
    fi
    printf '  SKIPPED: optional Rust check (%s)\n' "$SKIP_RUST_REASON"
    add_summary "RustAudio/dasp (#207)" "${DASP_SHA:0:12}" "skipped (optional)" "$SKIP_RUST_REASON" "SKIPPED"
else
    printf '  Cloning RustAudio/dasp@%s...\n' "${DASP_SHA:0:12}"
    DASP_DIR="$RUN_DIR/dasp"
    fetch_pinned "$DASP_DIR" "$DASP_URL" "$DASP_SHA"
    cp "$DRIVERS_DIR/repro_dasp_ring.rs" "$DASP_DIR/repro_dasp_ring.rs"
    cp "$DRIVERS_DIR/repro_dasp_ops.rs" "$DASP_DIR/repro_dasp_ops.rs"

    printf '  Before fix (real dasp_ring_buffer/src/lib.rs & dasp_sample/src/ops.rs):\n'
    "$RUSTC_BIN" -A warnings --edition=2018 --cfg 'feature="std"' \
        "$DASP_DIR/repro_dasp_ring.rs" -o "$RUN_DIR/bin/repro_dasp_ring_before"
    DASP_RING_BEFORE="$("$RUN_DIR/bin/repro_dasp_ring_before" --expect-bug)"
    printf '%s\n' "$DASP_RING_BEFORE"
    grep -q "get()=\[50, 20, 30, 40\]" <<< "$DASP_RING_BEFORE" \
        || die "dasp ring before output missing wrong push-wrap order"
    grep -q "get()=\[10, 20, 30\]" <<< "$DASP_RING_BEFORE" \
        || die "dasp ring before output missing stale popped element"

    "$RUSTC_BIN" -A warnings --edition=2018 \
        "$DASP_DIR/repro_dasp_ops.rs" -o "$RUN_DIR/bin/repro_dasp_ops_before"
    DASP_OPS_BEFORE="$("$RUN_DIR/bin/repro_dasp_ops_before" --expect-bug)"
    printf '%s\n' "$DASP_OPS_BEFORE"
    grep -q "f32=NaN, f64=NaN" <<< "$DASP_OPS_BEFORE" \
        || die "dasp ops before output missing sqrt(+inf)=NaN"

    apply_git_patch "$DASP_DIR" "$PATCHES_DIR/dasp_pr207.patch"
    printf '  After fix (PR #207 patch applied):\n'
    "$RUSTC_BIN" -A warnings --edition=2018 --cfg 'feature="std"' \
        "$DASP_DIR/repro_dasp_ring.rs" -o "$RUN_DIR/bin/repro_dasp_ring_after"
    DASP_RING_AFTER="$("$RUN_DIR/bin/repro_dasp_ring_after" --expect-fixed)"
    printf '%s\n' "$DASP_RING_AFTER"
    grep -q "get()==iter()==\[20, 30, 40, 50\]" <<< "$DASP_RING_AFTER" \
        || die "dasp ring after output failed parity check"

    "$RUSTC_BIN" -A warnings --edition=2018 \
        "$DASP_DIR/repro_dasp_ops.rs" -o "$RUN_DIR/bin/repro_dasp_ops_after"
    DASP_OPS_AFTER="$("$RUN_DIR/bin/repro_dasp_ops_after" --expect-fixed)"
    printf '%s\n' "$DASP_OPS_AFTER"
    grep -q "f32=inf, f64=inf" <<< "$DASP_OPS_AFTER" \
        || die "dasp ops after output missing sqrt(+inf)=inf"
    add_summary "RustAudio/dasp (#207)" "${DASP_SHA:0:12}" "stale get + sqrt=NaN" "get==iter + sqrt=inf" "PASS"
fi
printf '\n'

# ---------------------------------------------------------------------------
# Summary Table
# ---------------------------------------------------------------------------
printf 'Summary\n'
printf '%-26s  %-12s  %-22s  %-26s  %s\n' "Case" "Pinned SHA" "Before Fix" "After Fix" "Result"
printf '%-26s  %-12s  %-22s  %-26s  %s\n' \
    "--------------------------" "------------" "----------------------" "--------------------------" "-------"
for row in "${SUMMARY_ROWS[@]}"; do
    IFS='|' read -r col_case col_sha col_before col_after col_res <<< "$row"
    printf '%-26s  %-12s  %-22s  %-26s  %s\n' "$col_case" "$col_sha" "$col_before" "$col_after" "$col_res"
done
