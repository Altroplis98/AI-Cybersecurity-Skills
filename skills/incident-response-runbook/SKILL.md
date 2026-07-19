---
name: incident-response-runbook
description: Drive a security incident through a structured lifecycle and keep a running record. Use when the user declares or suspects an incident (malware, account takeover, data exposure, ransomware, unauthorized access) and needs to triage, contain, eradicate, recover, and document it. Produces per-phase action lists, an incident timeline, and a post-incident report.
---

# Incident Response Runbook

## Purpose

Give a responder a structured, phase-by-phase workflow (aligned to NIST SP 800-61) that turns a chaotic incident into a documented, decision-driven response — and produces the post-incident writeup at the end.

## When to use

- An incident is declared or strongly suspected and needs to be worked.
- A responder wants a checklist + timeline for a specific incident type.
- You need to produce the after-action report from an incident's facts.

**Do not use** for single-email "is this phishing" questions — use `phishing-triage`. For a policy/control decision, use `security-control-review`.

## Inputs

Incident type (or symptoms), affected assets/accounts, detection source, and any timeline facts known so far. The skill will ask for what's missing per phase.

## Workflow (NIST 800-61 lifecycle)

1. **Preparation check.** Confirm authority to act, who the incident commander is, and comms channel. (Skip fast if mid-incident.)
2. **Detection & Analysis.** Establish scope: what happened, which assets/identities/data, confidence, and severity. Assign a severity (see [`references/severity-matrix.md`](references/severity-matrix.md)).
3. **Containment.** Short-term (isolate host, disable account, block IOC) then long-term. Record every action with a timestamp.
4. **Eradication.** Remove the root cause — malware, persistence, unauthorized access, compromised credentials.
5. **Recovery.** Restore systems, validate integrity, monitor for recurrence, define exit criteria.
6. **Post-Incident.** Produce the after-action report: timeline, impact, root cause, what worked, gaps, and remediation actions with owners.

Use type-specific steps from [`references/playbooks.md`](references/playbooks.md) (ransomware, account takeover, data exposure, malware).

## Output

Maintained throughout the incident:

- **Severity + scope statement.**
- **Phase action log:** each action with timestamp, owner, and result.
- **Incident timeline:** chronological, source-attributed events.
- **Post-incident report:** executive summary, timeline, root cause, impact, lessons learned, remediation table (action / owner / due).

## Notes / guardrails

- Preserve evidence before destructive containment where feasible (memory, logs, disk images) — note when you skip it and why.
- Distinguish **confirmed** facts from **assessed/assumed** in the timeline.
- Legal/regulatory notification obligations (breach thresholds) are flagged, not decided here — route to counsel/CISO.
- Containment decisions with business impact need the incident commander's sign-off; surface the tradeoff, don't unilaterally act.
