# Licensing and Copyleft Policy

> This document is practical engineering policy for `rattlecage` and its contributors, not legal advice. When a license situation is ambiguous, stop and ask the maintainer (or counsel) before publishing code or proofs.

`rattlecage`'s own work — including the `rattlecage*` skills, tools, documentation, and the portable shared proof module [`proofs/dsp_core/`](../../proofs/dsp_core/) (`@rattle_dsp_proofs//dsp_core`) — is licensed under the **[MIT License](../../LICENSE)**.

Anthropic's authoring guides ([`skills/rattle/`](../../skills/rattle/LICENSE) and [`skills/antt/`](../../skills/antt/LICENSE)), [`toolchain/avx512-evex.patch`](../../toolchain/LICENSE-APACHE-2.0), and the downloaded Rattle/AnTT toolchain (`@rattle`, including `@rattle//library/std`) remain under the **Apache License 2.0** (see [`NOTICE`](../../NOTICE)).

You **can** use `rattlecage` to analyze, prove, and optimize code in copyleft (GPL, LGPL, AGPL, MPL) repositories, **provided** you keep generic MIT mathematics strictly separated from library-specific copyleft code and obey the compatibility rules below.

When working inside any copyleft or mixed-license repository, follow the **[`rattlecage-copyleft`](../../skills/rattlecage-copyleft/SKILL.md)** skill.

---

## 1. The three-layer boundary

Copyright and copyleft obligations attach to **copied or derivative expression** when **distributed** — not to abstract mathematical facts, textbook algorithms, or private local analysis. Every `rattlecage` engagement produces up to three distinct layers with different license rules:

| Layer | Examples | License | Where it lives | Can enter `rattlecage` `main`? |
|---|---|---|---|---|
| **1. Generic math & ISA primitives** | `cmul32`, `biquad_df2t_32`, IEEE-754 canonicalization rules, SIMD lane extraction, Jury/Lyapunov identities in [`proofs/dsp_core/`](../../proofs/dsp_core/) | **MIT** | `$RATTLE_DSP/proofs/dsp_core/` | **Yes**, only if independently written from math / IEEE-754 / permissive sources (see §4) |
| **2. Library-specific models, proofs & FFI harnesses** | `rattle_opt/base/` mirroring upstream C/C++/Rust loops, library constants, library-named specs, FFI parity/benchmark harnesses linking upstream `.so`/source | **Upstream license** (e.g. GPL-3.0, LGPL-3.0) | `<FORK>/rattle_opt/` on branch `rattle-opt` only (local/private by default for copyleft) | **Never** |
| **3. Native-language backport** | Idiomatic C, C++, Rust, or Python patch with zero Rattle headers or Bazel files | **Upstream license** | Clean topic branch off upstream's integration branch, submitted to upstream | **Never** (goes upstream) |

Key consequences:

- **Private local use creates no distribution obligation.** Reading GPL source, writing local Rattle proofs on your machine, and using those proofs to guide a native patch is private use.
- **Pushing a branch to a public fork *is* distribution.** Keeping `rattle_opt/` on a branch named `rattle-opt` does not avoid copyleft if that branch is pushed to a public remote.
- **One-way flow only.** MIT proofs (`@rattle_dsp_proofs//dsp_core`) may flow *into* copyleft forks as a dependency. Copyleft-derived code, specs, constants, or test vectors must **never** flow *back* into MIT `rattlecage`.
- **Toolchain runtime note:** While `proofs/dsp_core/` itself is MIT (compatible with both GPLv2 and GPLv3), compiled Rattle crates depend on Anthropic's `@rattle//library/std`, which is **Apache-2.0**. Keep that in mind for `GPL-2.0-only` distribution below.

---

## 2. License compatibility matrix

Always inspect **both** the repository root license (`LICENSE*`, `COPYING*`, `NOTICE*`, package manifests) **and** the specific target source files and headers you touch. A repository with a permissive root license can still contain copyleft files or optional copyleft build flags (see §6).

