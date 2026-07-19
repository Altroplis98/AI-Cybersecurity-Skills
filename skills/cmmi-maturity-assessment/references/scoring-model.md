# Scoring Model

Produce **three things**: a per-PA capability level, an overall rating (two views), and a confidence score.

## 1. Per-PA capability level (0–5)
Assign using the ladder in `capability-levels.md`. A PA earns level *n* only if levels 1…*n* are all satisfied with evidence. Record for each PA:
- `level` (0–5), `target` (from Phase 0), `evidence` (what was seen), `self_reported` (bool), `gap` (one line).

## 2. Overall rating — two views

### Staged view (the honest CMMI answer)
Maturity is **pass/fail per level across all in-scope PAs**:
> **Maturity Level = the highest level L such that every in-scope PA is at capability level ≥ L.**

So one PA at CL1 holds the whole program at ML1, regardless of others. Report it plainly, and name the PA(s) holding it back ("ML2 achieved; ML3 blocked by RSK and MPM at CL2").

### Indicative view (for communication only)
A weighted mean for a sense of trajectory — **clearly labelled indicative, not an official level**:
```
indicative = Σ(weight_i × level_i) / Σ(weight_i)
```
- Default weights = 1 (equal). Optionally weight GOV, RSK, IRP higher for security programs — state the weighting.
- Present as e.g. "≈ 2.6 (indicative), staged ML2, trending ML3".

## 3. Confidence
Confidence reflects how much of the rating is evidenced, not self-reported.

| Confidence | Condition |
|-----------|-----------|
| **High** | ≥ ~80% of in-scope PAs evidenced; key PAs (GOV/RSK/IRP) all evidenced. |
| **Medium** | ~50–80% evidenced, or a key PA self-reported. |
| **Low** | < ~50% evidenced, or scope/context thin. |

Cap the overall confidence at **Medium** whenever any level-determining PA is self-reported.

## Single process vs program
- **Single process:** score only the relevant PAs; the staged level is over those PAs. Say the scope explicitly.
- **Program:** score all in-scope PAs; the staged level is the program roll-up. Optionally show sub-rollups per category.

## Worked example
In-scope: GOV 3, PLAN 3, MC 2, RSK 2, IRP 3, CM 3, CAR 1, PQA 2, PCM 3, MPM 2.
- Staged ML = **1**? No — all PAs ≥1, and all ≥... lowest is CAR at 1 → **staged ML1** (CAR blocks ML2).
- Indicative = (3+3+2+2+3+3+1+2+3+2)/10 = **2.4**.
- Report: *"Staged ML1 (blocked by CAR at CL1); indicative ≈ 2.4, trending ML2–3. Confidence Medium."*
- This is why the roadmap targets the **blocking** PAs first.
