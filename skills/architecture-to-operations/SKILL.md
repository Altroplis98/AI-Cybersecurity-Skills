---
name: architecture-to-operations
description: Write a security architecture document for a whole security program, then turn every control in it into an operational ownership calendar with owners, frequencies, hours, success criteria, and evidence, and schedule the work sessions. Use when the user wants a security architecture document, a control register, a security operations calendar, a "who owns what and when" plan, or wants to schedule, update, approve, or log completed upkeep tasks. Shares one session-state JSON with cyber-program-navigator and feeds its health dashboard. To score the program, use cyber-program-navigator instead.
---

# Architecture to Operations

## Company data stays on company systems
**The risk register and health dashboard must stay on company systems.** So must the session-state JSON behind them. Keep real data in company-approved storage and company-approved AI accounts. Never publish it as an artifact or link outside company systems, and never put it in a personal account or a public or personal repository. If you're not sure the environment is approved, ask first, and use fictional data (`"data_class": "fictional"` in `meta`) until the user confirms. Never mark real data as fictional. The same goes for the architecture document and calendar.

## Purpose
An architecture document says what should exist. It rarely says who keeps it working. This skill produces both, linked by control IDs:

1. **Architecture document**: the design, one domain at a time.
2. **Control register**: what each control needs to stay effective. The user approves it.
3. **Ownership calendar**: recurring tasks with one owner, a due date, and proof.
4. **Work schedule**: sessions on each owner's calendar, with success criteria.

## When to use
- "Write our security architecture document."
- "Who owns each control, and how often do we check it?"
- "Build or update our security operations calendar."
- "Schedule this month's security work."
- "Log that we finished the access review."

Not for scoring maturity (`cyber-program-navigator`) or rating one process (`cmmi-maturity-assessment`).

## Session state
Everything lives in one JSON file, defined by [`session-state-schema.json`](../cyber-program-navigator/assets/session-state-schema.json) and shared with the navigator. This skill writes only `controls`, `operations`, and new `evidence_register` entries. Leave every other section unchanged.

Start by asking: *"Do you have a saved session-state JSON from the program dashboard?"*
- **Yes:** load it. If it isn't schema `2.0`, run the navigator's `scripts/migrate_state.py` first.
- **No:** ask for crown jewels, IT footprint, team, and main tools, and start a new `2.0` file. The calendar works without scores; the dashboard needs a navigator assessment.

Save the JSON for the user at every checkpoint. There is no memory between sessions.

## Workflow
Work through **one domain at a time**, and stop at each checkpoint. Default order: identity, network and OT, endpoint and email, cloud, data, detection and response, recovery, governance. Start with whichever domain has the largest critical gaps, or the one the user picks.

### Stage 1: Architecture
1. Read what the state already answers: crown jewels, stack, scores, gaps, roadmap. Confirm it; don't re-ask it.
2. Ask only what's missing, 3–5 questions at a time, from [`references/domain-guide.md`](references/domain-guide.md).
3. Write the domain's section using [`assets/architecture-template.md`](assets/architecture-template.md). Give each control an ID (`IAM-01`) and a status:
   - `in-place`: working across its intended scope
   - `partial`: working, but with gaps in scope
   - `planned`: not working yet. Link it to a roadmap initiative.
4. **Checkpoint:** the user confirms the design and statuses.

Record what exists, not what's hoped for. If the user isn't sure a control works, mark it `partial` and say why.

### Stage 2: Control register
1. For each in-place or partial control, record what could drift, then add upkeep tasks using [`references/upkeep-patterns.md`](references/upkeep-patterns.md). Each task needs an owner, tier, frequency, hours, success criteria, and evidence. Draft 2 or 3 criteria per task for the user to confirm.
2. Never guess an owner. Leave it `null`, and it's reported as a gap.
3. Never guess hours silently. Propose a number and mark it as an estimate for the user to confirm.
4. Run `python3 scripts/ops.py validate state.json --domain identity`. Fix errors; show warnings to the user.
5. **Checkpoint:** show the register as a table. Only after the user clearly approves it, run
   `python3 scripts/ops.py approve state.json --domain identity --by "Name"`.