| Upstream / target-file license | Private local `rattle_opt/` allowed? | Consume MIT `dsp_core` in `rattle_opt/`? | Publish `rattle-opt` branch / combined `.so`? | Native backport PR to upstream? | Pure-Rust GEDK port (`rattlecage-synth`)? |
|---|---|---|---|---|---|
| **Permissive** (MIT, BSD, Apache-2.0, Zlib, ISC, BSL-1.0, Unlicense) | Yes | Yes | Yes (preserve upstream notices) | Yes | Yes (preserve upstream notices) |
| **GPL-3.0 / GPL-3.0-or-later / AGPL-3.0** | Yes | Yes (MIT and Apache-2.0 `@rattle` are one-way compatible with GPLv3) | **Only** under upstream GPL-3.0 / AGPL-3.0 with `rattle_opt/LICENSE`, `NOTICE`, SPDX headers, and explicit user approval | Yes (under upstream license) | Inherits upstream GPL-3.0 / AGPL-3.0; never label MIT/Apache; ask user first |
| **GPL-2.0-or-later (`GPL-2.0+`)** | Yes | Yes locally; combined distribution with Apache-2.0 `@rattle//library/std` requires electing **GPL-3.0-or-later** | **Keep private by default.** Only publish combined `rattle_opt/` if upstream explicitly allows `or-later` AND you distribute `rattle_opt/` under GPL-3.0-or-later with user approval | Yes (under upstream license) | Inherits GPL-2.0+ (or GPL-3.0+ if combined with Apache-2.0 `@rattle`); ask user first |
| **GPL-2.0-only** | Yes (local oracle only) | MIT `dsp_core` is compatible, **but** Anthropic's `@rattle//library/std` is Apache-2.0 (incompatible with GPL-2.0-only for distribution) | **No.** Keep `rattle_opt/` strictly local/private; never push/distribute a `rattle_opt/` or binary combining GPL-2.0-only code with Apache-2.0 `@rattle` | Yes (clean native patch with zero Rattle code) | Inherits GPL-2.0-only; **cannot** ship linked with Apache-2.0 `@rattle` kernels; ask user first |
| **LGPL-2.1 / LGPL-3.0** | Yes | Dynamic linking to an unmodified LGPL library does not infect independent callers, **but** any `base/` model translated from LGPL source is LGPL-derived | LGPL-3.0: only under LGPL-3.0/GPL-3.0 with headers and user approval. LGPL-2.1-only: keep combined Rattle builds **private** (Apache-2.0 `@rattle//library/std` static-combination caution) | Yes (under upstream LGPL) | Translated engine inherits LGPL; ask user first |
| **MPL-2.0** (file-level copyleft) | Yes | Yes (file boundary) | Modified or translated MPL files must keep MPL-2.0 headers and stay out of `dsp_core`; user approval required | Yes (under MPL-2.0) | Translated files remain MPL-2.0; ask user first |
| **Mixed / optional copyleft** (e.g. BSD core + optional GPL files/flags) | Yes | Yes on permissive files only | Scope work strictly to permissive files and disable GPL build flags (`-DLIBCSDR_GPL`, `-DUSE_FFTW`, etc.), **or** treat the whole fork under the stricter copyleft row above | Yes | Scope to permissive files only, or inherit copyleft |
| **Unknown, missing license, proprietary, or undocumented copied copyleft** | **Stop** | **Stop** | **No** | **Stop** | **Stop** — escalate to the user before editing or copying anything |

---

## 3. Per-fork copyleft checklist

When working inside a fork with any copyleft license (or mixed license where copyleft files are in scope):

1. **Detect before reading deeply or writing code:**
   - Check root `LICENSE*`, `COPYING*`, `COPYRIGHT*`, `NOTICE*`, `README*`, and package metadata (`Cargo.toml`, `CMakeLists.txt`, `pyproject.toml`, `meson.build`).
   - Check file headers of every candidate source file and its included headers for SPDX tags, copyright holders, and attribution lines (`GPL`, `LGPL`, `AGPL`, `MPL`, `derived from`, `adapted from`, `based on`).
   - Check build flags for optional copyleft dependencies (e.g., FFTW, readline, `-D*_GPL`).
2. **Record the license boundary in `rattle_opt/TARGET_SHEET.md` and `rattle_opt/FLOW_LEDGER.md`:**
   - Exact SPDX expression for the repo and for every touched file.
   - Whether `rattle-opt` must stay **local/private** (mandatory for `GPL-2.0-only`, default for all copyleft repos).
   - Explicit note: `dsp_core promotion blocked in this session; cleanroom math-only restatement required.`
3. **Label `rattle_opt/` under the upstream license (never MIT or Apache-2.0):**
   - Place `rattle_opt/LICENSE` containing the matching upstream license text (or `GPL-3.0-or-later` when explicitly electing v3 on a `GPL-2.0-or-later` combined module).
   - Place `rattle_opt/NOTICE` identifying the upstream project, its copyright/license, and the one-way dependencies on MIT `@rattle_dsp_proofs//dsp_core` and Apache-2.0 `@rattle`.
   - Put an explicit `SPDX-License-Identifier:` comment at the top of every `.rt`, `.antt`, `.h`, `.c`, `.cpp`, `.rs`, `.py`, and `.sh` file created under `rattle_opt/`.
4. **Never leak `rattle_opt/` into an upstream PR branch** and **never touch `$RATTLE_DSP/proofs/dsp_core/`** while copyleft source is in context.
5. **Upstream PR proof disclosure (`rattlecage-pr`):**
   - Keep `rattle-opt` local/private unless the matrix in §2 permits distribution **and** the user explicitly approves publishing it.
   - When `rattle-opt` is private (always for `GPL-2.0-only`), state plainly in the PR's `## Proof` section that the separate Rattle proof is not published. Do not push an incompatible or unlabeled branch just to create a URL.

### Minimal `rattle_opt/NOTICE` template for a copyleft fork

