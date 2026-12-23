# rattlecage

Use your coding agent to trace a hot DSP loop to the builds that run it. Prove an optimized Rattle kernel on x86-64 Linux, then test the patch in your library’s own language on the hardware your users run.

[Install the skills](#install-the-skills) · [Build Rattle](#building-the-toolchain)

## Try it offline

You need Git to get the files and Bash to run the example. If you already have the repo, just run `./start` from its root.

```sh
git clone --depth 1 https://github.com/offlineartisan/rattlecage.git
cd rattlecage
./start
```

On Windows, run the commands in Git Bash or WSL. The demo uses Bash built-ins to check 60 pairs of recorded C++ samples. It installs nothing and needs no API key.

```text
  BEFORE   Overflow at sample 47
  AFTER    60/60 samples in range
```

An envelope follower tracks a signal’s level. With a steady input of 0.5, the original formula jumps to 3.77 on the first sample. Changing how it calculates one coefficient keeps every sample between 0 and 0.5.

The recording comes from [cycfi/q #110](https://github.com/cycfi/q/pull/110). To compile the actual C++ code before and after the patch, run **`./demo/run.sh --quick`** with Bash, Git, a C++20 compiler and GitHub access. [See all four upstream reproductions](demo/README.md#cases-included).

## Install the skills

Use an agent that reads Agent Skills. From this checkout, run

```sh
./start install
```

This creates five symlinks in `~/.agents/skills/`. Keep the checkout in place. You can run the command again safely. It leaves unrelated files, directories and links alone.

**Open a fresh session in your project and ask in plain language.** Agents that support automatic skill selection can choose the workflow from your request.

| Try saying | Skill | What happens |
|---|---|---|
| “Use rattlecage to scout for improvements.” | [`rattlecage-scout`](skills/rattlecage-scout/SKILL.md) | Read-only local review. Get a candidate loop, which builds run it, a possible proof match and a regression test. |
| “Put this repo in a rattlecage and speed up the resampler.” | [`rattlecage`](skills/rattlecage/SKILL.md) | Prove an optimized kernel with [Rattle](#building-the-toolchain) and test a patch in the library’s own language in a direct fork. |
| “Create a rattlecage synth with a warm bass and a filter sweep.” | [`rattlecage-synth`](skills/rattlecage-synth/SKILL.md) | Build a playable instrument or port DSP to pure Rust with [GEDK](https://github.com/offlineartisan/gedk). |
| “Open a rattlecage PR for this fix.” | [`rattlecage-pr`](skills/rattlecage-pr/SKILL.md) | Draft a PR that leads with the user benefit, discloses AI use and proof scope, and review it on your fork before it goes upstream. |
| *(Triggered automatically on copyleft repos)* | [`rattlecage-copyleft`](skills/rattlecage-copyleft/SKILL.md) | Enforce MIT vs GPL/LGPL/AGPL/MPL boundaries when scouting, proving, porting, or contributing proofs. |

For a first look, try the scout in a local checkout. It needs no compiler. Profile the suggested loop before optimizing it. If your agent requires explicit invocation, select the skill by its name in the table.

<details>
<summary>Custom paths, troubleshooting and removal</summary>

- **Check your setup** with `./start doctor`. Missing compilers are fine for the offline demo and local scouting.
- **Another skills directory** can be selected with `./start install --skills-dir ~/.claude/skills`. Pass the same option to `doctor` and `uninstall`.
- **Conflict** means an entry already occupies a skill name. Check where it points before moving it or use another skills directory. An equivalent link already reaches the right skill.
- **No symlink support** or **skill missing in the agent**? Give the agent the absolute path to [the scout instructions](skills/rattlecage-scout/SKILL.md) and ask it to follow local mode. For an installed skill, check the configured directory and restart the agent.
- **Updating** the checkout with `git pull --ff-only` also updates the linked skills. After upgrading from the old skill names, run `./start install` again and start a fresh session. The installer retires old direct links to this checkout only after the new links are ready.
- **Removing** with `./start uninstall` unlinks direct symlinks to these five skill directories in this checkout. It keeps indirect links, other checkouts and project files. Run it before moving the checkout.

</details>

## When to use it

Use the scout when a filter becomes unstable, a conversion produces surprising values, or profiling points to an expensive loop. First check whether your build runs that loop. In [MRTKLIB #817](https://github.com/h-shiono/MRTKLIB/pull/817), an internal matrix routine mattered on some targets while Apple Accelerate handled that work on others.

1. **Record** the shipped backends, compiler flags, representative inputs, original outputs and timings. Decide whether results must match exactly or within a stated error bound.
2. **Prove** the Rattle kernel on x86-64 Linux with AVX2. Reuse the [shared proofs](proofs/README.md) and call the kernel from the project through a C interface.
3. **Test** the native patch on the targets that ship it. The proof covers the Rattle kernel only. Check the native implementation separately against the original outputs, edge cases and benchmarks.

The skills keep library-specific proofs on a local `rattle-opt` branch in a direct fork and stage reusable proof additions for review. The [optional T3 workflow](skills/rattlecage/FLEET.md) describes parallel workers and linked test machines. Local scouting uses your current agent. Optional [Jev scoring](docs/dsp/JEV_PROOF_MATCH.md) sends source snippets to a provider and requires a separate setup.

> [!WARNING]
> [Anthropic’s Rattle](https://github.com/anthropics/rattle), which these skills use, is research software with [known holes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md). Do not rely on it for production or use it to check untrusted code. Rattlecage is a separate project that Anthropic does not maintain.

## What is in here

| Path | Contents |
|---|---|
| [`skills/`](skills) | The five rattlecage skills plus the upstream [Rattle](skills/rattle/SKILL.md) and [AnTT](skills/antt/SKILL.md) authoring guides |
| [`proofs/`](proofs/README.md) | Standalone portable Bazel proof module (`rattle_dsp_proofs`, holding `proofs/dsp_core/`: complex multiplies, biquads, scalar binary32/64 helpers, and SIMD lane facts — 152 KB, usable directly from external forks) |
| [`docs/dsp/`](docs/dsp/README.md) | Method, proof patterns, [copyleft & licensing policy](docs/dsp/LICENSING.md), target list, and [fork migration plan](docs/dsp/MIGRATION_PLAN.md) |
| [`docs/announcement/UPSTREAM.md`](docs/announcement/UPSTREAM.md) | Bug fixes and optimizations offered upstream, and what happened to them |
| [`demo/`](demo/README.md) | Offline example, film source, and four upstream bug reproductions |
| [`toolchain/`](toolchain/README.md) | The pinned [Rattle](https://github.com/anthropics/rattle) commit, and our one change to it, which adds AVX-512 float masking, broadcast and exception-suppression forms |

Library-specific ports and proofs are kept outside this repository, on a `rattle-opt` branch in a fork of each library.

## Results so far

Each result links to a public pull request with its measurements and tests.

| Pull request | What users get |
|---|---|
| [wavelib #42](https://github.com/rafat/wavelib/pull/42) (merged) | Direct-mode wavelet transforms run 2.1× to 11.9× faster on a Ryzen 9 7900X3D. FFT mode is unchanged |
| [MRTKLIB #817](https://github.com/h-shiono/MRTKLIB/pull/817) (merged) | GNSS post-processing runs 1.75× to 4.5× faster with the internal matrix backend. Builds that use Apple Accelerate see no clear gain |
| [cycfi/q #110](https://github.com/cycfi/q/pull/110) (merged) | Envelope followers stay stable at very short attack and release times |
| [rubato #156](https://github.com/HEnquist/rubato/pull/156) (open) | The maintainer adopted our idea for faster stereo resampling in their own design |

Some libraries came out slower with Rattle and we left them alone. `pffft` and `libblur`, for example, already ship well-tuned SIMD.

## Building the toolchain

Only the proof and optimization work requires this step. Run `./start doctor` on your proof host first. You need x86-64 Linux with AVX2, 32 GiB of memory, GCC, rustup, Bash 4.4+, GNU coreutils, network access and [Bazelisk](https://bazel.build/install/bazelisk) installed as `bazel`. Allow four to six hours on 12 cores for a first build. The [bootstrap guide](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#building-from-source) explains long silent periods.

Rattle's sources are Anthropic's and are not in this repository. `./start toolchain` downloads the pinned version (about 1 GB on disk) and applies [our AVX-512 patch](toolchain/README.md). Reuse an existing compiler when available.

```sh
./start toolchain
if [ ! -x rattle/build/rattle ]; then
  (cd antt && rustup target add x86_64-unknown-linux-musl) && (cd rattle && ./bootstrap.sh)
fi
```

Then check the shared proofs.

```sh
(cd proofs && bazel test --disk_cache="$HOME/.cache/rattle-bazel-disk-cache" //dsp_core/...)
```

## Roadmap: headless environments

Rattle builds and runs only on x86-64 Linux. We want people on macOS, Windows and ARM machines to be able to use the flow by pointing it at an x86-64 Linux environment they have set up. The local environment check is available today. Remote proof execution is planned.

1. **Portable checkout.** Remove the machine-specific paths, so that every `check` script runs from a fresh clone.
2. **Container image.** Publish a headless x86-64 Linux image with the toolchain already built, so nobody has to start with a six-hour bootstrap.
3. **Remote target.** Add one setting that tells the skills where to build and prove: this machine, a container, a VM or an SSH host. Editing and scouting stay local.
4. **Environment check.** Extend `./start doctor` to check remote resources and run a compiler smoke test.
5. **Honest benchmarks.** Label timings with the machine they ran on, and refuse to report speedups measured under emulation.

This is remote use of an x86-64 Linux machine, not a port. The kernels still compile to x86-64 Linux code. Apple Silicon and other ARM machines would need a remote x86-64 host or emulation, and we haven't tested emulation. Native ARM support would need a formal ARM model and new backend proofs, and it isn't planned here.

## Contributing upstream

We send fixes to the projects we study, and agents write most of those patches. Maintainers have told us to keep changes small, open an issue before a large pull request, and measure on the hardware the project targets. If you use these skills on someone else's project, please do the same, review the patch yourself, and say that an agent wrote it.

## Relationship to Rattle

The language, compiler, proof assistant and processor model are Anthropic's work. We pin their sources and download them when needed. See [their README](https://github.com/anthropics/rattle#readme) for how Rattle works, its open questions and its security notes. Report problems with the DSP work here, not to the Rattle project.

## License

[MIT License](LICENSE), except where a folder's `NOTICE` or license file says otherwise (Anthropic's guides in [`skills/rattle/`](skills/rattle/LICENSE) and [`skills/antt/`](skills/antt/LICENSE) and [`toolchain/avx512-evex.patch`](toolchain/LICENSE-APACHE-2.0) remain Apache-2.0). See [`NOTICE`](NOTICE) and the [licensing and copyleft policy](docs/dsp/LICENSING.md) (required reading before contributing to `proofs/dsp_core/` or using `rattlecage` on GPL/LGPL/AGPL/MPL repos).
