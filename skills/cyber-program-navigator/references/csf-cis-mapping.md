# NIST CSF 2.0 + CIS Controls v8 — Mapping

> **Attribution.** NIST CSF 2.0 is a U.S. NIST publication (public domain). **CIS Critical Security Controls v8** © Center for Internet Security, licensed **CC BY-NC-SA 4.0** — used here non-commercially with attribution. Safeguard *titles/numbers* are referenced; full safeguard text is not reproduced.

## NIST CSF 2.0 — 6 functions, 22 categories (v1 assesses at this level)

### GOVERN (GV)
| Cat | Name |
|-----|------|
| GV.OC | Organizational Context |
| GV.RM | Risk Management Strategy |
| GV.RR | Roles, Responsibilities & Authorities |
| GV.PO | Policy |
| GV.OV | Oversight |
| GV.SC | Cybersecurity Supply Chain Risk Mgmt |

### IDENTIFY (ID)
| Cat | Name |
|-----|------|
| ID.AM | Asset Management |
| ID.RA | Risk Assessment |
| ID.IM | Improvement |

### PROTECT (PR)
| Cat | Name |
|-----|------|
| PR.AA | Identity Mgmt, Authentication & Access Control |
| PR.AT | Awareness & Training |
| PR.DS | Data Security |
| PR.PS | Platform Security |
| PR.IR | Technology Infrastructure Resilience |

### DETECT (DE)
| Cat | Name |
|-----|------|
| DE.CM | Continuous Monitoring |
| DE.AE | Adverse Event Analysis |

### RESPOND (RS)
| Cat | Name |
|-----|------|
| RS.MA | Incident Management |
| RS.AN | Incident Analysis |
| RS.CO | Incident Response Reporting & Communication |
| RS.MI | Incident Mitigation |

### RECOVER (RC)
| Cat | Name |
|-----|------|
| RC.RP | Incident Recovery Plan Execution |
| RC.CO | Incident Recovery Communication |

## CSF 2.0 Tiers (background only)
Tiers describe the rigor of risk governance. They are not scores; targets use the 0–3 scale in `scoring-model.md`.

1. **Partial** — ad hoc, reactive, little org-wide awareness.
2. **Risk-Informed** — risk practices exist but aren't standardized org-wide.
3. **Repeatable** — formal policies, consistently applied, updated on change.
4. **Adaptive** — continuously improved from lessons learned and predictive indicators.

## CIS Controls v8 — 18 controls
| # | Control | IG1? |
|---|---------|------|
| 1 | Inventory & Control of Enterprise Assets | ✔ |
| 2 | Inventory & Control of Software Assets | ✔ |
| 3 | Data Protection | ✔ |
| 4 | Secure Configuration of Enterprise Assets & Software | ✔ |
| 5 | Account Management | ✔ |
| 6 | Access Control Management | ✔ |
| 7 | Continuous Vulnerability Management | ✔ |
| 8 | Audit Log Management | ✔ |
| 9 | Email & Web Browser Protections | ✔ |
| 10 | Malware Defenses | ✔ |
| 11 | Data Recovery | ✔ |
| 12 | Network Infrastructure Management | ✔ |
| 13 | Network Monitoring & Defense | (IG2+) |
| 14 | Security Awareness & Skills Training | ✔ |
| 15 | Service Provider Management | ✔ (partial) |
| 16 | Application Software Security | (IG2+) |
| 17 | Incident Response Management | ✔ (partial) |
| 18 | Penetration Testing | (IG2+) |

**Implementation Groups.** IG1 = **56 safeguards** ("essential cyber hygiene", every enterprise). IG2 ≈ 130 (adds most controls, for orgs with moderate resources/risk). IG3 = **153** (all safeguards, high-risk/regulated). The chosen IG decides which safeguards are in scope. v1: assess **all IG1 safeguards**, plus a **curated subset** of the IG2/IG3-only safeguards.

## CSF category → CIS control cross-map (assessment logic uses this)
| CSF category | Primary CIS controls |
|--------------|----------------------|
| GV.OC / GV.RM / GV.RR / GV.PO / GV.OV | 17 (governance aspects), program-wide |
| GV.SC | 15 |
| ID.AM | 1, 2, 3 |
| ID.RA | 7, 18 |
| ID.IM | 17, 18 |
| PR.AA | 5, 6 |
| PR.AT | 14 |
| PR.DS | 3, 11 |
| PR.PS | 4, 7, 10, 16 |
| PR.IR | 11, 12 |
| DE.CM | 8, 13 |
| DE.AE | 8, 13 |
| RS.MA / RS.AN / RS.CO / RS.MI | 17 |
| RC.RP / RC.CO | 11, 17 |

Use this both ways: an uploaded artifact tagged to a CIS control pre-informs the mapped CSF categories, and a low CSF category score points to the CIS controls to check.
