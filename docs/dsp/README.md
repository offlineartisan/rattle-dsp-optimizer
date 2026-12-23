# Verified Signal Processing with Rattle + AnTT

This directory documents our methodology for designing, proving, and optimizing **general-purpose digital signal processing (DSP)** systems in [Rattle](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md) + [AnTT](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/antt/README.md) down to [x86-64 machine code](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/x86-model/README.md).

Paths under `prototypes/` and `dsp_flow/` in these documents name earlier work that is not part of this repository.

Music and audio synthesis (`prototypes/p01`–`p10`, `router_floor`, `synth_lab`) served as our initial proving ground — a high-pressure, audible laboratory combining tight real-time deadlines, deep recursive feedback, polyphonic SIMD parallelism, spectral transforms, and live online adaptation. The underlying mathematics, proof techniques, and hardware-floor engineering are **domain-agnostic**: the exact same verified primitives apply to control systems, robotics, software-defined radio (SDR), radar/sonar, biomedical and industrial sensing, instrumentation, and streaming numerical pipelines.

## Reading Map

| Document | What It Covers |
|---|---|
| **[`APPROACH.md`](APPROACH.md)** | **The core methodology**: why Rattle + AnTT is uniquely effective at uncovering DSP proofs, the Two-Floor Proof Ladder (exact algebra $\to$ machine numerics $\to$ ISA), the 5-stage proof-driven optimization loop, the 3 explicit trust tiers, and honest boundaries of what formal proofs do and do not guarantee. |
| **[`PROOF_PATTERNS.md`](PROOF_PATTERNS.md)** | **Reusable proof & engineering catalog**: the 10 mechanized DSP proof patterns already proven in this repository (with direct source links), plus hard-won microarchitectural and numerical lessons learned along the way. |
| **[`DSP_CORE.md`](DSP_CORE.md)** | **Shared proofs**: the standalone portable [`proofs/dsp_core`](../../proofs/README.md) module (`@rattle_dsp_proofs//dsp_core`) that external forks depend on instead of reproving complex multiplies, SIMD lane facts, canonicalization and the ℤ → ℚ embedding; how to use it, and the duplicate scan ([`tools/dup_scan.py`](tools/dup_scan.py)) that ranks what to move next. |
| **[`LICENSING.md`](LICENSING.md)** | **Licensing & copyleft policy**: three-layer separation between MIT `proofs/dsp_core/` and copyleft fork `rattle_opt/` trees, license compatibility matrix (GPLv3, GPLv2-only, LGPL, MPL), cleanroom promotion gate, per-fork checklist, and contributor provenance rules. |
| **[`MIGRATION_PLAN.md`](MIGRATION_PLAN.md)** | **Fork migration & slimming plan**: batch schedule and automation ([`tools/migrate_to_fork.py`](tools/migrate_to_fork.py)) for moving the 63 converted libraries into per-library direct forks under `~/code/rattle-scratchpad/<FORK>` on branch `rattle-opt` and slimming `rattlecage`. |
| **[`JEV_PROOF_MATCH.md`](JEV_PROOF_MATCH.md)** | **Proof matching**: using the Jev classifier to shortlist which `dsp_core` entry a new hot kernel can reuse (the proof checker confirms), with a 14-case pilot ([`tools/jev_proof_match.py`](tools/jev_proof_match.py)) and next steps toward routing optimizations. |
| **[`DOMAINS.md`](DOMAINS.md)** | **Beyond music**: a concrete map from our already-verified primitives to non-audio DSP domains (control/robotics, SDR/RF/radar, biomedical/industrial sensing, grid/instrumentation, adaptive physical models), plus the highest-leverage domain-agnostic primitives to build next. |
| **[`TARGETS.md`](TARGETS.md)** | **Open-source conversion shortlist**: 55 scouted live C/C++/Rust DSP repositories across nine non-audio domains, ranked into Wave 1–3 quick wins and benchmarkable flagships with licenses, core files, proof obligations, and Linux test harnesses. |
| **[`DOWNSTREAM.md`](DOWNSTREAM.md)** | **Downstream impact**: which open-source projects depend on each converted library, how each consumes it, where our ledger baselines differ from what dependents actually run, and the gated plan (re-baseline, adapter, profile, A/B measure) for demonstrating speedups inside dependents. Per-library detail lives in [`downstream/`](downstream/). |

## Related Workspace Artifacts

- [Rattle Threat Model (`rattle/docs/THREAT_MODEL.md`)](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md) — Exact trusted computing base and assumptions behind machine-code verdicts.
