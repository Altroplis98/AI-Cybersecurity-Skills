# Initiative Library

Starter building blocks so roadmap generation is consistent. Each critical gap maps to one or more of these. Fields: **Moves** (CSF category / CIS) · **Effort** (S/M/L person-weeks) · **Cost** ($, $$, $$$) · typical **Horizon**. Prioritize with `(risk reduction × driver weight) ÷ (effort × cost)`, then adjust for dependencies and quick-win potential.

Horizons: **Quick Win** 0–90d · **Foundational** 3–12mo · **Strategic** 12–36mo.

## Quick Wins (0–90 days) — low effort, high visibility, no budget cycle
| Initiative | Moves | Effort | Cost |
|-----------|-------|--------|------|
| Close MFA gaps (admins → all users, kill legacy exclusions) | PR.AA / 6 | S | $ |
| Enable logging on crown-jewel systems, ship to SIEM | DE.CM / 8 | S | $ |
| Refresh IR contact tree & escalation paths | RS.CO / 17 | S | $ |
| Enforce SPF/DKIM/DMARC to reject | PR.PS / 9 | S | $ |
| Turn on EDR blocking mode where in monitor-only | PR.PS / 10 | S | $ |
| Disable/least-privilege stale & orphaned accounts | PR.AA / 5 | S | $ |
| Document and publish the current asset inventory source of truth | ID.AM / 1,2 | S | $ |
| Stand up a basic phishing-simulation cadence | PR.AT / 14 | S | $ |
| Verify & document backup immutability + run one test restore | PR.IR, RC.RP / 11 | S | $ |

## Foundational (3–12 months) — structural fixes that unblock everything else
| Initiative | Moves | Effort | Cost |
|-----------|-------|--------|------|
| Asset inventory program (automated discovery + ownership) | ID.AM / 1,2 | M | $$ |
| Ratify & socialize the policy suite (annual review cycle) | GV.PO / 17 | M | $ |
| Vulnerability-management SLA enforcement (authenticated scans, aging) | PR.PS / 7 | M | $$ |
| Access-review / recertification program (quarterly, privileged first) | PR.AA / 5,6 | M | $$ |
| Data classification + DLP baseline | PR.DS / 3 | M | $$ |
| Detection-engineering practice + SIEM use-case backlog | DE.AE / 8,13 | M | $$ |
| IR plan rewrite + quarterly tabletop program | RS.MA / 17 | M | $ |
| BC/DR plan with RTO/RPO + tested restores | RC.RP / 11 | M | $$ |
| Third-party risk management (TPRM) process + critical-vendor tiering | GV.SC / 15 | M | $$ |
| Security metrics/KPI set with exec reporting cadence | GV.OV, ID.IM | M | $ |
| Secure-configuration baselines (CIS Benchmarks) rollout | PR.PS / 4 | M | $$ |

## Strategic (12–36 months) — budget-cycle initiatives, architecture shifts
| Initiative | Moves | Effort | Cost |
|-----------|-------|--------|------|
| ZTNA migration (replace legacy VPN) | PR.AA, PR.IR / 6,12 | L | $$$ |
| 24×7 detection & response (in-house SOC or MDR/MSSP) | DE.*, RS.* / 8,13,17 | L | $$$ |
| TPRM program build-out with continuous monitoring | GV.SC / 15 | L | $$$ |
| Identity governance & PAM platform | PR.AA / 5,6 | L | $$$ |
| CNAPP / cloud security posture program | PR.PS, DE.CM / 4,7 | L | $$$ |
| Secure SDLC / AppSec program (SAST/DAST/SCA) | PR.PS / 16 | L | $$$ |
| OT/ICS visibility & IT/OT segmentation | PR.IR, DE.CM / 12 | L | $$$ |

## Writing each initiative one-pager
For the roadmap output, expand a selected initiative to: **name · description · CSF/CIS it moves · expected score movement** (e.g., `PR.AA 1 → 3`) · **effort/cost/duration** · **dependencies** (other initiatives + non-security programs) · **risk-reduction rationale in business language**, reusing the Phase-0 crown jewels and driver statements so it's defensible to a VP or board.
