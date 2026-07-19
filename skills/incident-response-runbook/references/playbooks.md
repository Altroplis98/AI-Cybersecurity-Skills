# Type-Specific Playbooks

Condensed containment→eradication→recovery notes per incident type. Apply on top of the main lifecycle.

## Account Takeover (ATO)
- **Contain:** revoke sessions/tokens, force password reset, re-enroll MFA, disable if needed.
- **Eradicate:** audit mailbox rules/forwarding, OAuth app grants, delegate access, added recovery methods.
- **Recover:** re-enable with strong auth, monitor sign-ins/impossible travel.
- **Watch for:** BEC pivot (payment fraud), lateral access to SaaS.

## Ransomware
- **Contain:** isolate affected hosts from network (don't power off if memory evidence needed); disable spreading accounts/shares.
- **Eradicate:** identify strain/entry vector, remove persistence, patch the vector.
- **Recover:** restore from known-good, offline backups; validate before reconnect.
- **Do not:** pay or negotiate without exec/legal; touching the extortion channel is a leadership decision.

## Malware on Endpoint
- **Contain:** isolate host, block C2 IOCs at egress.
- **Eradicate:** remove malware + persistence, verify with fresh scan/EDR.
- **Recover:** reimage if integrity uncertain; rotate creds used on the host.

## Data Exposure / Leak
- **Contain:** revoke access to the exposed store, rotate leaked secrets, take down public exposure.
- **Assess:** what data, how many records, regulated?
- **Escalate:** breach-notification obligations → legal/CISO (flag, don't decide).
