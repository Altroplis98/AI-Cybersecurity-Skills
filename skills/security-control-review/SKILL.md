---
name: security-control-review
description: Assess a proposed security control, policy, exception, or change and produce a decision memo. Use when the user asks to review a control/policy, evaluate a risk-acceptance or exception request, or decide whether a proposed change is acceptable from a security-governance standpoint. Evaluates against risk, compliance, cost/benefit, and precedent, and returns a recommendation (Approve / Approve-with-conditions / Reject).
---

# Security Control Review

## Purpose

Give a security manager a repeatable way to review a proposed control, policy change, or exception request and produce a structured, defensible **decision memo** — the kind you can attach to a change ticket or bring to a risk committee.

## When to use

- Reviewing a proposed security control or a change to an existing one.
- Evaluating a policy or standard change.
- Assessing a risk-acceptance / exception / waiver request.
- Deciding whether a proposed change is acceptable from a governance lens.

**For a deep multi-role board review** (Engineer → Architect → Manager → CISO), use the `review-board` skill instead — this skill is the lighter, single-pass manager review.

## Inputs

A description of the proposal: what's being changed/requested, the driver, affected systems/data, and any constraints (budget, deadline, compliance scope). Ask for the risk framework in use if it matters (e.g. NIST CSF, ISO 27001, CIS).

## Workflow

1. **Frame the proposal.** Restate what's being decided and the business driver in one paragraph.
2. **Risk analysis.** What threat/risk does it address or introduce? Likelihood × impact before and after. Note residual risk. See [`references/review-dimensions.md`](references/review-dimensions.md).
3. **Compliance & policy fit.** Map to relevant frameworks/obligations and internal policy. Flag conflicts.
4. **Cost vs. benefit.** Implementation + operational cost against risk reduction. Cheaper/stronger alternatives?
5. **Precedent & scope.** Does approving this set a precedent? Is it a one-off exception or a standing change?
6. **Decision.** Recommendation with conditions and an expiry/review date for exceptions.

## Output

A decision memo:

- **Proposal summary** (1 paragraph).
- **Recommendation:** Approve / Approve-with-conditions / Reject + one-line rationale.
- **Risk assessment:** inherent vs. residual, key risks.
- **Compliance mapping:** frameworks touched, gaps.
- **Cost/benefit:** brief.
- **Conditions & review date:** for conditional approvals and exceptions.
- **Dissenting considerations:** the strongest argument against the recommendation.

## Notes / guardrails

- State assumptions explicitly; a governance memo is only as good as its inputs.
- Risk acceptance is a business decision — recommend, and name who owns the acceptance (data/system owner, CISO).
- Every exception gets an expiry and a review date; no open-ended waivers.
- Keep the dissent section honest — surfacing the counterargument is the point.
