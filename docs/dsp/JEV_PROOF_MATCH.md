# Matching hot kernels to existing proofs with Jev

When the flow reaches a new library's hot kernels, the first question is whether a proof already exists for each one: whether some `dsp_core` entry computes exactly the same thing, in the same operation order, so the kernel can call it and reuse its contract. Answering that by reading code is slow, and it gets slower as `dsp_core` grows. [Jev](https://docs.typesafe.ai) is a small classifier model that returns typed answers (a choice from a list, a yes/no probability) to narrow questions. This page tests whether it can make that match.

## How it fits

Jev proposes and the proof checker decides. A wrong match costs one failed `bazel build` (seconds), because a kernel that calls the wrong `dsp_core` entry can't prove its own contract. A missed match costs a proof written from scratch. So the matcher only has to be good at shortlisting; correctness never depends on it.

This is Step 3 of the `rattlecage` skill:

```sh
python3 docs/dsp/tools/jev_proof_match.py match kernel.rt --source "liquid-dsp dotprod, C, -O3 -ffp-contract=off"
# match: cmul32 (p=0.95; ranked cmul32 0.95, none 0.04, cmul_f32x8 0.01; reusable=0.85)
# advice: call cmul32 and build
```

1. The tool reads every `pub fn` in `proofs/dsp_core/src/lib.rt` (doc comment, signature and body) as the candidate list, so new `dsp_core` kernels are offered with no edit here. `candidates` prints the list.
2. It sends the kernel code with that list and asks two independent questions: **match** (choice: which entry computes exactly this, or `none`) and **reusable** (yes/no: does any entry compute exactly this).
3. Its advice follows one rule: if the top choice has probability ≥ 0.8, try it alone; otherwise try the top two, one build each. If the answer is `none`, prove the kernel locally, and add it to `dsp_core` once a second library needs it. `--json` prints the same as a record for scripts.
4. After changing `dsp_core`'s kernels or this tool, run `pilot`: it replays the 14 known cases below and exits `2` if any choice changes.

It needs `TYPESAFE_API_KEY` (or `--provider openrouter` with `OPENROUTER_API_KEY`) and the jev skill's `scripts/jev.py` (or `--jev` / `JEV_SCRIPT`). A missing or rejected key exits `1`; the flow then falls back to matching by reading.

## Pilot

[`tools/jev_proof_match.py`](tools/jev_proof_match.py) runs 14 cases: 9 kernels whose `dsp_core` entry is known from the 26 migrations, 3 that the migrations had to keep local (non-FMA power, FIR accumulate, binary64 complex multiply), and 2 constructed decoys. Function names were neutralized and contracts removed, so no spec name gives the answer away. One case is upstream C (kissfft's `C_MUL` macro), the rest Rattle. Run on 2026-12-21 against TypeSafe's `jev-1.13.0`, about 25,000 input tokens in total. This first run used hand-written descriptions of each entry's operation order:

| Case | Known answer | Jev's choice | p | Runner-up |
|---|---|---|---:|---|
| kissfft split complex multiply, 8 lanes | `cmul_f32x8` | `cmul_f32x8` | 0.97 | none 0.02 |
| kissfft split complex multiply, 4 lanes | `cmul_f32x4` | `cmul_f32x4` | 0.90 | none 0.09 |
| volk FMA complex multiply | `cmul_fma_f32x8` | `cmul_fma_f32x8` | 0.96 | none 0.03 |
| volk FMA complex multiply, other fusion | `cmul_dot_fma_f32x8` | `cmul_dot_fma_f32x8` | 0.66 | `cmul_fma_f32x8` 0.20 |
| volk squared magnitude, FMA | `magsq_fma_f32x8` | `magsq_fma_f32x8` | 0.98 | none 0.02 |
| arrus_das demodulation (renamed `re, im, c, s`) | `cmul_f32x8` | `cmul_f32x8` | 0.95 | none 0.04 |
| pocketsdr `cmul2` (helper-call style) | `cmul32` | `cmul32` | 0.96 | none 0.04 |
| kissfft upstream C `C_MUL`, `-ffp-contract=off` | `cmul32` | `cmul32` | 0.84 | none 0.16 |
| obspy scalar multiply | `mul32` | `mul32` | 1.00 | add32 0.00 |
| sonora power `re*re + im*im`, no FMA | none | none | 0.90 | `magsq_fma_f32x8` 0.09 |
| futuredsp FIR accumulate | none | none | 0.98 | add32 0.01 |
| radar_toolkit complex multiply in binary64 | none | none | 0.98 | `cmul_f32x4` 0.02 |
| decoy: conjugate product | none | none | 0.92 | `cmul_f32x8` 0.07 |
| decoy: FMA fused on the other product | none | none | 0.65 | `cmul_fma_f32x8` 0.17 |

**14 of 14 choices matched.** The two lowest probabilities (0.65, 0.66) are exactly the cases where the difference is only which product gets fused into the FMA, and in both the runner-up was the near neighbor. The probability is therefore a useful signal: high means try one build, low means try the top two. The yes/no **reusable** question was less sharp (0.49 on the non-FMA power, 0.62 on the C macro), so the workflow relies on the choice, and treats `reusable` only as a cross-check.

A second run, with the candidate list generated from `dsp_core`'s code as the tool now does, again matched 14 of 14, with higher probabilities: 0.88 to 1.00, including 0.98 on the FMA-fusion case that scored 0.66 before. Showing Jev the kernel bodies works better than describing them. Part of that gain is that several pilot kernels are textually close to their `dsp_core` body; the renamed arrus_das kernel (0.93) and the upstream C macro (0.92) are the fairer tests.

Limits: 14 cases is a pilot, not a calibration. It doesn't test multi-step kernels where only part of the body matches, or kernels written as loops over interleaved arrays.

## Next steps

1. **Offer lemmas and specs too**, not just the 18 Rattle kernels, so a proof can also find the `dsp_core` lemma it needs.
2. **Calibrate on the full migration history.** The 26 migrations give a few hundred labeled (kernel or lemma → `dsp_core` entry or none) pairs from `git diff`. Running them all sets the probability threshold from data and shows which entry pairs Jev confuses.
3. **Part-of-body matching.** Split a kernel into its straight-line blocks and match each block, so a butterfly that contains a complex multiply finds `cmul_f32x8` for that block.
4. **Route the optimization step, not just the proof.** The same pattern can pick which proof pattern from [PROOF_PATTERNS.md](PROOF_PATTERNS.md) or which roofline step from the flow skill's Step 4 to try first, given the kernel and its recorded hot path and call shape. The `FLOW_LEDGER.md` files of the finished libraries record which optimizations were kept and what each gained, which is the ground truth to check that against. This is the part that shortens the search for the fastest version, rather than only the proof work.
5. **Use the logged results.** Step 3 records each suggestion and its build result in `FLOW_LEDGER.md`; collected across libraries, those are the calibration set for item 2.
