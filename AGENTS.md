# Working with this repository

This is `rattlecage`, a set of agent skills, tools and portable proofs (`proofs/`) for optimizing DSP code with Rattle, Anthropic's verified language. Rattle is a Rust-like language whose contracts and proofs are written in AnTT, a proof assistant. Neither is Rust, Lean or Agda, so read the matching skill before you write any.

| To write | Read |
|---|---|
| Rattle code, contracts or proofs (`.rt` files, `specs/`, `proofs/`) | [skills/rattle/SKILL.md](skills/rattle/SKILL.md), then the one below |
| AnTT definitions or proofs (`.antt` files) | [skills/antt/SKILL.md](skills/antt/SKILL.md) |

| To do | Read |
|---|---|
| Find DSP kernels that existing proofs already cover | [skills/rattlecage-scout/SKILL.md](skills/rattlecage-scout/SKILL.md) |
| Prove, optimize and backport a DSP library in its **own native language** (C, C++, Rust, Python) inside a direct fork (`~/code/rattle-scratchpad/<FORK>`) | [skills/rattlecage/SKILL.md](skills/rattlecage/SKILL.md) |
| Create a synth or port a DSP library to a pure-Rust `gedk` workspace | [skills/rattlecage-synth/SKILL.md](skills/rattlecage-synth/SKILL.md) |
| Draft, open, update or reply on a PR or issue for Rattle-backed work, upstream or downstream | [skills/rattlecage-pr/SKILL.md](skills/rattlecage-pr/SKILL.md) |
| Scout bug-bounty boards for code a Rattle contract can check, or handle a defect found through one | [skills/rattlecage-bounties/SKILL.md](skills/rattlecage-bounties/SKILL.md) |
| Catch the user up on parked `proofs/dsp_core/` work, or decide whether it is still needed | [skills/rattlecage-catch-up/SKILL.md](skills/rattlecage-catch-up/SKILL.md) |
| Work in a GPL, LGPL, AGPL, MPL, mixed-license, or unclear-license repo, or check `proofs/dsp_core/` provenance | [skills/rattlecage-copyleft/SKILL.md](skills/rattlecage-copyleft/SKILL.md) |

## Rules

- **Portable proofs:** Shared, generally reusable DSP proofs live in the standalone Bazel module [`proofs/`](proofs/README.md) (`@rattle_dsp_proofs//dsp_core`). Library-specific proofs stay in each library's direct fork under `~/code/rattle-scratchpad/<FORK>/rattle_opt/` on branch `rattle-opt`, never merged into upstream PR branches.
- **Copyleft & licensing:** `rattlecage` and `proofs/dsp_core/` are MIT (`skills/rattle/`, `skills/antt/`, and `toolchain/avx512-evex.patch` remain Apache-2.0 per [NOTICE](NOTICE)). Never copy code, specs, constants, comments, or test vectors from a copyleft repo into `proofs/dsp_core/` or edit `proofs/dsp_core/` from a session that read copyleft source. Follow [docs/dsp/LICENSING.md](docs/dsp/LICENSING.md) and [skills/rattlecage-copyleft/SKILL.md](skills/rattlecage-copyleft/SKILL.md).
- **No automatic push to `main`:** Stage verified additions to `proofs/dsp_core/` locally for review; never push to `main` without explicit user approval.
- **Honest claims:** State speedups against the upstream code as shipped, naming the backend, compiler, flags, CPU, and workload. The proofs cover the x86-64 Linux Rattle kernels only — never call a C, C++ or Rust backport verified.
- **Toolchain:** `rattle/`, `antt/` and `x86-model/` are Anthropic's sources, downloaded by `./start toolchain` and ignored by Git. To change them, follow [toolchain/README.md](toolchain/README.md).
- **Compiler binary:** Rattle has to be [built from source](README.md#building-the-toolchain) first, which takes hours and needs x86-64 Linux with AVX2. Check for `rattle/build/rattle` before starting that.
