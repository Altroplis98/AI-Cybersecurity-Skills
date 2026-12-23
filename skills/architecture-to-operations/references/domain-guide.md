# Domain Guide

Ask only what the session state doesn't answer. Typical controls are prompts, not a checklist to copy: include a control only if it exists, or if the user plans it.

| Prefix | Domain (`domain` value) | CSF categories | CIS controls |
|---|---|---|---|
| IAM | Identity (`identity`) | PR.AA | 5, 6 |
| NET | Network and OT (`network-ot`) | PR.IR, PR.AA, DE.CM | 12, 13 |
| END | Endpoint and email (`endpoint`) | PR.PS, ID.AM, ID.RA, DE.CM | 1, 2, 4, 7, 9, 10 |
| CLD | Cloud (`cloud`) | PR.PS, ID.AM, DE.CM | 1, 4, 7 |
| DAT | Data (`data`) | PR.DS, ID.AM | 3 |
| DET | Detection and response (`detection`) | DE.CM, DE.AE, RS.MA, RS.AN, RS.CO, RS.MI | 8, 13, 17 |
| REC | Recovery (`recovery`) | RC.RP, RC.CO, PR.DS | 11, 17 |
| GOV | Governance, people and vendors (`governance`) | GV.*, ID.RA, ID.IM, PR.AT | 14, 15, 18 |

Pick the categories each control actually supports. Record CIS safeguards by number, such as `5.3`.

## Identity
**Ask:** Where are accounts created and disabled, and what triggers it? Who has admin rights, and how do they get them? Which sign-ins skip strong MFA? How are service accounts tracked? How is emergency access protected and tested?
**Typical controls:** single sign-on, phishing-resistant MFA, conditional access, joiner/mover/leaver process, privileged access, access reviews, service account management, emergency access.

## Network and OT
**Ask:** What are the zones, and what may cross between them? How does anyone reach OT, including vendors? What can't be patched, and what protects it? How are rules requested, approved, and removed? What monitors traffic between zones?
**Typical controls:** segmentation, IT/OT boundary, firewall rule management, secure remote access, network access control, wireless separation, OT visibility.
**Caution:** in OT, safety and uptime come first. Active scans and failover tests need plant approval and a maintenance window.

## Endpoint and email
**Ask:** What share of devices have endpoint protection, and how do you know? Which devices can't run it? What are the patch deadlines, and how often are they met? Who are the local admins? What happens to reported phishing?
**Typical controls:** device inventory, endpoint detection, hardening baselines, patching, application control, email filtering, domain spoofing protection.

## Cloud
**Ask:** Who can create resources? What stops an insecure one? Who owns each subscription or account? Where are secrets kept? What's reachable from the internet?
**Typical controls:** landing zone policy, posture management, workload protection, secrets management, internet exposure review.

## Data
**Ask:** Where do the crown jewels live and move? Who approves access? What would leave unnoticed? How long is data kept?
**Typical controls:** classification, encryption, data loss prevention, sharing controls, retention.

## Detection and response
**Ask:** Which critical log sources are missing? Who looks at alerts, and when does nobody? Which attack paths have tested detections? Who can isolate a device or disable an account at 2 a.m.?
**Typical controls:** log collection, detection content, alert triage, response plan and playbooks, exercises, outside response help.

## Recovery
**Ask:** Which systems come back first, and how fast must they? When was the last full restore? Can an attacker with admin rights delete the backups? How would people communicate if email were down?
**Typical controls:** backups, isolated or immutable copies, restore testing, recovery plan, crisis communications.

## Governance, people and vendors
**Ask:** Who accepts risk, and where is that written down? How do policy exceptions expire? Which vendors could stop operations or expose data? What do people actually do when they're phished?
**Typical controls:** policy set, exception process, risk register, vendor reviews, awareness training, penetration testing, leadership reporting.
