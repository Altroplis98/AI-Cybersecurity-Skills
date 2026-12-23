<div align="center">

![AI Cybersecurity Skills](assets/banner.svg)

# AI-Cybersecurity-Skills

A growing collection of **AI Agent Skills for cybersecurity** — packaged, reusable capabilities I build as a cybersecurity manager to speed up detection, incident response, and security governance work.

[![License: MIT](https://img.shields.io/github/license/Altroplis98/AI-Cybersecurity-Skills)](LICENSE)
[![Last Commit](https://img.shields.io/github/last-commit/Altroplis98/AI-Cybersecurity-Skills)](https://github.com/Altroplis98/AI-Cybersecurity-Skills/commits)
![Skills](https://img.shields.io/badge/skills-7-blue)
![Built for Claude](https://img.shields.io/badge/built%20for-Claude-8A2BE2)
![Domain](https://img.shields.io/badge/domain-cybersecurity-1f6feb)

</div>

---

## What is this?

Each folder under [`skills/`](skills/) is a self-contained **[Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview)** — a `SKILL.md` file (with structured frontmatter) plus any reference material or scripts the skill needs. Point Claude Code (or any Agent-Skills-compatible runtime) at this repo and the skills become available on demand.

The focus is on real day-to-day security work: triaging alerts, running incidents, and reviewing controls and policy.

## Skills catalog

| Skill | Category | What it does |
|-------|----------|--------------|
| [phishing-triage](skills/phishing-triage/) | 🔎 Detection & Threat Analysis | Analyze a reported email, extract and enrich IOCs, score risk, and recommend a verdict + response. |
| [incident-response-runbook](skills/incident-response-runbook/) | 🚨 Incident Response | Drive an incident end to end — triage, containment, eradication, recovery, and a post-incident writeup. |
| [security-control-review](skills/security-control-review/) | 🏛️ Governance & Review | Assess a proposed control, policy, or change against a risk framework and produce a decision memo. |
| [cmmi-maturity-assessment](skills/cmmi-maturity-assessment/) | 📈 Program & Process Maturity | Adaptive, evidence-based CMMI v2.0 maturity rating of a process or program, with a polished HTML scorecard and roadmap to the next level. |
| [cyber-program-navigator](skills/cyber-program-navigator/) | 📈 Program & Process Maturity | Five-phase, evidence-first assessment of a whole security program against NIST CSF 2.0 + CIS v8 — target-state, health dashboard, and prioritized roadmap. |
| [architecture-to-operations](skills/architecture-to-operations/) | 🏛️ Governance & Review | Write a security architecture document one domain at a time, then turn each control into an ownership calendar with owners, success criteria, and evidence, and schedule the work sessions. Feeds the program health dashboard. |
| [grc-program](skills/grc-program/) | 🏛️ Governance & Review | Run risks, policies, exceptions, obligations, and findings as linked records with logged human decisions. Feeds the dashboard and ownership calendar. Real data stays on company systems. |

## Agents

| Agent | What it does |
|-------|--------------|
| [grc-watch](agents/grc-watch.md) | Read-only weekly GRC review. Ranks what needs attention and drafts next steps. It can't edit records, run commands, or send messages. |
| [ops-scheduler](agents/ops-scheduler.md) | Plans the team's security work from the ownership calendar: sessions, owners, success criteria, and evidence. Proposes only; a person approves before anything is booked. |

> **Company data stays on company systems.** Don't commit real risk registers, dashboards, architecture documents, or session files here. Everything in this repo is fictional.

> More on the way. See [CONTRIBUTING.md](CONTRIBUTING.md) for how skills are structured and added.

## Using a skill

**With Claude Code**

1. Clone this repo (or add it as a submodule) somewhere Claude Code can read it.
   ```bash
   git clone https://github.com/Altroplis98/AI-Cybersecurity-Skills.git
   ```
2. Copy a skill folder into your skills directory (e.g. `~/.claude/skills/`), or reference the repo directly.
3. Invoke it by name or let the model pick it up when the task matches the skill's `description`.

Each skill's own `SKILL.md` documents its exact inputs, outputs, and when it triggers.

## Repository structure

```
AI-Cybersecurity-Skills/
├── README.md                     ← this catalog
├── CONTRIBUTING.md               ← how to add a new skill
├── LICENSE
├── assets/
│   └── banner.svg
├── .github/
│   └── workflows/
│       └── validate-skills.yml   ← lints every SKILL.md on push/PR
├── agents/                       ← agent definitions
│   ├── grc-watch.md
│   └── ops-scheduler.md
└── skills/
    ├── _template/                ← copy this to start a new skill
    │   └── SKILL.md
    ├── phishing-triage/
    │   ├── SKILL.md
    │   └── references/
    ├── incident-response-runbook/
    │   ├── SKILL.md
    │   └── references/
    └── security-control-review/
        ├── SKILL.md
        └── references/
```

## Contributing

This is primarily a personal toolkit, but the structure is open. To add a skill: copy [`skills/_template/`](skills/_template/), fill in the `SKILL.md` frontmatter and body, add a row to the catalog table above, and open a PR. Details in [CONTRIBUTING.md](CONTRIBUTING.md).

## Disclaimer

These skills are decision-support tools for authorized defensive security and security-management work. They do not replace human judgment, and analysts remain responsible for verifying outputs before acting on them.

## License

[MIT](LICENSE) © 2026 Altroplis98
