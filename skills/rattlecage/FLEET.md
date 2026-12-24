# Fleet Coordination & Remote Hardware Dispatch Reference

Read this file before issuing the first `delegate_task` call in `rattlecage` or `rattlecage-synth`.

## Roster & caps

Use T3 Code `delegate_task` on the `antigravity` provider with strict concurrency caps:

1. **Coordinators (`gemini-4-neon`, up to 4 total including lead)**
   - The invoking session is the **lead coordinator** (`gemini-4-neon`). It owns `rattle_opt/TARGET_SHEET.md`, `rattle_opt/FLOW_LEDGER.md`, stage gates, _oracle_ fixtures, _contract_ definitions, final integrations, and multi-arm benchmarks.
   - When a stage fans out across 2–4 independent subsystems, the lead may spawn up to **3 track coordinators** (4 Neon coordinators total). For 1–2 kernels, keep coordination in the lead alone.
2. **Implementers (`gemini-4-neon`, 4 lanes)**
   - Up to **4 parallel Neon implementers** working on _disjoint_ crates, kernels, or source files.
   - Default `thought_level: "high"`. Escalate a stubborn AnTT proof or AVX-512 `asm fn` refinement to `thought_level: "xhigh"`.
3. **Helpers (`gemini-helium`, 0–4 lanes by judgement)**
   - Up to **4 parallel Helium helpers**, paired up to 1:1 with Neon implementers **only** when concrete, exit-code-verifiable work exists (FFI/Bazel boilerplate, parity harnesses, pinned benchmarks, `objdump` / `-fstack-usage` audits, emulated `zig cc` + QEMU checks, remote Mac/ARM hardware test runs).

## Exact `delegate_task` payloads

Call `orchestrator_capabilities` once per thread (and once per remote `environmentId`) before the first `delegate_task`.

### Local Neon Coordinator / Implementer

```json
{
  "title": "<stage>: <track-or-kernel>",
  "role": "implementation",
  "isolation": "worktree",
  "mode": "async",
  "target": {
    "providerInstanceId": "antigravity",
    "model": "gemini-4-neon",
    "options": { "thought_level": "high" }
  },
  "task": "<cleanroom brief>"
}
```

Use `"isolation": "shared"` only when parallel workers edit strictly non-overlapping directories and leave shared manifests (`BUILD.bazel`, `CMakeLists.txt`, `Cargo.toml`, `FLOW_LEDGER.md`) to the coordinator.

### Local Helium Helper

```json
{
  "title": "<stage>-helper: <bounded-task>",
  "role": "test",
  "isolation": "shared",
  "mode": "async",
  "target": {
    "providerInstanceId": "antigravity",
    "model": "gemini-helium",
    "options": { "thought_level": "high" }
  },
  "task": "<cleanroom brief>"
}
```

### Remote Hardware Verification Delegate (T3 Connect: Mac / Raspberry Pi)

When `TARGET_SHEET.md` requires real ARM64 / Apple Silicon / macOS verification:

1. Call `t3_environment_links` to get the reachable host's `environmentId`.
2. Call `orchestrator_capabilities({ environmentId })` and `t3_project_list({ environmentId })` to select a valid `projectId`.
3. Dispatch a bounded, self-contained test/benchmark run in `/tmp/<slug>-hw-check` (cleaned up before return):

```json
{
  "title": "<slug>-hw: <host-label> verification & bench",
  "role": "test",
  "isolation": "shared",
  "mode": "async",
  "target": {
    "environmentId": "<remote-environment-id>",
    "projectId": "<remote-project-id>",
    "providerInstanceId": "antigravity",
    "model": "gemini-helium",
    "options": { "thought_level": "high" }
  },
  "task": "<cleanroom hardware verification brief>"
}
```

Wait for child completion wakeups before calling `task_status`. Never poll.

## Proof landing policy (no automatic push to `main`)

**Never push to `rattlecage`'s `main` without explicit user approval.**

- **Fork-specific proofs** stay on local branch `rattle-opt` inside `~/code/rattle-scratchpad/<FORK-NAME>/rattle_opt/`. In copyleft forks, follow [`rattlecage-copyleft`](../rattlecage-copyleft/SKILL.md): label `rattle_opt/` under the upstream license, keep `rattle-opt` local/private by default, and never publish combined `GPL-2.0-only` + Apache-2.0 `@rattle` builds.
- **General reusable proofs** (new primitives/lemmas for `$RATTLE_DSP/proofs/dsp_core/`) are verified locally with `bazel test //dsp_core/... --nocache_test_results`, staged on a clean local branch in `$RATTLE_DSP`, and presented to the user to review and merge. Never promote or edit `$RATTLE_DSP/proofs/dsp_core/` from a session or worker that has read copyleft source code.

