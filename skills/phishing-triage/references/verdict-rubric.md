# Verdict Rubric

Weigh signals across three axes. No single signal is decisive on its own except a confirmed-malicious IOC.

| Axis | Weight |
|------|--------|
| Authentication failures (SPF/DKIM/DMARC fail or unaligned) | High |
| IOC reputation (known-bad domain/URL/hash) | Decisive if confirmed |
| Sender spoofing / look-alike domain | High |
| Social-engineering / lure content | Medium |
| Risky attachment type | Medium–High |
| Missing/ambiguous data | Lowers confidence, not verdict |

## Mapping to verdict

- **Malicious (High):** confirmed-bad IOC, OR (auth fail + spoofed sender + credential/payload lure).
- **Suspicious (Med):** multiple medium signals with no confirmed IOC, or strong lure with clean-but-unverifiable sender.
- **Benign (Med–High):** aligned authentication, reputable sender, no lure, no risky payload — and content consistent with legitimate business context.

Always state confidence separately from verdict. Low data availability caps confidence at Medium regardless of verdict.
