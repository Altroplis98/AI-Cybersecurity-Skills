# Question Bank

Ask **only what evidence hasn't already answered.** Use graded options that map to scores (`never/ad-hoc/documented/measured/optimized → 0–4`). Batch 4–6 at a time. Accept skip / N-A / "don't know" without argument.

---

## §Phase0 — Context interview (10–12 questions max)
1. Industry, org size (headcount / revenue band), geographic footprint?
2. Regulatory & contractual obligations in scope? (SOX, PCI DSS, HIPAA, CMMC, state privacy, cyber-insurance requirements, key customer security addenda)
3. Crown jewels — the 3–5 assets/systems/data types whose compromise would hurt most?
4. IT environment shape: cloud providers, on-prem footprint, OT/ICS presence, remote-workforce %?
5. Security team shape: headcount, reporting line, budget authority, MSP/MSSP relationships?
6. Risk appetite expressed (formally or informally)? Board- or exec-level security mandates?
7. Recent history: incidents, audit findings, pen-test results, insurance renewals that changed requirements?
8. Roadmap time horizon: 12, 18, or 36 months?

### Target-tier setting (per function, after context)
For each of GV/ID/PR/DE/RS/RC, propose a target Tier 1–4 with a one-line plain-English rationale and a concrete example. Bias defaults from context, e.g.:
- Regulated data / audit pressure → push **GV, ID, PR** to Tier 3.
- OT/ICS present or prior incident → push **DE, RS** up.
- Immature/young program → **RC** may start at Tier 2 and rise later.
Let the user override each and **record the rationale** — it reappears in roadmap justifications.

### Scoping
- CIS Implementation Group: IG1 / IG2 / IG3?
- Assessment granularity: category-level (default) vs subcategory (v1 = category only).
- Anything explicitly out of scope (subsidiary, separately-assessed OT network)?

---

## §Phase2 — Assessment questions by function
Style: ask about **observable practice, not aspiration** ("When did you last test a backup restore?" not "Do you have backup procedures?"). Each question maps to CSF categories (shown) and, behind the scenes, to CIS controls (see `csf-cis-mapping.md`). Users don't see IDs unless they ask.

### GOVERN
- Is there an approved security policy suite, and when was it last reviewed? *(GV.PO)*
- Who owns cyber risk, and how is it reported to leadership/board? *(GV.RR, GV.OV)*
- Is there a documented risk management strategy and risk appetite? *(GV.RM)*
- How are third-party/supply-chain risks assessed before and during engagements? *(GV.SC)*

### IDENTIFY
- How complete and current is your hardware/software/cloud asset inventory, and who maintains it? *(ID.AM)*
- How often, and how formally, do you run risk assessments? *(ID.RA)*
- How are lessons/improvements captured and fed back into the program? *(ID.IM)*

### PROTECT
- MFA coverage: all users, admins only, legacy exclusions? How are access reviews done and how often? *(PR.AA)*
- Security awareness + phishing simulation: cadence, coverage, results tracked? *(PR.AT)*
- Data classification and encryption at rest/in transit — standard and enforced? *(PR.DS)*
- Hardening/secure-config baselines and patch/vuln SLAs — documented and measured? *(PR.PS)*
- Backup/immutability and infrastructure resilience — tested restores? *(PR.IR)*

### DETECT
- What log sources feed your SIEM, what % of critical sources, and what retention? *(DE.CM)*
- Who reviews alerts, is there detection engineering, and is coverage 24×7? *(DE.AE)*

### RESPOND
- Is there an IR plan with playbooks, and when was it last exercised (tabletop/live)? *(RS.MA)*
- How are incidents analyzed and root-caused? *(RS.AN)*
- Reporting/comms during incidents — internal, regulatory, customer? *(RS.CO)*
- How are incidents contained/mitigated — documented, measured (MTTR)? *(RS.MI)*

### RECOVER
- Is there a tested BC/DR plan with RTO/RPO, and recent restore evidence? *(RC.RP)*
- Recovery communications plan — stakeholders, regulators, customers? *(RC.CO)*

For each, translate the answer to a 0–4 score via `scoring-model.md`, set the confidence tag from the evidence basis, and note the artifact if pre-filled.
