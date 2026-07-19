# Phase 1 — Artifact Upload Menu

Present this categorized checklist and ask the user to upload whatever exists. **Absence of an artifact is itself a finding** (e.g., no IR plan → automatic gap in Respond). For each artifact uploaded, record in `evidence_register`: type, filename, **document date** (staleness — a 2021 IR plan scores lower than a 2026 one), owner, review cadence, and which assessment items it substantiates.

| Category | Artifacts to request | Informs (CSF / CIS) |
|----------|----------------------|---------------------|
| **Governance** | Security policies, program charter, org chart, steering-committee minutes, risk appetite statement | GV.* / CIS 17 |
| **Risk & Compliance** | Risk register, prior assessments (NIST/CIS/ISO), audit reports, pen-test reports, insurance questionnaires | GV.RM, ID.RA / all |
| **Asset Management** | HW/SW inventories, CMDB exports, cloud asset reports, data classification scheme | ID.AM / CIS 1, 2, 3 |
| **Identity & Access** | IAM policy, access-review records, privileged-access procedures, MFA coverage reports | PR.AA / CIS 5, 6 |
| **Protective Ops** | Hardening standards, patch/vuln SLAs & reports, backup policy & test results, encryption standards | PR.PS, PR.DS / CIS 4, 7, 10, 11 |
| **Detection** | SIEM use-case list, alert runbooks, logging standard, EDR coverage report | DE.* / CIS 8, 13 |
| **Response & Recovery** | IR plan, playbooks, tabletop reports, BC/DR plans & test results, comms plan | RS.*, RC.* / CIS 17 |
| **People** | Awareness program materials, phishing-sim results, training completion reports | PR.AT / CIS 14 |
| **Third Party** | Vendor-risk process docs, critical-vendor list, contract security requirements | GV.SC / CIS 15 |

## Channel B — MCP connectors (optional; never required)
If a relevant tool is connected in the session, prefer live data; otherwise fall back to an export/screenshot. Treat connector data as **point-in-time snapshots** and timestamp them in the register. Recommend read-only / least-privilege service accounts.

| Domain | Example sources | What to pull | Fallback |
|--------|-----------------|--------------|----------|
| Ticketing / GRC | Jira, ServiceNow, GRC platform | Open security tasks, risk items, remediation aging | CSV export |
| Cloud posture | Azure / AWS / GCP (read-only) | Misconfig counts, identity sprawl, resource inventory | CSPM report PDF |
| Vuln management | Tenable, Qualys, Defender VM | Open vulns by severity/age, asset coverage | Scan export |
| Endpoint / EDR | Defender, CrowdStrike | Sensor coverage %, unmanaged endpoints | Coverage screenshot |
| Identity | Entra ID, Okta | MFA coverage, stale accounts, admin counts | Identity report export |
| Docs / knowledge | SharePoint, Drive, Confluence | Policy discovery, doc freshness dates | Manual upload |
| Email security | Proofpoint, Defender for O365 | Phish-sim stats, SPF/DKIM/DMARC status | Report export |

## Channel C — Security stack inventory
Walk each capability domain asking three things: **What tool? What % of the environment does it actually cover? Who owns it / is anyone watching it?** Push past "we have a SIEM" to "what % of critical log sources feed it and who reviews alerts."

Domains (~3 questions each): Endpoint/EDR · Network security · Identity · Email & collaboration · SIEM/logging · Vulnerability management · Cloud security · Data protection · AppSec (if applicable) · OT/ICS (if applicable).

Output feeds `stack_map` and the dashboard's coverage-vs-capability view, including **shelfware flags** (licensed capability not deployed) and **unowned tools**.
