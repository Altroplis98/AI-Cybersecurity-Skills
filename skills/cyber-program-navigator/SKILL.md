---
name: cyber-program-navigator
description: Guide a security leader through a structured, evidence-based assessment of their whole cybersecurity program against NIST CSF 2.0 + CIS Controls v8, then produce an interactive health dashboard and a prioritized roadmap. Use when the user wants to assess/benchmark their security program, build a program health dashboard, do a CSF/CIS gap analysis, define a target-state maturity, or generate a security roadmap. Runs as a resumable five-phase engagement with a saved JSON session state. For rating a single process's capability, use cmmi-maturity-assessment instead.
---

# Cybersecurity Program Navigator

## Company data stays on company systems
**The risk register and health dashboard must stay on company systems.** So must the session-state JSON behind them. Keep real data in company-approved storage and company-approved AI accounts. Never publish it as an artifact or link outside company systems, and never put it in a personal account or a public or personal repository. If you're not sure the environment is approved, ask first, and use fictional data (`"data_class": "fictional"` in `meta`) until the user confirms. Never mark real data as fictional.

## Purpose

Help a security leader build a defensible picture of their cybersecurity program, visualize its health, and generate a prioritized roadmap — **target state first**, evidence over self-attestation, mapped onto a hybrid **NIST CSF 2.0** (governance/strategy spine) + **CIS Controls v8** (technical safeguards) model.

Companion skills: [`cmmi-maturity-assessment`](../cmmi-maturity-assessment/) rates the *capability of one process*; this skill assesses the *whole program's posture*. [`architecture-to-operations`](../architecture-to-operations/) uses the same session state to design the controls and assign their upkeep, which fills the dashboard's Operations tab.

## When to use
- "Assess / benchmark our security program"; "what's our CSF maturity?"
- "Build a program health dashboard"; "CSF/CIS gap analysis."
- "Define our target state / build a security roadmap."

## v1 (MVP) scope
- CSF assessed at **category level (22 categories)** — subcategory deep-dive is out of scope for v1.
- CIS: **full IG1 (56 safeguards)** always; a **curated subset for IG2/IG3**.
- Deliverables: **HTML health dashboard** + **markdown roadmap** (Word/Excel export are later add-ons).
- **Single program**, single saved profile. Schema is versioned so quarter-over-quarter diffing can be added later.

## Session state — read this first
There is **no automatic memory between sessions.** The single source of truth is one JSON object matching [`assets/session-state-schema.json`](assets/session-state-schema.json).

- **At every phase checkpoint, output the current session-state JSON** as a file/code block the user can save.
- **Schema version 2.0 uses 0–3 scores.** If a saved file says `1.0`, or has no version, run `scripts/migrate_state.py` before using it.
- **Keep `controls`, `operations`, and `grc` intact.** Other skills own those sections; carry them through unchanged.
- **On a returning session, ask first:** *"New assessment, or paste/upload your saved session-state JSON to resume?"* If resuming, load it and offer "refresh assessment" (re-run Phases 2–4) vs. "continue where we left off."
- Write to the state object continuously so a dropped conversation can resume from the last saved copy.

## The five phases (hard checkpoint after each — never auto-advance)

**Phase 0 — Target State & Context.** 10–12 context questions (industry, obligations, crown jewels, IT shape, team, risk appetite, history, horizon), then propose a **target score (1–3) per function** with plain-English rationale the user can override. Set CIS Implementation Group (IG1/2/3) and scoping exclusions. Output: `target_profile` + `context` + a one-page **Assessment Charter** to confirm. See [`references/question-bank.md`](references/question-bank.md) §Phase0.

**Phase 1 — Evidence Gathering.** Three parallel channels, evidence in priority order: (A) **artifact uploads** via the menu in [`references/artifact-menu.md`](references/artifact-menu.md) — *absence of an artifact is itself a finding*; (B) **MCP connector pulls** *if any relevant tool is connected* (else fall back to exports/screenshots — connectors are never required); (C) **security-stack inventory** (tool / coverage % / who owns it). Record each item in `evidence_register` with date, quality, and what it substantiates. Output: `evidence_register` + `stack_map` + an evidence-sufficiency readout.

**Phase 2 — Structured Assessment & Scoring.** Ask **only what evidence hasn't answered**, function by function (Govern→Identify→Protect→Detect→Respond→Recover), in **batches of 4–6**, respecting skip/N-A. Score each of the 22 categories **0–3** per [`references/scoring-model.md`](references/scoring-model.md), each with an evidence basis and confidence tag; track CIS safeguards as implemented/partial/not/N-A. Compute `gaps`. Output: scored `assessment` + `gaps`, plus a plain-text score summary to confirm.

**Phase 3 — Health Dashboard.** Run `python3 scripts/build_dashboard.py state.json dashboard.html` to fill [`assets/dashboard-template.html`](assets/dashboard-template.html) from the JSON, and save it to company-approved storage. Publish it as an Artifact only if the data is fictional, or the user confirms the account is company-approved for confidential data. (Add `--fragment` if the host supplies the page wrapper.) It shows: exec summary (six-function current-vs-target radar, top-5 gaps, evidence-confidence %), CSF heatmap, CIS coverage, security-stack view, and an Operations tab when the state has `controls` and `operations`, and a GRC tab when it has `grc` (needs the [`grc-program`](../grc-program/) skill alongside). The page is self-contained, with no external calls. Don't hand-edit the data in the HTML; change the JSON and rebuild.

**Phase 4 — Roadmap (lite).** Short constraint interview (budget band, team capacity, political realities). Turn each critical gap into initiatives from [`references/initiative-library.md`](references/initiative-library.md), scored `(risk reduction × driver weight) ÷ (effort × cost)` and organized into **Quick Wins (0–90d) / Foundational (3–12mo) / Strategic (12–36mo)**. Output: a roadmap tab on the dashboard + a markdown roadmap with initiative one-pagers written in business language (reuse Phase-0 crown jewels and drivers).

## Orchestration rules
- Always run Phase 0 on a fresh engagement; never skip target-setting.
- Never ask what the evidence already answers — cite the artifact and ask the user to confirm the pre-filled score.
- Hard checkpoint at the end of every phase; batch questions 4–6 at a time; honor "skip"/"N/A" without argument.
- Write every score to session state immediately and re-emit the JSON at each checkpoint.

## Guardrails
- **NIST CSF 2.0** is US-government public domain. **CIS Controls v8** is licensed **CC BY-NC-SA 4.0** — this skill is a non-commercial aid and carries CIS attribution (see `references/csf-cis-mapping.md`); do not repackage the safeguards commercially.
- **Confidentiality:** prompt the user to redact hostnames, IPs, and contract terms not needed for scoring; the skill works fine on sanitized inputs. Recommend read-only / least-privilege accounts for any connector.
- **Scores are decision support, not an audit or certification.** Attested (unevidenced) scores are labelled as such and lower the confidence readout.
