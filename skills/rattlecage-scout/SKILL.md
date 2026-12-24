---
name: rattlecage-scout
description: Use for “use rattlecage to scout for improvements” and other read-only DSP reviews. Trace candidate hot loops to the builds that run them, check Rattle proof coverage and propose regression tests. Default to the local checkout without edits or external scoring.
---

# rattlecage-scout

For “Use rattlecage to scout for improvements,” inspect the current project in local mode. Honor any named subsystem, platform or performance constraint. Report the best lead first and describe what a profile would need to confirm. A request to scout alone ends with findings.

## Local mode

1. Resolve this skill's symlink and set `RATTLE_DSP` to the checkout root. Read the target's build files, license files (`LICENSE*`, `COPYING*`, target file headers), contribution rules, configuration options and tests. If the remote is reachable, read the open PRs too, and drop or mark candidates that one already covers. If the repo or any candidate file is copyleft (GPL, LGPL, AGPL, MPL), mixed-license, or unclear, note it prominently and follow [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md) for any follow-on work. Stay within the requested scope. Do not edit files, dispatch agents, call Jev or send snippets to another service.
2. Trace a candidate loop from its callers and dispatch guards. Name the input shape, precision, flags, and backends that execute or bypass it. Distinguish a suspected hot loop from one identified by a profile.
3. Read `$RATTLE_DSP/proofs/dsp_core/src/lib.rt` directly. List candidates with `grep -n '^pub fn ' "$RATTLE_DSP/proofs/dsp_core/src/lib.rt"` and inspect the relevant definitions. Compare operation order, rounding, lane width and fused operations by inspection. Record a plausible match or explain the gap. Never invent scores or claim that inspection proves equivalence.
4. Report candidate locations (`file:line`), target builds, proof gaps and a concrete regression test. Mark each candidate as a correctness fix or an optimization. For multiple candidates, list the closest matches first. Stop before changing code. Only continue into the scored workflow below if the user opts in.

## Environment anchors for optional Jev scoring

