# Security Ownership Calendar: Larkspur Outfitters (fictional)

**Fictional example data** · As of 2026-12-22 · 9 recurring tasks

Approved: Identity (Security Manager, 2026-12-22)

## Needs a decision

- **Overdue:** IAM-06-T1 Test emergency sign-in and confirm the alert fires, due 2026-12-01 (Identity Engineer)
- **No owner:** IAM-05 Service account management
- **No owner:** IAM-05-T1 Review service account owners, access, and secret age

## Workload

| Role | Tasks | Hours needed per month | Hours available | Used |
|---|---|---|---|---|
| Analyst | 3 | 4.3 | 5 | 87% |
| Engineer | 3 | 2.3 | 30 | 8% |
| Manager | 2 | 0.3 | 10 | 3% |
| Partner teams | 1 | 1.0 | Outside security | — |

## Tasks by frequency

### Monthly

**Analyst**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-02-T1 | Review users and devices without MFA | Security Analyst | 2027-01-10 | 2 | Every user without MFA has an approved exception or a fix date; The count of users without MFA is recorded and compared with last month | MFA coverage report and list of gaps |
| IAM-04-T2 | Spot-check that 10 leavers were disabled within 24 hours | Security Analyst | 2027-01-15 | 1 | All 10 sampled accounts were disabled within 24 hours of the leave time; Any miss has a cause and a fix owner | Sample with leave and disable times |

**Partner teams**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-04-T1 | Confirm the monthly leaver list, including contractors | HR Operations Lead | 2027-01-05 | 1 | The list covers all employees and contractors who left last month; HR confirms it in writing | Confirmed leaver list |

### Quarterly

**Analyst**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-03-T1 | Review all admin role members and remove unneeded access | Security Analyst | 2027-01-05 | 4 | Every admin role member has a business reason dated this quarter; Access without a reason is removed, and the removal is confirmed in the admin console | Signed-off review listing removals |

**Engineer**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-01-T1 | Compare the app inventory to the single sign-on list | Identity Engineer | 2027-01-15 | 3 | Every app in the inventory is marked connected, exempt, or has a connection date; Each exempt app has a named approver | Comparison list with a decision for each unconnected app |

**Manager**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-02-T2 | Re-approve or remove each MFA exception | Security Manager | 2027-01-08 | 1 | Every exception is re-approved with a new expiry date, or removed; No exception is past its expiry date | Exception list with decisions and expiry dates |

### Twice a year

**Engineer**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-06-T1 | Test emergency sign-in and confirm the alert fires | Identity Engineer | 2026-12-01 | 2 | Emergency sign-in works from outside the normal sign-in path; The alert reaches the on-call person within 15 minutes | Test record with alert time |
| IAM-05-T1 | Review service account owners, access, and secret age | **No owner** | 2027-01-20 | 6 | Every service account has a named owner and a stated purpose; Secrets older than the policy limit are rotated or have an approved exception | Updated inventory with removals |

### When something changes

**Manager**

| ID | Task | Owner | Next due | Hours | Done when | Evidence |
|---|---|---|---|---|---|---|
| IAM-03-T2 | Approve new admin role assignments | Security Manager | On change | 0.5 | The request names the role, the reason, and an end date; Approval is recorded before access is granted | Approved access request |

## Next 12 months

Monthly and less frequent tasks, plus one-time GRC items. Overdue work appears in the current month.

| Month | Due |
|---|---|
| Dec 2026 | IAM-06-T1 |
| Jan 2027 | IAM-01-T1, IAM-02-T1, IAM-02-T2, IAM-03-T1, IAM-04-T1, IAM-04-T2, IAM-05-T1 |
| Feb 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |
| Mar 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |
| Apr 2027 | IAM-01-T1, IAM-02-T1, IAM-02-T2, IAM-03-T1, IAM-04-T1, IAM-04-T2 |
| May 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |
| Jun 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2, IAM-06-T1 |
| Jul 2027 | IAM-01-T1, IAM-02-T1, IAM-02-T2, IAM-03-T1, IAM-04-T1, IAM-04-T2, IAM-05-T1 |
| Aug 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |
| Sep 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |
| Oct 2027 | IAM-01-T1, IAM-02-T1, IAM-02-T2, IAM-03-T1, IAM-04-T1, IAM-04-T2 |
| Nov 2027 | IAM-02-T1, IAM-04-T1, IAM-04-T2 |

## Controls covered

| Control | Status | Owner | Tasks |
|---|---|---|---|
| IAM-01 Single sign-on for business apps | In place | Identity Engineer | IAM-01-T1 |
| IAM-02 MFA for all users | Partial | Identity Engineer | IAM-02-T1, IAM-02-T2 |
| IAM-03 Privileged access reviews | In place | Security Manager | IAM-03-T1, IAM-03-T2 |
| IAM-04 Leaver process | In place | HR Operations Lead | IAM-04-T1, IAM-04-T2 |
| IAM-05 Service account management | Partial | **No owner** | IAM-05-T1 |
| IAM-06 Emergency access accounts | In place | Identity Engineer | IAM-06-T1 |
