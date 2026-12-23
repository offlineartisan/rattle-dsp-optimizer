# rattlecage demo

The film follows one real loop from the scan to the merge. This repository holds its source and not the video, so [render it](#where-the-details-come-from) to watch it.

## What the film shows

The loop is `modwt_per` from [wavelib](https://github.com/rafat/wavelib), which [pull request #42](https://github.com/rafat/wavelib/pull/42) made faster.

| Time | What happens |
|---|---|
| 00:00 | You ask your agent to put a repo in a rattlecage. |
| 00:07 | Each block is a wavelib function, sized by its line count. The scan finds the one that takes 88% of the time. |
| 00:13 | The original reads one sample at a time and checks for wraparound twice on every read. |
| 00:19 | Its output becomes the answer key. |
| 00:22 | The cage is the proof. Every read must stay in bounds, the arithmetic can't overflow and the loop must finish. |
| 00:25 | One changed character makes the new loop read one sample too early. The proof checker refuses it. |
| 00:31 | With the bug removed, the proof passes. The kernel then computes four outputs at a time, and each one matches the answer key. |
| 00:38 | The change goes back into plain C. The proof covers the Rattle kernel only, so the C gets 4,887 checks of its own. |
| 00:46 | Both versions of the C run at their measured speeds, slowed about 22,000 times. |
| 00:52 | Three maintainers merged the work. The raised blocks are the functions each pull request changed. |

### Where the details come from

- **Sample values and check count:** [`kernel.py`](film/kernel.py) runs both versions of the loop on 32 samples and records every read. It stops the render if any output differs. The sounds in the loop scenes play the same samples.
- **Code on screen:** The windows shorten the real source. wavelib computes a second output, `cD`, in the same loop, and the film leaves it out.
- **Planted bug:** We changed `len_avg - 1` to `len_avg - 2` in the Rattle kernel and ran `bazel test`. The window shows the goal it printed. The line `7 ≤ 6` is that goal with this example's numbers filled in.
- **88% of the time:** `gprof` on wavelib before the patch. The run was `modwt` with db4, N=1024 and J=4, built with GCC 16.2.1 at `-O1`.
- **Race:** The pull request reports 200.4 µs before and 23.4 µs after for `modwt` with db4, N=1024 and J=4. We measured both on a Ryzen 9 7900X3D with GCC 16.2.1 at `-O3`.
- **4,887 checks:** These compare the new C with the original on one x86-64 Linux machine. We have not tested other architectures.
- **Repo maps:** [`repos.json`](film/repos.json) holds the function sizes at the commit before each merge.

The other two merges are [MRTKLIB #817](https://github.com/h-shiono/MRTKLIB/pull/817) and [cycfi/q #110](https://github.com/cycfi/q/pull/110). The [benchmark tables](../docs/announcement/ANNOUNCEMENT.md#merged-upstream-case-studies) give their results.

To render the film again, you need ffmpeg, the JuliaMono font and a GPU with OpenGL 3.3. Run this from the repository root:

```sh
uv run --with moderngl --with pycairo --with numpy python -m demo.film.render
```

## Recorded samples

The [sample file](envelope.csv) contains 60 rows from the [C++ driver](drivers/repro_cycfi_q.cpp). The first column records the original output and the second records the output after the [patch](patches/cycfi_q_pr110.patch). The Bash demo finds the first overflow and checks the patched range offline. To capture a fresh pair of traces, run `DEMO_WORK=/tmp/rattle-demo ./demo/run.sh --quick` and open the printed CSV path. Both demonstrations are numerical tests. Neither runs a formal proof.

## Run the upstream cases

From the repository root, choose one command.

```sh
./demo/run.sh --quick   # cycfi/q only
./demo/run.sh           # all applicable cases
```

Both commands need Bash, Git, a C++20 compiler and HTTPS access to GitHub. The full suite also needs AddressSanitizer, a C compiler for the x86-64 case and optionally `rustc`. The scripts compile and run upstream code. Use a disposable environment if you prefer to isolate it.

The script creates a temporary work directory, clones each upstream repository at a pinned pre-fix commit, builds small drivers directly against the real upstream headers or source files, verifies the exact before-fix failure, applies the patch from `demo/patches/`, rebuilds, and verifies the exact after-fix pass. When `DEMO_WORK` is unset, the temporary work directory is removed on exit.

## Cases included

| Case | Upstream PR | Pinned pre-fix SHA | Upstream source compiled | Portability |
|---|---|---|---|---|
| `cycfi/q` envelope follower instability | [cycfi/q#110](https://github.com/cycfi/q/pull/110) (merged) | `44e86296bbe0dc041cae0cd23bbccd9c5456ee66` (`cycfi/infra` `31fda36b1cf7729825dc9d78dc3f0b34f4ee4ef0`) | `q_lib/include/q/fx/envelope.hpp` | Portable C++20 |
| `Signalsmith-Audio/dsp` Hadamard OOB + energy loss | [Signalsmith-Audio/dsp#2](https://github.com/Signalsmith-Audio/dsp/pull/2) (open) | `ca390d28c41ea5108a528e2e81faa4088f2f8ac8` | `mix.h` | Portable C++11 + AddressSanitizer |
| `mackron/miniaudio` SSE2 `f32 -> s16` clip & NaN wrap | [mackron/miniaudio#1232](https://github.com/mackron/miniaudio/pull/1232) (open) | `65c1fd32a5b89aa821eb4c50af189deacb5b7062` | `miniaudio.h` | x86-64 SSE2 only |
| `RustAudio/dasp` `Bounded::get` & `no_std` `sqrt(+inf)` | [RustAudio/dasp#207](https://github.com/RustAudio/dasp/pull/207) (open) | `d0892971a3b72dee9b3ff0d16f94b0962605e858` | `dasp_ring_buffer/src/lib.rs`, `dasp_sample/src/ops.rs` | Portable Rust (optional, skipped if `rustc` is absent) |

## Platform notes

- The `mackron/miniaudio` test targets `ma_pcm_f32_to_s16__sse2` and runs only on `x86_64` / `amd64`. On other architectures, `demo/run.sh` skips it with a clear notice and still runs the portable checks.
- The `cycfi/q`, `Signalsmith-Audio/dsp`, and `RustAudio/dasp` checks use standard C++ and Rust and are intended to run on macOS and ARM Linux as well, though we have only tested them on x86-64 Linux.
- The patches in `demo/patches/` are ordinary C, C++, and Rust fixes checked here by tests and AddressSanitizer. Our formal Rattle proofs cover the separate Rattle kernels (kept in per-library forks), not these upstream patches.

## Environment variables

- `DEMO_WORK=/path/to/dir`: Keep clones and build outputs inside a fresh subdirectory of `DEMO_WORK`. The script never deletes a directory it did not create.
- `DEMO_SKIP_X86=1` or `DEMO_ARCH=arm64`: Skip the x86-64 SSE2 check to test the non-x86 path.
- `DEMO_SKIP_RUST=1`: Skip the optional `RustAudio/dasp` check.
- `CC` / `CXX`: Override the C and C++ compilers (defaults to `cc` and `c++`).

## Check the first run

Run `./demo/test_start.sh` from the root to exercise the offline example, environment report and installer with isolated temporary homes. These tests need filesystem symlink support.

## Rebuild the video

The film adapts the [offlineartisan website](https://github.com/offlineartisan/offlineartisan.github.io/tree/89f277da1c7708316538e856e23765e2c91f42a7/app) at revision `89f277d`. The [feedback shader](film/mosh.frag) and [compositor](film/field.py) reproduce its LimboMosh background at 10 updates per second. The [renderer](film/render.py) draws the JuliaMono titles, article cards and plots at 30 fps. The timing charts use the recorded benchmarks linked above. The envelope chart evaluates both coefficient formulas over 10–150 µs and pairs them with samples 0 and 47 from the Bash demo’s C++ recording.

Only video production needs the dependencies below. Playback and the first-run demo work without them.

1. Install JuliaMono, FFmpeg with libx264 and AAC, and an EGL driver supporting OpenGL 3.3. The render was tested on Linux.
2. In a Python environment with NumPy, Pycairo and ModernGL installed, run `python3 -m demo.film.render` from the repo root to regenerate the poster and 1080p MP4.
3. To inspect individual frames without encoding a movie, run `python3 -m demo.film.render 3 15 33` and look in `/tmp/check-*.png`.
