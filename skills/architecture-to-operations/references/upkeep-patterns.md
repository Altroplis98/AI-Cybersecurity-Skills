# Upkeep Patterns

Starting points for turning a control into tasks. Frequencies are suggestions. Regulations, contracts, and insurance requirements override them, so ask what applies.

## Find the drift first
For each control, ask: **"If nobody touched this for a year, how would it fail?"** The answer is the `drift` field, and the task should catch that failure.

| How it fails | Task | Typical frequency | Evidence |
|---|---|---|---|
| Exceptions pile up | Re-approve or remove each exception | Quarterly | Exception list with decisions and dates |
| Access outlives its need | Review and remove access | Quarterly (privileged), semiannual or annual (standard) | Signed-off review with removals |
| Rules or settings change quietly | Compare settings to the approved baseline | Monthly or quarterly | Comparison report with differences explained |
| Coverage shrinks | Compare the inventory to protected assets | Monthly | Coverage report and list of gaps |
| It stops working and nobody notices | Test it on purpose | Semiannual | Test record with result |
| Nobody acts on the output | Review the queue or report | Daily or weekly | Closed items, or a signed review note |
| It expires | Renew certificates, keys, or contracts | Ahead of expiry | Renewal record |
| The plan goes stale | Exercise and update it | Annual | Exercise notes and tracked actions |

## Choosing a frequency
- **Go more often** when it protects a crown jewel, changes often, or fails silently.
- **Go less often** when it's automated, alerts on failure, or rarely changes.
- **Use `on-change`** for work triggered by an event, such as onboarding a vendor. It has no due date and isn't counted in capacity.
- Prefer one task that proves the control works over three that only show someone looked at it.

## Choosing a tier
| Tier | Does | Example |
|---|---|---|
| `analyst` | Reviews, triage, evidence collection | Weekly review of risky sign-ins |
| `engineer` | Tests, configuration, technical fixes | Restore test |
| `manager` | Decisions, approvals, reporting | Exception re-approval |
| `partner` | Work owned outside security | HR confirms the leaver list |

The person who runs a control shouldn't be the only one confirming it works. On a small team, have someone else spot-check the evidence.

## Good success criteria
They say what must be true for the work to count as done. Someone who didn't do the work should be able to answer each one yes or no.

| Weak | Strong |
|---|---|
| Reviewed admin accounts | Every admin role member has a business reason dated this quarter, and accounts without one are removed |
| Tested the backup | The finance database restored to a separate server within 4 hours, and the owner confirmed the data |
| Looked at firewall rules | Every any-any rule is removed or has an approved exception with an expiry date |

Criteria say what "done" means. Evidence proves it. Use 2 or 3 criteria per task. Changing them voids the domain's approval, because it changes what was agreed.

## Good evidence
It shows **what was checked, when, by whom, and the result.** "Reviewed firewall" isn't evidence. "Rule export dated April 3, 4 rules removed, signed by the network lead" is.

## Capacity
Enter the hours realistically available for recurring upkeep, not total working hours. Projects, incidents, meetings, and time off use most of a small team's month. If the user has no figure, suggest starting at 20–25% of each person's time, and label it an assumption.