Set `RATTLE_DSP` to the root of the rattlecage checkout (two levels above the real path of this file's folder) before running the commands below. Local scouting needs no compiler or Python. The optional Jev workflow uses Python 3. The Jev scripts come from the separate [jev skill](https://github.com/wuyoscar/jev-skill), and Jev calls send kernel source to the provider you choose.

Read live state from disk:

- **Proof _catalog_:** `$RATTLE_DSP/proofs/dsp_core` (`@rattle_dsp_proofs//dsp_core`), `$RATTLE_DSP/docs/dsp/DSP_CORE.md`, `$RATTLE_DSP/docs/dsp/PROOF_PATTERNS.md`, `python3 $RATTLE_DSP/docs/dsp/tools/jev_proof_match.py candidates`, and any already-migrated forks under `~/code/rattle-scratchpad/<FORK>/rattle_opt/`.
- **Jev CLI & proof matcher:** `$RATTLE_DSP/docs/dsp/tools/jev_proof_match.py` (exact `dsp_core` kernel shortlist) and `~/.agents/skills/jev/scripts/jev.py` (`setup` and `decide` for full-_catalog_ _coverage_ scoring; see `$RATTLE_DSP/docs/dsp/JEV_PROOF_MATCH.md`).
- **Downstream flows:** `$RATTLE_DSP/skills/rattlecage/SKILL.md` (default: native-language optimization in a direct fork under `~/code/rattle-scratchpad/<FORK-NAME>`) or `$RATTLE_DSP/skills/rattlecage-synth/SKILL.md` (pure-Rust / GEDK port or synth instrument).
- **Dispatch & Jev templates:** Read [`SCOUT-DISPATCH.md`](SCOUT-DISPATCH.md) before the first `delegate_task` call for the exact Helium payload, cleanroom brief, Jev request schema, and scout return format.

## _Coverage_ tiers (easiest → hardest)

Classify every DSP candidate using both Jev's exact `dsp_core` match and Jev's full-_catalog_ _coverage_ score (`0`–`3`):

| _Tier_ | Jev _coverage_ score (`0.0–3.0`) | Meaning | Escalate? |
|---|---|---|---|
| **1. Drop-in** | `≥ 2.5` (or `jev_proof_match` hit `p ≥ 0.80`) | Exact or near-exact match to an existing proved kernel/theorem in `dsp_core` or a migrated fork; glue-only proof work | No |
| **2. Composed** | `1.5–2.49` | Most inner operations map to existing proved kernels, lemmas, or `PROOF_PATTERNS.md` templates; needs local loop/layout composition | No |
| **3. Partial** | `0.5–1.49` | Few proofs apply (only scalar/lane helpers or one sub-block matches); core algorithm or numerical invariant is unproved | **Yes** |
| **4. _Gap_** | `< 0.5` (and `jev_proof_match` = `none`) | No existing proof or pattern covers the kernel's math, precision, or stability obligation | **Yes** |

Within a _tier_, rank easiest-to-hardest by: higher Jev probability/score, higher estimated fraction of operations covered, smaller FFI/state surface, and simpler numerical regime (exact integer/fixed-point → bit-exact IEEE-754 → bounded/stability proof).

## Before anything goes upstream

Scouting never posts to a target repo. For each repo in the ranked list, check its **root and per-file license** (flagging GPL, LGPL, AGPL, MPL, mixed/optional GPL flags, or unclear licenses per [rattlecage-copyleft](../rattlecage-copyleft/SKILL.md)) and check whether it would accept the work, because both affect which targets are worth doing. Apply step 1 of [rattlecage-pr](../rattlecage-pr/SKILL.md) read-only and report the result with each target instead of writing a ledger: effective license, whether AI-written work is accepted, whether an issue must come first, and any requirement we cannot meet.

## Optional Jev workflow

### 1. Build the live _catalog_ and shard target repos

1. Verify Jev provider availability without printing secrets: run `python3 ~/.agents/skills/jev/scripts/jev.py setup`. Use `typesafe` when `TYPESAFE_API_KEY` is set, or `openrouter` when `OPENROUTER_API_KEY` is set. If neither key is set, notify the user immediately and ask which provider (or explicit simulation) to use before proceeding.
2. Snapshot the live proof _catalog_ from `$RATTLE_DSP`:
   - `python3 $RATTLE_DSP/docs/dsp/tools/jev_proof_match.py candidates`
   - Inventory proved crates in `$RATTLE_DSP/proofs/` (and relevant forks in `~/code/rattle-scratchpad/<FORK>/rattle_opt/`) plus the pattern index in `$RATTLE_DSP/docs/dsp/PROOF_PATTERNS.md` so _scouts_ receive a current, compact _catalog_ summary.
3. Enumerate every target repo (local paths or already-checked-out repos) and locate candidate DSP source trees (filters, FFT/spectral, delay/reverb, oscillators, resamplers, SIMD/fixed-point math, control/AHRS, audio/RF kernels).
4. Partition the target repos into disjoint read-only shards (one shard per repo, or split large repos by DSP subsystem/directory; cap at 4–6 concurrent _scouts_ per wave).

**Done when:** Jev provider availability is confirmed, the live _catalog_ snapshot is assembled from disk, and every DSP directory across every target repo is assigned to exactly one disjoint shard.

### 2. Dispatch Helium _scouts_

1. Read [`SCOUT-DISPATCH.md`](SCOUT-DISPATCH.md).
2. Call `orchestrator_capabilities` once for this thread before the first `delegate_task`.
3. Launch one parallel Helium _scout_ (`antigravity` / `gemini-helium`, `thought_level: "high"`, `role: "research"`, `isolation: "shared"`, `mode: "async"`) per shard using the cleanroom brief contract in [`SCOUT-DISPATCH.md`](SCOUT-DISPATCH.md).
4. Wait for child completion wakeups before calling `task_status`. Read each completed _scout_'s structured report; if a _scout_ hit a Jev HTTP/timeout error on specific kernels, note those kernels explicitly as `unscored` rather than guessing scores.

**Done when:** Every dispatched shard has completed and returned a structured candidate list with file/line references, raw Jev `jev_proof_match.py` outputs, and raw Jev `decide` _coverage_ scores for every extracted DSP kernel.

### 3. Synthesize the prioritized list (easiest → hardest)

1. Merge all _scout_ reports, deduplicate shared helpers, and spot-check suspicious or borderline Jev labels (`needs_review` or `p < 0.80`) directly against the source snippet.
2. Assign each candidate its _tier_ (`1. Drop-in` → `4. _Gap_`) and sort strictly easiest-to-hardest using the _Coverage_ tiers rubric.
3. Produce one scannable ranked table covering every scouted candidate across all target repos:
   - Rank & _Tier_
   - Repo & `file:line` (`symbol`)
   - DSP operation & precision/flags
   - Matched existing proof(s) (`@rattle_dsp_proofs//dsp_core::<fn>`, `//<lib>`, `Pattern #`)
   - Jev evidence (`match` + `p`, `coverage` score `0–3`)
   - Uncovered obligations / glue needed
   - Target environments & backends (does default desktop use BLAS/LAPACK/Accelerate or hand-tuned SIMD? Which targets actually hit this code?)
   - Upstream rules & license (effective license / copyleft flag? PR base branch? issue first? AI work accepted? link to the guide, or `none found`)
4. Keep the lead read-only with respect to target repos: record findings in the response (or a user-requested report path) without modifying target repo code.

**Done when:** Every candidate kernel from every scouted repo appears in one deduplicated, easiest-to-hardest ranked table with verified `file:line` paths, recorded Jev evidence, and the repo's upstream rules.

### 4. Notify and escalate sparse / zero-proof _gap_ items

Whenever one or more candidates land in **Tier 3 (Partial)** or **Tier 4 (_Gap_)** (or remain `unscored` due to Jev failure):

1. **Notify the user explicitly** in a dedicated escalation section immediately after the prioritized list.
2. **Summarize the work for each _gap_ / sparse-proof cluster**:
   - What the DSP code computes, exact `repo / file:line` locations, numeric precision/regime, and its role in the repo.
   - What existing proofs Jev checked (nearest runner-up or partial helper matches, exact Jev `choice`, `p`, and `score`).
   - Exactly what is missing from the current _catalog_ (e.g., new transcendental approximation, nonlinear feedback stability invariant, unproved precision/lane width, stateful control law).
3. **Ask the user for guidance** before writing new proofs, editing code, or launching `rattlecage` — present concrete next options (for example: proceed with Tier 1–2 quick wins first, commission new proofs for selected _gap_ kernels, promote shared lemmas into `//dsp_core`, or skip the _gap_ items). Use `ask_question` when a small set of discrete next steps cleanly resolves the decision.

**Done when:** Every Tier 3–4 / unscored finding has been explicitly surfaced to the user with its work summary, Jev evidence, missing proof obligations, and a clear request for guidance, and execution pauses for the user's answer.
