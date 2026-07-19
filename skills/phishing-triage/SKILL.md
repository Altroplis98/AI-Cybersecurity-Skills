---
name: phishing-triage
description: Analyze a reported/suspicious email and produce a phishing verdict with evidence. Use when a user shares an email (headers, body, .eml, screenshot, or forwarded message) and asks whether it is phishing, or asks to triage a user-reported phish. Extracts and enriches IOCs (sender, URLs, domains, attachments), scores risk, and recommends a response.
---

# Phishing Triage

## Purpose

Turn a raw reported email into a defensible triage decision: **Malicious / Suspicious / Benign**, backed by the specific signals that drove the call and a recommended set of response actions.

## When to use

- A user forwards or pastes an email and asks "is this phishing?"
- Triaging items from a user-reported-phishing mailbox or abuse queue.
- You have raw headers, an `.eml`, or a screenshot to assess.

**Do not use** for confirmed-compromise investigation of a mailbox — escalate to `incident-response-runbook` once account takeover is suspected.

## Inputs

Any of: full email headers, raw `.eml`, message body, sender address, URLs, attachment names/hashes, or a screenshot. More signal = higher-confidence verdict; state what was missing.

## Workflow

1. **Parse the message.** Identify sender (From, Reply-To, Return-Path), authentication results (SPF, DKIM, DMARC), subject, and delivery path (Received hops).
2. **Extract IOCs.** Sender domain, display-name spoofing, embedded URLs (defang them: `hxxp://`), redirectors, attachment names and hashes.
3. **Enrich.** For each IOC, note reputation/registration age, domain look-alikes (homoglyphs, typosquatting), URL destination vs. displayed text mismatch, known-brand impersonation. If online enrichment isn't available, say so and reason from static signals.
4. **Assess intent signals.** Urgency/pressure language, credential-harvest or payment-change lures, mismatched auth, unexpected attachment types (`.html`, `.htm`, `.iso`, macro-enabled Office, `.lnk`).
5. **Score and decide.** Combine authentication failures + IOC reputation + social-engineering cues into a verdict with a confidence level.
6. **Recommend response.** Concrete containment/user actions scaled to the verdict.

See [`references/indicators.md`](references/indicators.md) for the signal checklist and [`references/verdict-rubric.md`](references/verdict-rubric.md) for scoring.

## Output

A triage report:

- **Verdict:** Malicious / Suspicious / Benign + confidence (High/Med/Low).
- **Key evidence:** bulleted, most-damning first.
- **IOCs:** table of defanged indicators with type and enrichment note.
- **Recommended actions:** e.g. block sender/domain, purge from mailboxes, reset affected creds, submit to sandbox, notify reporter.
- **Gaps:** what data was missing and how it would change confidence.

## Notes / guardrails

- Always defang URLs and IPs in output.
- Never open/execute attachments; reason from metadata and static traits.
- A clean SPF/DKIM/DMARC pass does **not** prove benign (legit-but-compromised senders exist) — weigh content too.
- The verdict is decision support; the analyst confirms before eradication actions.