### Optional proof-fit blog writer (Jev-triggered, off critical path)

When `jev_proof_match.py match` returns a non-`none` `dsp_core` entry and the user has requested proof-fit writeups, you may dispatch one `gemini-4-neon` (`thought_level: "medium"`, `role: "general"`, `isolation: "shared"`) agent writing only `<workdir>/blog/proof-fit-<kernel>.md`. It must state that Jev only shortlists and `bazel build` decides, and must not edit proofs, code, or `FLOW_LEDGER.md`.

## Neon vs Helium routing table

| Task class | Owner | Why |
|---|---|---|
| Authoring `TARGET_SHEET.md`, freezing _oracle_, locking Regime A/B/C _contract_, partitioning lanes | **Neon Coordinator** | Sets soundness, backend scope, and target boundaries |
| Writing AnTT `specs/`, `Invariants.antt`, `proofs/`, induction lemmas, `fl_stays` / Jury / Lyapunov bounds | **Neon Implementer** | Proof synthesis requires high reasoning depth |
| Designing blocking, SoA layouts, Lookahead-K rewrites, `core::simd`, verified AVX-512 `asm fn` | **Neon Implementer** | Algebraic equivalence and register allocation under proof |
| Backport triage & writing clean idiomatic C / C++ / Rust backports | **Neon Implementer** | Must match upstream style, API contracts, and numerical scope |
| Reviewing child proofs, planted-bug rejection (Rattle and native tests), cross-lane integration, complete-series check | **Neon Coordinator** | Catches weak contracts, hidden axioms, and FFI regressions |
| Writing C ABI headers (`<slug>_rattle.h`), Bazel boilerplate, FFI parity drivers, `check.sh` runners | **Helium Helper** | Mechanically verified by compiler, Bazel, and exit codes |
| Running pinned benchmarks, `objdump -d`, `gcc -fstack-usage`, `zig cc` + `qemu-aarch64-static`, `clang-format`, ASan/UBSan | **Helium Helper** | Objective command-driven audits |
| Running remote Mac / Raspberry Pi verification & hardware benchmarks via T3 Connect | **Helium Helper** | Bounded remote test/bench script with exact output reporting |
| GEDK UI scaffolding + `SoftwareRunner` PNG captures (`rattlecage-synth`) | **Helium Helper** | Verified by `cargo check --offline` and visual audit by Neon |

## _Cleanroom_ brief contract

Every `delegate_task` child starts with zero parent history. Include all seven fields:

1. **Objective & stage:** exact kernel/module/task and stage name (`rattle-base`, `rattle-opt`, `backport`, `hw-verify`, or `gedk`).
2. **File ownership:** exact paths the worker may create or edit (strictly _disjoint_ from siblings; for remote hardware checks, restrict to `/tmp/<slug>-hw-check`).
3. **Locked _contract_ & _oracle_:** numerical regime (A/B/C), FP-contraction scope, golden fixture paths, independent reference, configurations to cover (default first), and exact tolerance.
4. **Canonical docs to read:** exact repo paths (`skills/rattle/SKILL.md`, `skills/antt/SKILL.md`, `TARGET_SHEET.md`, `FFI.md`, exemplar crate).
5. **Build & verification commands:** exact Bazel / CMake / Cargo / parity / stack-audit / benchmark commands that must exit `0`.
6. **Hard invariants:** 0 axioms, `proved = True` on core crates, zero unintended edits outside owned files, never push to `main`, and (for copyleft repos) the effective license and `rattlecage-copyleft` rules (zero edits to `$RATTLE_DSP`, matching SPDX headers in `rattle_opt/`).
7. **Return format:** concise structured summary with modified paths, exact commands and exit codes, hardware/compiler metadata, measured numbers with units, saved _red_ output for each regression test and planted bug, and any open goals or blockers.

## Integration & worktree hygiene

- Integrate one completed worktree at a time onto the coordinator branch, running the stage verification command after each landing.
- Keep `FLOW_LEDGER.md` and `TARGET_SHEET.md` owned by the lead coordinator.
- If a Neon implementer hits a stubborn AnTT goal after 20+ iterations, escalate that lemma/kernel to `thought_level: "xhigh"` or reshape the invariant/contract before retrying.
