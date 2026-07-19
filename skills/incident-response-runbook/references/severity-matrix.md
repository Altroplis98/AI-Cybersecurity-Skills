# Severity Matrix

Severity = f(impact, scope, sensitivity). Use the highest matching row.

| Sev | Label | Criteria (any) | Response expectation |
|-----|-------|----------------|----------------------|
| **SEV-1** | Critical | Active ransomware/data exfiltration; business-critical systems down; confirmed breach of regulated data at scale | Immediate, all-hands, IC + exec + legal engaged |
| **SEV-2** | High | Confirmed compromise of a privileged account or important system; contained but active threat | Urgent, dedicated responders, IC assigned |
| **SEV-3** | Medium | Single-user compromise, malware contained to one host, limited/no sensitive data | Same-day, standard on-call |
| **SEV-4** | Low | Suspicious activity, no confirmed compromise, easily contained | Routine queue |

## Modifiers that raise severity
- Regulated data (PII, PHI, PCI, secrets) in scope
- Privileged/admin identity involved
- Internet-facing or lateral-movement evidence
- Detection was external (customer, partner, researcher, extortion note)
