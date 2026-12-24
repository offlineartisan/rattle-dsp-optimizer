> **Draft catalog for owner review (started 2026-12-23). Do not send anything from this file without explicit approval for that specific outlet and text.**
> Contacts below are public routes found on the outlet's own pages on 2026-12-23. Anything marked **verify** must be re-checked on the outlet's current contact page before use. Personal (non-press-office) addresses are deliberately not listed.

# Outreach catalog — TomoPy PR #678 / rattlecage story

## 0. Gate — read before contacting anyone

- [PR #678](https://github.com/tomopy/tomopy/pull/678) is **open and draft**, not merged. No outreach that says or implies "now available in TomoPy" until it merges.
- First contacts, in order: (1) TomoPy maintainers already on the PR (they may prefer to announce it themselves, or not at all), (2) Argonne/APS communications, (3) everyone else.
- One outlet at a time, one named text approved per outlet. No bulk mail, no purchased lists, no scraping user mailing lists.
- Every draft must carry the disclosures in §2. If a maintainer or facility comms office says no, the answer is no.

## 1. The story in plain English

**One line:** Software that rebuilds 3D X-ray images of batteries, fossils, rock and engineered parts is about to get roughly 3× faster, with identical results — because an AI-assisted workflow first proved a faster version correct in a research language, then ported it back to the original code.

**~50 words:** TomoPy turns thousands of X-ray shadow photos from synchrotron beamlines into 3D images. PR #678 rewrites its core reconstruction step so large scans finish in about a third of the time (independently measured ~2.8× on real APS data), bit-for-bit identical on the standard build. It was developed with `rattlecage`: the algorithm was rewritten in Anthropic's verified language Rattle, optimized there under formal proofs, and the winning design was backported to portable C and checked empirically.

**Who feels it:** scientists using TomoPy across disciplines — battery and fuel-cell research, additive manufacturing inspection, geology/carbon storage, materials under stress, paleontology and life-science imaging — plus the beamline facilities whose reconstruction servers serve all of them. Practical effect: overnight reconstruction queues shrink to an afternoon; researchers can check results while a sample is still mounted, instead of after scarce beamtime ends.

## 2. Fact sheet — the only claims drafts may use

- **Speed (independent):** measured by TomoPy maintainer @decarlof on real APS 2-BM data (2976×2976, 1500 angles): FBP 146.65 s → 53.03 s per slice (**2.77×**, Linux Xeon Gold 6326, GCC `-ffp-contract=off`) and 96.89 s → 33.51 s (2.89×, Apple M2 Pro); ART (2 iter) 360 s → 130 s (2.78× Linux, 2.19× macOS). Small-grid FBP: 4–7×.
- **Exactness:** 0 ULP vs `master` on the standard Linux build; tiny FMA rounding differences (~1e-6 max) under default Apple Clang. Say "identical on the standard build," never "proven identical everywhere."
- **Proof boundary:** formal Rattle/AnTT proofs cover only the separate x86-64 Linux Rattle kernels. The C code in PR #678 is **empirically** verified (parity, sanitizers, cross-arch tests) and must never be called formally verified.
- **Native Rattle comparison:** the proved Rattle kernels themselves run within ~10% of the C backport at full size on the author's Ryzen 9 7900X3D harness — the point of the backport is portability, not extra speed.
- **Scope:** `gridrec` is untouched. Loading, correction and saving steps are unchanged, so whole-pipeline gains are smaller than reconstruction gains.
- **Authorship:** AI agents wrote the patch, tests and PR text under human direction; the PR body discloses this. Keep that disclosure in every pitch — for science press it is part of the story, not a footnote.
- **Status:** draft PR, checks green, maintainer leaning toward merge pending other maintainers' view on AI-authored code of significant size. Never pitch it as accepted.

## 3. Catalog

Priority: **A** = direct TomoPy users/facilities (do first, after the gate), **B** = lab/funder press, **C** = specialist science press, **D** = developer/HPC press and conferences, **E** = general science media/creators (long shots, pitch last).

| Pri | Outlet / channel | Audience | Public contact route (checked 2026-12-23) | Pitch angle | Status |
|---|---|---|---|---|---|
| A | TomoPy project itself (GitHub) | TomoPy users & maintainers | [tomopy/tomopy PR #678](https://github.com/tomopy/tomopy/pull/678) — no email; ask maintainers on the PR | Offer a short "what changes for users" note for release notes/discussions; let maintainers own it | ☐ not contacted |
| A | Argonne / Advanced Photon Source (APS) | APS users, facility community | Press: `media@anl.gov` ([anl.gov/contact-us](https://www.anl.gov/contact-us)); APS pages route general inquiries via ANL | Home-institution story: APS-developed TomoPy, real 2-BM data, APS users gain ~3× reconstruction throughput | ☐ |
| A | lightsources.org | All 30 synchrotron/FEL facilities worldwide | `webmaster@lightsources.org` (Project Manager, per lightsources.org) | Facility-throughput story: same win applies at every TomoPy-using light source; ask about news/newsletter placement | ☐ |
| A | Diamond Light Source (UK) comms | Diamond users (heavy tomography community) | PR & communications via [diamond.ac.uk/Home/ContactUs](https://www.diamond.ac.uk/Home/ContactUs.html) — **verify address there** | Ask whether Diamond's tomography community wants the user-facing note once merged | ☐ |
| A | ESRF (Grenoble) press | ESRF users | `press@esrf.fr` (from ESRF press releases — **verify, dated**) | Same facility-throughput angle, European audience | ☐ |
| A | Other light sources (NSLS-II/BNL, ALS, DESY/PETRA III, SOLEIL, Australian Synchrotron, SLS) | Their tomography users | Each facility's press/user-office page — **research + verify per facility; do not guess addresses** | One short user note, adapted per facility only if they ask | ☐ research needed |
| B | DOE Office of Science | Funder, national-lab community | `news@science.doe.gov` (Office of Communications & Public Affairs, energy.gov) | DOE-funded open-source software, independently verified ~3× gain for user facilities | ☐ |
| B | Argonne feature / APS science highlight | General science readers via lab channels | Via `media@anl.gov` (APS science highlights are facility-curated) | Human story: seeing inside batteries/fossils 3× sooner during scarce beamtime | ☐ |
| C | Synchrotron Radiation News | Synchrotron professionals (the exact community) | Editorial office `altaylorsrn@gmail.com` — contact first; **no unsolicited manuscripts** | Short technical-news item on reconstruction throughput + verified-AI workflow | ☐ |
| C | Physics World (IOP) | Physicists, industry | Features pitches (~250 words): `pitches@physicsworld.com`; general: `pwld@ioppublishing.org` ([pitch guide](https://physicsworld.com/p/authors/features-pitch-guide/)) | Feature: "AI proved it, then ported it" — formal proofs meeting production science software | ☐ |
| C | Optics & Photonics News (Optica) | Optics/imaging community | Article ideas: `opn@optica.org` ([author page](https://www.optica-opn.org/home/author)) | Imaging-software angle; needs an optics hook, weakest of the C tier | ☐ |
| C | Microscopy / imaging trade (Microscopy Today, MSA channels) | Microscopists, imaging facilities | Outlet site contact/contribute pages — **research + verify** | Micro-CT workflow/UX angle for imaging facilities | ☐ research needed |
| D | HPCwire | HPC & facility computing | Editorial team via [hpcwire.com/about-hpcwire](https://www.hpcwire.com/about-hpcwire/) — **verify current news route there** | Server throughput at light sources; cache/TLB story in plain HPC terms | ☐ |
| D | SciPy / PyData / NumFOCUS community | Scientific-Python developers & users | Conference CFPs (SciPy 2026 CFP closed; target next cycle) + NumFOCUS blog — **verify route** | Talk/post: "proved in Rattle, backported to C" workflow for legacy scientific kernels | ☐ |
| D | GitHub community / changelog channels | Open-source maintainers | GitHub Blog pitch route — **research + verify** | Case study in disclosed, maintainer-reviewed AI contribution at scale | ☐ research needed |
| E | SciShow / Complexly (Hank Green) | General public, millions | No public pitch email found 2026-12-23; route via [complexly.org](https://complexly.org) — **research before any approach** | Long shot: "scientists 3D-scan batteries with a particle accelerator, and the pictures just got 3× faster to develop" — needs a visual hook and merged status | ☐ research needed |
| E | Science Friday (NPR/WNYC) | General public, radio/podcast | Story route via [sciencefriday.com](https://www.sciencefriday.com) contribute/contact pages — **verify; no direct pitch address confirmed** | Segment-sized version of the same story, with a scientist user as voice | ☐ research needed |
| E | Quanta, Science News, New Scientist, Ars Technica (science desk) | General science readers | Each outlet's tips/pitch page — **research + verify per outlet** | Only with merged status + a facility scientist willing to be quoted | ☐ research needed |

### Discipline lenses (adapt the same pitch, don't write five stories)

- **Batteries / energy storage:** in-situ scans repeated for hours–days; faster feedback while the cell is still cycling.
- **Additive manufacturing / aerospace parts:** overnight inspection queues shrink; iterative methods become practical for noisy scans.
- **Geology / carbon storage:** pore-scale flow volumes reconstructed sooner between experimental stages.
- **Life science / paleontology / heritage:** one-off maximum-resolution volumes (e.g. the real tooth dataset used in testing) finish same-day.
- **Beamline operations (any discipline):** ~3× server throughput = more users served per allocated day; no user code changes.

## 4. Draft skeleton (fill only after the gate)

Subject options: `Merged TomoPy speedup (~3×, identical results) — built with a verified-language workflow` / `What changes for TomoPy users in [release]`

1. One sentence: who you are, that you are the contributor on PR #678, and that it has merged in release X (link).
2. The plain-English gain (§1) + the independent numbers (§2), with platform/flags named.
3. How it was built: `rattlecage` in 3 sentences (Rattle rewrite → proofs held while optimizing → portable C backport, empirically tested), with the proof-boundary sentence verbatim.
4. The AI disclosure, in your own voice, plus "happy to connect you with the maintainers / an APS user."
5. Offer: 20-minute call, images/volume renders if the facility approves them, or a 300-word contributed note.
6. Close: no embargo games, no exclusivity unless asked.

## 5. Tracking

| Outlet | Contact route used | Date sent | Text version | Reply | Follow-up date | Outcome |
|---|---|---|---|---|---|---|
|  |  |  |  |  |  |  |

## 6. Do / don't

- **Do** lead with the user benefit, cite @decarlof's independent numbers over our own, and link the PR/release.
- **Do** ask Argonne/APS comms before using facility names, data, or images in press material.
- **Don't** call the C backport "formally verified," annualize facility-wide savings, or quote synchrotron users who haven't agreed to be quoted.
- **Don't** contact SciShow-tier outlets before merge — a draft PR is not a story yet, and burning a first impression on "might merge" wastes the one shot.