### Stage 3: Ownership calendar
1. Run `python3 scripts/ops.py calendar state.json --out calendar` to write `calendar.md` and `calendar.csv` (opens in Excel). Domains that aren't approved are left out and named.
2. If the state has a `grc` section, the calendar also lists every dated GRC item (exceptions, policy reviews, findings) as a one-time task. This needs the [`grc-program`](../grc-program/) skill alongside. To change those dates, change the GRC record.
3. Point out what needs a decision first: unowned work, roles over capacity, and overdue tasks.
4. If a role is over capacity, offer trade-offs: lower the frequency on low-risk controls, automate, move work to a partner team, or accept the risk in writing. Don't cut tasks without the user's decision.

### Stage 4: Work schedule
The [`ops-scheduler`](../../agents/ops-scheduler.md) agent can do steps 1 to 3. It proposes only. To use it in Claude Code on a company device, copy `ops-scheduler.md` into `.claude/agents/` in the folder that holds the records, then ask: *"Use ops-scheduler to plan the next four weeks."* Its tools don't include a calendar, so it can't send anything. To let it check for conflicts, add only your calendar connector's **read** tool to its `tools` line.

1. Set `operations.scheduling.timezone` in the state, plus working hours and holidays if the defaults (09:00 to 16:00, lunch at noon) don't fit.
2. If a **company** calendar tool is connected and can read free/busy, write the owners' busy times to a CSV (`owner,start,end`, local time). Times only, never meeting titles.
3. Run `python3 scripts/schedule.py plan state.json --out schedule --weeks 4 [--busy busy.csv]`. Tasks with no owner or no success criteria aren't scheduled; they're listed under **Needs a decision**.
4. **Checkpoint:** show `schedule.md`. Only after the user clearly approves the sessions, run
   `python3 scripts/schedule.py book state.json schedule.json --by "Name"`.
5. Put the sessions on calendars one of two ways:
   - **Calendar files:** add `--ics invites` to the command above. It writes one `.ics` file per owner, marked private, for them to import. Nothing is sent. Import each file once, because a second import can create duplicates.
   - **Company calendar tool:** after booking, create the events from `schedule.json`. Show the attendee list first and get a yes, because invitations send email. Never use a personal calendar for company work.
6. After a session, log the work with `ops.py complete`. If a session passes with nothing logged, the next plan says so and proposes a new time.

### Keeping it current
- **Task finished:** `ops.py complete state.json --task IAM-02-T1 --date 2026-04-03 --by "Name" --result pass --evidence "link or file name"`. This logs it, sets the next due date, and adds passed work to `evidence_register`. Ask for the evidence if it's missing; don't log a pass without it.
- **Task failed:** log it with `--result fail`. The dashboard shows it until a later check passes.
- **Design changed:** edit the affected controls and tasks, then run `ops.py diff old.json new.json` to list exactly what changed. Any change voids that domain's approval, so repeat the Stage 2 checkpoint for it.
- **Dashboard:** rebuild it with the navigator's `scripts/build_dashboard.py`. The Operations tab appears once controls exist.

## Rules
- Every in-place or partial control has at least one active task. Every task traces to a control.
- Planned controls have no tasks. They belong on the roadmap.
- No session without an owner and success criteria. A session that took place isn't proof the work was done.
- One accountable owner per control and per task. "IT and Security" is two owners.
- The security tiers are analyst, engineer, and manager. Work done by other teams uses `partner`, and doesn't count against security's hours.
- Completed tasks can support a score of 3. They never change a score; the assessor does that.

## Output
Three documents: the architecture document (one section per domain, plus an overview), the ownership calendar, and the work schedule. If the user works in Word, Excel, or another tool, deliver them in that format. Always include the updated JSON. See [`assets/example/`](assets/example/) for a finished one-domain run with fictional data.

## Guardrails
- **These outputs describe how an organization is defended.** Remind the user to store them as confidential and never in a public repository. Use role names or initials if people's names aren't needed.
- Don't include secrets, IP addresses, full rule sets, or break-glass account details. Point to where they're kept.
- Check current vendor documentation before stating what a product can do.
- This is decision support. The user owns the design, the approvals, and the risk decisions.
