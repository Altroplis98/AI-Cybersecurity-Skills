# Scoring Model

Mechanical rules so scores are repeatable across runs. Every category is scored on one 0–3 scale with fixed meanings, plus a confidence tag. This is the same scale used for CIS safeguard gap assessments, so a control never shows two different scores.

## Scale (0–3)
| Score | Label | Meaning |
|-------|-------|---------|
| **0** | Not implemented | No practice exists. |
| **1** | Partial / ad hoc | Happens inconsistently or depends on one person. |
| **2** | Implemented, with gaps | In place, but not on all assets, or undocumented. |
| **3** | Verified | Implemented, documented, and verified by evidence. |

Graded answer options map **directly** to scores — always offer them in this order:
`not in place (0) / ad hoc (1) / in place with gaps (2) / in place, documented and verified (3)`.

**A 3 needs proof.** A verbal answer alone is capped at 2, however confident it sounds.

**Rolled-up scores.** If a CIS safeguard assessment exists (for example, a scored workbook), use the average of the mapped safeguard scores as the category score instead of re-asking. Decimals such as 2.4 are expected. Score Govern and any category with no mapped safeguards directly.

**These are not CSF Tiers.** NIST Tiers (1–4) describe how rigorous risk governance is. Don't use them as scores or targets.

`"I don't know"` → score as a **visibility gap**: record `null` score, confidence `unknown`, and flag it (a visibility gap is itself diagnostic).

## Confidence tag (per category)
| Tag | When |
|-----|------|
| `evidence-backed` | Score supported by an uploaded artifact and/or a live tool export. |
| `attested` | Score supported only by a verbal/questionnaire answer. Maximum score 2. |
| `unknown` | User answered "don't know" — visibility gap. |

The dashboard renders `attested`/`unknown` differently (hatched/outlined) so leaders see how much of the picture is evidenced.

## CIS safeguard status (tracked separately)
Each in-scope safeguard: `implemented` / `partial` / `not-implemented` / `N-A`. This yields a hard **coverage %** within the chosen IG that complements the category scores. When safeguards are scored 0–3: `3` = implemented, `1–2` = partial, `0` = not-implemented. Report the **IG1 hygiene completion %** on its own — it's a number worth escalating upward.

## Roll-up
- **Function score = mean of its category scores**, but the dashboard **always shows the distribution, not just the mean** — one `0` inside a 2.4 average is exactly what a leader must see. Never hide a zero behind an average.
- **Overall program health** = mean of the six function scores, shown with the current-vs-target radar. Leave `null` scores out of averages and report them as visibility gaps.

## Gap computation
For each category: `delta = target − current`. Flag a **critical gap** if any of:
- `delta ≥ 2`, or
- category score is `0`, or
- any **IG1** safeguard mapped to it is `not-implemented`.

Critical gaps are what seed Phase 4 initiatives. Order them by `delta`, then by function priority from the target profile (a gap under a target of 3 outranks the same gap under a target of 2).

## Worked mini-example
PR.AA target 3, current 1, evidence-backed, and CIS 5/6 have an unimplemented IG1 safeguard → `delta = 2` **and** IG1 miss → **critical gap**, high priority (PR usually a high-tier target) → seeds an "MFA / access-review" initiative showing `PR.AA 1 → 3`.

## Operations and scores
When the `architecture-to-operations` skill is in use, completed tasks feed `evidence_register`.
- Passed, on-time tasks are evidence that can support a 3. They never raise a score automatically; the assessor decides.
- A category at 3 with overdue or failed tasks appears under **Scores to revisit** on the Operations tab, because it may no longer be verified.

## Converting a v1 (0–4) assessment
Run `python3 scripts/migrate_state.py old.json new.json`. Scores 0, 1 and 2 carry over. An old 3 or 4 becomes 3 only if it was evidence-backed; otherwise it becomes 2. The script lists every score to confirm.
