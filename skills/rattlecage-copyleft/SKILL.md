---
name: rattlecage-copyleft
description: Mandatory copyleft guardrail for rattlecage work. Invoke whenever scouting, proving, optimizing, porting, or opening PRs in a GPL, LGPL, AGPL, MPL, mixed-license, or unclear-license repository, or before promoting proofs into MIT proofs/dsp_core/ or accepting external rattlecage contributions.
---

# rattlecage-copyleft

Prevent copyleft contamination of MIT `rattlecage` (`proofs/dsp_core/`), prevent incompatible `GPL-2.0-only` + Apache-2.0 `@rattle` distributions, and ensure every copyleft fork's `rattle_opt/` is explicitly bounded and labeled.

Canonical policy: `$RATTLE_DSP/docs/dsp/LICENSING.md` (resolve this skill directory's symlink; `$RATTLE_DSP` is two levels above it).

> Practical engineering guardrail, not legal advice. When a license is unclear or contested, stop and ask the user before writing or publishing anything.

## When this skill applies

Trigger this skill **before** writing any `.rt`, `.antt`, FFI harness, GEDK port, or PR whenever:

- A target repo's root license is **GPL**, **LGPL**, **AGPL**, **MPL**, **CC-BY-SA**, **EUPL**, or another copyleft/share-alike license.
- A target repo is **mixed or dual-licensed** (e.g., BSD core with optional `-D*_GPL` files, or an MIT repo containing files copied from a GPL/LGPL project like Csound or FFTW).
- A target repo has **no license file**, a custom license, or conflicting file-level copyright headers.
- You are about to **promote a proof/lemma into `$RATTLE_DSP/proofs/dsp_core/`** or **stage a PR to `rattlecage`** from any contributor or fork.

## Hard rules (non-negotiable)

1. **Never edit `$RATTLE_DSP/proofs/dsp_core/` from a session that has read copyleft source code.** Do not copy, translate, or "rename and generalize" `.rt`, `.antt`, constants, comments, or test vectors from a copyleft repo or its `rattle_opt/` into `$RATTLE_DSP`.
2. **Never publish a `GPL-2.0-only` (or `LGPL-2.1-only` static) `rattle_opt/` combined with Anthropic's Apache-2.0 `@rattle` / `@rattle//library/std`.** Private local oracle use is allowed; pushing that `rattle-opt` branch or distributing a combined `.so` is forbidden.
3. **Never label a copyleft fork's `rattle_opt/` as MIT or Apache-2.0.** Library-specific `base/` models, library-named `specs/`, and FFI harnesses inherit the upstream copyleft license.
4. **Never push `rattle-opt` for a copyleft repo without explicit user approval.** Pushing to a public fork *is* distribution. Keep copyleft `rattle-opt` branches local/private by default.
5. **Never silently port copyleft DSP into a permissive `rattlecage-synth` / GEDK workspace.** Stop and get explicit user confirmation that the port will inherit the upstream copyleft license (and will not be distributed linked with Apache-2.0 `@rattle` kernels if `GPL-2.0-only`).
6. **Never leak `rattle_opt/` into an upstream PR branch.** Native upstream backports go on a clean topic branch under upstream's license with zero Rattle files or headers.

## Workflow

### 1. Audit both repo-level and file-level licenses

Run a read-only check before touching code:

```sh
# 1. Root license & manifest files
ls -la LICENSE* COPYING* COPYRIGHT* NOTICE* 2>/dev/null || true
grep -rnI -E 'SPDX-License-Identifier|GNU GENERAL PUBLIC|GNU LESSER|GNU AFFERO|Mozilla Public License|GPL|LGPL|AGPL|MPL' \
  LICENSE* COPYING* README* Cargo.toml CMakeLists.txt pyproject.toml meson.build 2>/dev/null | head -n 40

# 2. Target source files and their local headers (replace <target-paths>)
grep -rnI -E 'SPDX-License-Identifier|GPL|LGPL|AGPL|MPL|Copyright|derived from|adapted from|based on|Csound|FFTW' \
  <target-paths> | head -n 60
```

Classify the **effective license of the exact files you plan to model or modify** (not just the root `LICENSE`!):

| Effective license | Allowed actions | Required guardrails |
|---|---|---|
| **Permissive only** (verified at root *and* every touched file/header/flag) | Standard `rattlecage` workflow | Record check in `TARGET_SHEET.md` |
| **Mixed / optional copyleft** (e.g. BSD core + optional GPL files/FFTW) | Stay strictly on permissive files & disable GPL build flags, **or** follow the copyleft row below | Record excluded GPL files/flags in `TARGET_SHEET.md`; verify build/FFI does not link them |
| **GPL-3.0 / GPL-3.0+ / AGPL-3.0** | Local `rattle_opt/` consuming MIT `dsp_core` & Apache-2.0 `@rattle` (one-way); clean native upstream PR | Keep `rattle-opt` private by default; add `rattle_opt/LICENSE`, `NOTICE`, SPDX headers; block `dsp_core` edits in this session |
| **GPL-2.0-or-later (`GPL-2.0+`)** | Local `rattle_opt/` consuming MIT `dsp_core` & Apache-2.0 `@rattle`; clean native upstream PR | Keep `rattle-opt` private by default; publishing combined `rattle_opt/` requires explicitly electing **GPL-3.0-or-later** + user approval |
| **GPL-2.0-only** | Local private `rattle_opt/` as oracle only; clean native upstream PR (zero Rattle code) | **Never push `rattle-opt` or distribute combined binaries** (Anthropic's `@rattle//library/std` is Apache-2.0); disclose "proof not published" in PR body |
| **LGPL-3.0 / LGPL-2.1+** | Local `rattle_opt/` (note: translated `base/` models are LGPL-derived, not MIT/Apache); clean native upstream PR | Keep `rattle-opt` private by default; add LGPL `LICENSE`, `NOTICE`, SPDX headers; for `LGPL-2.1-only`, treat combined static Rattle builds as local-only |
| **MPL-2.0** | Local `rattle_opt/`; clean native upstream PR | Keep MPL-2.0 headers on every translated/modified file; never move into `dsp_core` |
| **Unknown / missing / conflicting / hidden copyleft** | **STOP** | Report exact files and headers to the user and wait for a decision |

### 2. Record the license boundary in the fork

Before writing any `.rt` or `.antt` file in `<FORK>/rattle_opt/`:

1. Add a **License & Copyleft Boundary** subsection in `rattle_opt/TARGET_SHEET.md` recording:
   - Root license, per-file SPDX/headers of every target file, and any optional copyleft build flags excluded or enabled.
   - Effective `rattle_opt/` license (`local-private-only` for `GPL-2.0-only`; matching upstream SPDX otherwise).
   - Explicit statement: `No code, specs, constants, or test vectors from this fork may be copied into $RATTLE_DSP/proofs/dsp_core/.`
2. Create `rattle_opt/LICENSE` (matching upstream license text) and `rattle_opt/NOTICE` (using the template in `$RATTLE_DSP/docs/dsp/LICENSING.md` §3).
3. Add `// SPDX-License-Identifier: <SPDX>` (or `-- SPDX-License-Identifier: <SPDX>` for `.antt`, `# SPDX-License-Identifier: <SPDX>` for `.sh`/Bazel) at the top of every new file inside `rattle_opt/`.
4. Record the license gate verdict in `rattle_opt/FLOW_LEDGER.md`.
5. If delegating work via `delegate_task` (`FLEET.md`), paste the **Effective license** and **Hard rules 1–6** into every child's cleanroom brief, and restrict file ownership strictly to `<FORK>/rattle_opt/` (never `$RATTLE_DSP`).

### 3. Handling reusable math discoveries (cleanroom handoff)

If a copyleft proof reveals a generic mathematical lemma or IEEE-754 rule that would benefit `$RATTLE_DSP/proofs/dsp_core/`:

1. **Do NOT edit `$RATTLE_DSP` in this session.**
2. In `<FORK>/rattle_opt/FLOW_LEDGER.md`, add a short entry under `## Cleanroom dsp_core candidates` containing **only**:
   - The pure mathematical statement or IEEE-754 operation order (e.g., standard textbook formula, precision, rounding mode).
   - A standard public reference (IEEE-754 clause, textbook/paper name) if applicable.
   - **Zero** copyleft source snippets, function names, struct names, comments, magic constants, or upstream file paths/line numbers.
3. Tell the user at handoff that the candidate must be authored in a **separate, clean session** with no copyleft files open, then verified and staged locally for review.

### 4. Pre-PR and pre-push audit

Run these checks before staging any upstream PR (`rattlecage-pr`) or pushing any branch:

```sh
# A. On the upstream PR topic branch: confirm zero rattle_opt / Rattle leakage
git diff --name-only <upstream-base>...HEAD | grep -E '(^|/)rattle_opt/|\.rt$|\.antt$|MODULE\.bazel|BUILD\.bazel' && echo "FAIL: Rattle leakage" || echo "OK: clean native diff"

# B. In $RATTLE_DSP: confirm the copyleft session left rattlecage untouched
git -C "$RATTLE_DSP" status --short

# C. Before pushing a copyleft fork's rattle-opt branch (ONLY if license matrix allows AND user explicitly approved):
test -f rattle_opt/LICENSE && test -f rattle_opt/NOTICE || echo "FAIL: missing rattle_opt/LICENSE or NOTICE"
```

When drafting the upstream PR with `rattlecage-pr`:

- **If `rattle-opt` is private (default for copyleft, mandatory for `GPL-2.0-only`):** write in `## Proof` that the separate Rattle proof is not published. Do **not** ask to push `rattle-opt` for `GPL-2.0-only`.
- **If the PR targets `rattlecage` itself (`proofs/dsp_core/`, `demo/`, `docs/`):** verify that every added kernel, spec, lemma, and constant has explicit non-copyleft provenance (math/IEEE-754/permissive source) recorded in the PR body, and reject any diff containing code or constants lifted from a copyleft repo.

**Done when:** the effective license of every touched file is recorded, `rattle_opt/` is properly isolated and labeled (or kept strictly local), `$RATTLE_DSP` has zero copyleft contamination, and any PR or publication complies with `$RATTLE_DSP/docs/dsp/LICENSING.md`.