```text
<project-name> rattle_opt
License: <SPDX-License-Identifier matching upstream, e.g. GPL-3.0-or-later>

Library-specific Rattle models, specs, proofs, and FFI harnesses in this
directory are derived from <upstream-repo-url> and are licensed under
<upstream-license> (see LICENSE in this directory).

This Bazel module depends on external permissive libraries:
- rattle_dsp_proofs (//dsp_core) from rattlecage (MIT)
- Rattle / AnTT toolchain from Anthropic (Apache-2.0)

Do not copy files from this directory into MIT or Apache-2.0 repositories.
```

---

## 4. Cleanroom promotion gate for `proofs/dsp_core/`

`$RATTLE_DSP/proofs/dsp_core/` must stay provably MIT. Contributors and agents **must not** copy or lightly refactor code, specs, or proofs out of a copyleft fork into `proofs/dsp_core/`.

### Forbidden in `proofs/dsp_core/`

- Any `.rt` or `.antt` code copied or translated from a copyleft source file or copyleft fork's `rattle_opt/`.
- Renaming identifiers or stripping comments from a copyleft kernel and calling it "generic".
- Library-specific function names, struct layouts, magic tuning constants, comments, or golden test vectors taken from a copyleft repository.
- Any Bazel `bazel_dep` or import from a copyleft fork into `$RATTLE_DSP`.

### Permitted in `proofs/dsp_core/` (cleanroom process)

A general mathematical primitive or lemma (for example, `|ab|² = |a|²|b|²`, DF1 ≡ DF2T over `ℚ`, an IEEE-754 rounding/canonicalization rule, or a standard textbook recurrence) may be added to `proofs/dsp_core/` **only** when:

1. **Separate session / clean context:** Do not edit `proofs/dsp_core/` inside the same agent session that read copyleft source files. If a copyleft task reveals a missing general lemma, write only a **math-only specification note** (the textbook equation, precision, and IEEE-754 operation order — no copyleft code, identifiers, constants, or line references) in `rattle_opt/FLOW_LEDGER.md`.
2. **Independent authoring:** Author the `.rt` kernel, `.antt` spec, and proof from scratch in a fresh session using only standard mathematical references, IEEE-754 semantics, or permissive-only code.
3. **Provenance record:** State the mathematical/permissive origin in the commit message and PR description (e.g. *"Derived from IEEE-754 binary32 FMA order and textbook DF2T recurrence"* — never *"Ported from `foo_gpl.c:142`"*).
4. **Local staging and review:** Verify with `bazel test //dsp_core/... --nocache_test_results` (0 axioms) and stage locally for maintainer review; never push directly to `main`.

---

## 5. Accepting external contributions to `rattlecage`

Every pull request to `rattlecage` (`proofs/dsp_core/`, `skills/rattlecage*`, `docs/`, `start`, `toolchain/fetch.sh`) is accepted under the repository's **MIT** license (inbound = outbound), except where a folder's `NOTICE` or license file explicitly states otherwise (such as `toolchain/avx512-evex.patch` under Apache-2.0 and upstream reproducer patches in `demo/`).

Before opening or accepting a PR to `rattlecage` that adds proofs, specs, kernels, or code:

1. **Provenance declaration required:** The PR description must state where every added kernel, spec, lemma, and test vector came from (original math / textbook / IEEE-754 / permissive upstream with license named) and confirm that **no copyleft source code, constants, comments, or translated `rattle_opt/` files were copied into the diff**.
2. **Agent disclosure required:** Per [`rattlecage-pr`](../../skills/rattlecage-pr/SKILL.md), disclose AI-agent authorship and verify that any agent used did not carry copyleft source in its context when editing `proofs/dsp_core/`.
3. **Reject sloppy mixing:** Maintainers will reject PRs that mix library-specific models into `proofs/dsp_core/`, omit provenance on nontrivial kernels/constants, or include unlabeled copyleft code.

---

## 6. How this maps to past decisions in `rattlecage`

- **Excluded from permissive-only archive ([`CONVERSION_TRACKER.md`](CONVERSION_TRACKER.md)):** `volk` (LGPL-3.0), `obspy_signal` (LGPL-3.0), `betaflight_filters` (GPL-3.0), and `wfdb_gqrs` (GPL-2.0 / LGPL-2.0) were removed when preparing the public permissive-only release so no copyleft-derived models live in MIT `rattlecage`.
- **Hidden upstream contamination (`soundpipe`):** Published under MIT, but individual files carry code ported from Csound (`LGPL-2.1-or-later`). This is why **per-file header inspection** is mandatory — root `LICENSE` alone is not enough.
- **Mixed / optional copyleft (`csdr`):** Core files modeled in `rattle_opt/` are BSD-licensed, while GPL code is isolated in separate files behind `-DLIBCSDR_GPL` / `-DUSE_FFTW`. Modeling only the BSD core without linking GPL components keeps the work permissive.
- **Full GPLv3 library (`astra-toolbox`):** Keep all library-specific proofs inside its fork's `rattle_opt/` under GPL-3.0 (never in `rattlecage`), consume MIT `dsp_core` and Apache-2.0 `@rattle` one-way only, keep `rattle-opt` local unless explicitly published under GPL-3.0, and send only clean native C++/CUDA patches upstream.
