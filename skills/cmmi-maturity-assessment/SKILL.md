---
name: cmmi-maturity-assessment
description: Run an adaptive, evidence-based CMMI v2.0-style maturity assessment of a single process or a whole program, then produce a polished HTML scorecard with the rating rationale and a roadmap to the next level. Use when the user asks to rate/assess the CMMI or maturity level of a process or program (e.g. "rate the maturity of our vulnerability management", "what CMMI level is our security program"), or asks for a maturity gap analysis or improvement roadmap. Assesses a curated, security/IT-focused subset of practice areas.
---

# CMMI Maturity Assessment

## Purpose

Turn a conversation and a handful of evidence artifacts into a defensible, **indicative** CMMI v2.0-style maturity rating — for one process or an entire program — plus a clear picture of *why* it rates where it does and *what to do* to reach the next level. The final deliverable is a polished HTML scorecard.

> **This is an indicative self-assessment, not an official CMMI appraisal.** CMMI is ISACA's proprietary model; official ratings require a certified Lead Appraiser and a formal (SCAMPI/benchmark) appraisal. This skill structures a self-assessment on the *public* framework and confers no official rating. Say so in every deliverable.

## When to use

- "Rate/assess the CMMI (or maturity) level of `<process or program>`."
- "Do a maturity gap analysis / where are we vs. Level 3."
- "Build a roadmap to raise the maturity of `<area>`."

**Not for:** an official appraisal (route to a certified Lead Appraiser), or a security-control decision (use `security-control-review`).

## Scope of the model (curated subset)

This skill assesses a **security/IT-focused subset of CMMI v2.0 Practice Areas** across all four categories. Full definitions in [`references/cmmi-v2-structure.md`](references/cmmi-v2-structure.md):

| Category | Practice Areas assessed |
|----------|-------------------------|
| Doing | PQA (Process Quality Assurance) |
| Managing | PLAN (Planning), MC (Monitor & Control), RSK (Risk & Opportunity Mgmt), IRP (Incident Resolution & Prevention) |
| Enabling | CM (Configuration Management), CAR (Causal Analysis & Resolution), GOV (Governance) |
| Improving | PCM (Process Management), MPM (Managing Performance & Measurement) |

## Workflow (adaptive)

**Phase 0 — Scope.** Ask: single process or whole program? Which of the subset PAs are in scope (default: all 10 for a program; a relevant handful for a single process)? Capture context — domain, team size, and the **target level**. Load the matching question set.

**Phase 1 — Screening.** Ask ~12 screening questions (1–2 per capability area) from [`references/question-bank.md`](references/question-bank.md) to place a *provisional* capability level on each in-scope PA. No evidence yet.

**Phase 2 — Adaptive drill-down + evidence.** For PAs that scored low, borderline, or high-but-unverified, ask the targeted follow-ups and **request specific evidence** (policy/process docs, metrics/dashboards, cadence records, tickets, training records). Grade against the institutionalization ladder in [`references/capability-levels.md`](references/capability-levels.md). Mark any unevidenced claim **self-reported**.

**Phase 3 — Score.** Assign each PA a capability level (0–5) and roll up per [`references/scoring-model.md`](references/scoring-model.md): report both a **staged** view (highest level fully satisfied) and an **indicative** weighted score, plus an overall **confidence** driven by evidence coverage.

**Phase 4 — Deliver.** Build the HTML scorecard from [`assets/scorecard-template.html`](assets/scorecard-template.html) and publish it as an Artifact. Generate the roadmap using [`references/roadmap-patterns.md`](references/roadmap-patterns.md).

> Before publishing the scorecard artifact, load the `artifact-design` skill (and `dataviz` for the heatmap colors), per repo/Artifact guidance.

## Output

A polished, theme-aware HTML scorecard:
- Header: overall staged ML + indicative score, scope, date, confidence.
- Practice-area heatmap (category × PA, colored by level).
- Per-category shape (radar/bars).
- PA detail table: current / target / evidence seen / gap.
- Rating rationale (tied to evidence).
- Roadmap to the next level: prioritized actions, each with the evidence to produce.
- Appendix: evidence log, assumptions, self-reported items, disclaimer.

## Notes / guardrails

- **Indicative, not official** — repeat the disclaimer in the deliverable.
- **Evidence-gated** — never assert a level without corroboration; label self-reported items and cap confidence when evidence is thin.
- **Staged ratings are pass/fail** — you only "achieve" ML*n* when every in-scope PA meets it; the decimal score is for communication only.
- **Reference intent, not licensed text** — describe practice-area purpose in plain language; do not reproduce ISACA's proprietary model statements verbatim.
- **Human sign-off** before any external, audit, or board use.
