---
name: grc-program
description: Run a governance, risk, and compliance (GRC) program from one set of linked records - risks, policies, exceptions, obligations, and audit or pentest findings. Use when the user wants to build or run a GRC program, keep a risk register, approve or renew a policy exception, log a risk acceptance, track policy reviews, map obligations to controls, or get a digest of what needs attention. Feeds the program health dashboard and the ownership calendar. All real risk data and dashboards must stay on company systems.
---

# GRC Program

## Rule 1: company data stays on company systems
**The risk register, the health dashboard, and every other real GRC record must stay on company systems.** They show where an organization is weak.

- Store the session-state JSON, risk register, dashboard, calendar, and digest only in company-approved storage, with access limited to people who need it.
- Work with real data only in an AI account or tool the company has approved for confidential data. Whatever the AI reads is sent to that AI service, so running it on a company laptop isn't enough by itself.
- Never publish them as an artifact, web page, or share link outside company systems. Never put them in a personal account, personal email, or any public or personal repository.
- **Ask before the first real record:** *"Is this a company-approved environment for confidential risk data?"* If the answer is no or unsure, stop. Offer to continue with fictional data (`"data_class": "fictional"` in `meta`), and explain how to run the scripts on company systems.
- The scripts run without AI and make no network calls. They refuse to write company data inside a git repository. Don't use `--allow-repo` unless the user confirms that repository is private and company-owned.

Never mark real data as fictional to get past a check.

## Purpose
Keep five linked records, so one problem shows up everywhere it matters:

| Record | ID | Holds |
|---|---|---|
| Risks | `R-001` | Impact, expectancy, treatment, owner, due date |
| Policies | `POL-01` | Version, approver, next review |
| Exceptions | `EX-001` | What, why, who approved it, when it expires |
| Obligations | `OB-01` | Laws, contracts, insurance terms, and the controls that meet them |
| Findings | `F-001` | Audit, pentest, and assessment issues to fix |

They link to control IDs from [`architecture-to-operations`](../architecture-to-operations/) and live in the `grc` section of the shared session state ([schema](../cyber-program-navigator/assets/session-state-schema.json)). Change only `grc`, and `evidence_register` through the script. Field details are in [`references/record-guide.md`](references/record-guide.md).

## When to use
- "Build our GRC program" / "set up a risk register."
- "Someone wants an exception to the MFA policy."
- "Leadership accepted this risk. Log it."
- "What's expiring or overdue?"

To choose controls and set risk criteria, use a CIS RAM method first. To score the program, use `cyber-program-navigator`. For a one-time decision on a proposed change, use `security-control-review`.

## Workflow: setting up
One stage at a time. Stop for the user to confirm after each.

1. **Environment.** Ask the Rule 1 question.
2. **Risk criteria.** Record the threshold (`acceptable_below`), who set it, and when. If leadership hasn't set one, leave it `null`. Risks can be ranked, but don't call any of them acceptable. Never make up a threshold.
3. **Risks and exceptions.** Start with 10–20 real risks. If a workbook holds the register, export it to CSV and run `grc.py import-risks`. The workbook stays the source for risk scores: change them there, then import again.
4. **Policies.** Add each policy with its owner, version, and next review.
5. **Obligations and findings.** Link each obligation to the controls that meet it. An obligation with no control is a gap.
6. **Weekly digest.** Set up the watch agent last, using [`references/running-the-agent.md`](references/running-the-agent.md). Watching incomplete records only creates noise.

Run `python3 scripts/grc.py validate state.json` after each stage.

## Workflow: day to day
| Event | Do this |
|---|---|
| Exception requested | Record what, why, the risk, and what lowers the risk meanwhile. Set status `requested`. Draft a recommendation for the approver. |
| Exception approved or renewed | `grc.py decide state.json --id EX-001 --by "Name" --ref "ticket or email" --expires 2027-03-31` |
| Risk accepted | Same command with the risk's ID. Add `--executive` only if the person is one. |
| Policy, obligation, or risk reviewed | `grc.py review state.json --id POL-01 --by "Name" --ref "minutes" --next 2027-12-01` |
| Exception ended, finding fixed, risk gone | `grc.py close state.json --id F-001 --by "Name" --ref "retest result"` |
| What needs attention? | `grc.py watch state.json --out digest.md` |

## People decide, AI drafts
- Never approve an exception, accept a risk, approve a policy, close a finding, or change a score on your own. Log a decision only after the user names **who** decided and **where** it's recorded.
- Never guess an owner, approver, date, or obligation. Leave it empty and point it out.
- Nobody approves their own request.
- Exceptions and risk acceptances last a year at most, then need a new decision.
- If harm to others is rated 5, an executive must accept the risk.
- If a risk grows after it was accepted, the old acceptance no longer counts.
- Laws and contracts: state what the user's own document says, and refer interpretation to counsel.

## How it feeds the other skills
- **Dashboard:** the navigator's `build_dashboard.py` adds a GRC tab: risks against the threshold, expired exceptions, overdue policies, open findings, and scores to revisit.
- **Ownership calendar:** `ops.py calendar` adds every dated GRC item as a one-time task with its owner. Dates come straight from these records, so nothing has to be updated twice.
- **Scores:** an expired exception, an overdue critical or high finding, or evidence over a year old puts a score of 3 under "Scores to revisit". It never changes the score.

## Output
The updated JSON plus what the user asked for: a register table, a decision memo draft, or the digest. Mark each one **Confidential: keep on company systems**. See [`assets/example/`](assets/example/) for fictional results.
