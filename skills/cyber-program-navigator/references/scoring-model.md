# Scoring Model

Mechanical rules so scores are repeatable across runs. Every category score is one of 0–4 with a fixed meaning, plus a confidence tag.

## Category maturity scale (0–4), aligned to CSF tier language
| Score | Label | Meaning |
|-------|-------|---------|
| **0** | Not Performed | No practice exists. |
| **1** | Partial / Ad-hoc | Happens inconsistently, undocumented, person-dependent. |
| **2** | Risk-Informed / Documented | Documented and approved, applied in most cases. |
| **3** | Repeatable / Managed | Consistently practiced, reviewed, with assigned ownership and metrics. |
| **4** | Adaptive / Optimized | Measured, continuously improved, informs business decisions. |

Graded answer options map **directly** to scores — always offer them in this order:
`never (0) / ad-hoc (1) / documented (2) / measured (3) / optimized (4)`.
`"I don't know"` → score as a **visibility gap**: record `null` score, confidence `unknown`, and flag it (a visibility gap is itself diagnostic).

## Confidence tag (per category)
| Tag | When |
|-----|------|
| `evidence-backed` | Score supported by an uploaded artifact and/or a live tool export. |
| `attested` | Score supported only by a verbal/questionnaire answer. |
| `unknown` | User answered "don't know" — visibility gap. |

The dashboard renders `attested`/`unknown` differently (hatched/outlined) so leaders see how much of the picture is evidenced.

## CIS safeguard status (tracked separately)
Each in-scope safeguard: `implemented` / `partial` / `not-implemented` / `N-A`. This yields a hard **coverage %** within the chosen IG that complements the softer maturity scores. Report the **IG1 hygiene completion %** on its own — it's a number worth escalating upward.

## Roll-up
- **Function score = mean of its category scores**, but the dashboard **always shows the distribution, not just the mean** — one `0` inside a 2.8 average is exactly what a leader must see. Never hide a zero behind an average.
- **Overall program health** = mean of the six function scores, shown with the current-vs-target radar.

## Gap computation
For each category: `delta = target − current`. Flag a **critical gap** if any of:
- `delta ≥ 2`, or
- category score is `0`, or
- any **IG1** safeguard mapped to it is `not-implemented`.

Critical gaps are what seed Phase 4 initiatives. Order them by `delta`, then by function priority from the target profile (a gap under a Tier-4 target outranks the same gap under a Tier-2 target).

## Worked mini-example
PR.AA target 3, current 1, evidence-backed, and CIS 5/6 have an unimplemented IG1 safeguard → `delta = 2` **and** IG1 miss → **critical gap**, high priority (PR usually a high-tier target) → seeds an "MFA / access-review" initiative showing `PR.AA 1 → 3`.
