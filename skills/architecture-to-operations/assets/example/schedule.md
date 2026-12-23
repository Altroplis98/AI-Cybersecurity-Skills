# Security Work Schedule: Larkspur Outfitters (fictional)

**Fictional example data** · 2026-12-28 to 2027-01-24 · Times are America/Chicago

**Proposed, not booked.** 9 new sessions.

**Calendars not checked for conflicts:** HR Operations Lead, Identity Engineer, Security Analyst, Security Manager

## Needs a decision

- **Needs an owner:** IAM-05-T1 Review service account owners, access, and secret age
- **Late:** IAM-06-T1 Test emergency sign-in and confirm the alert fires is overdue (2026-12-01). Session set for 2026-12-28 (Identity Engineer)

## HR Operations Lead: 1 hour

| When | Work | Due | Done when | Evidence |
|---|---|---|---|---|
| Mon Jan 4, 09:00–10:00 | IAM-04-T1 Confirm the monthly leaver list, including contractors | 2027-01-05 | The list covers all employees and contractors who left last month; HR confirms it in writing | Confirmed leaver list |

## Identity Engineer: 5 hours

| When | Work | Due | Done when | Evidence |
|---|---|---|---|---|
| Mon Dec 28, 09:00–11:00 | IAM-06-T1 Test emergency sign-in and confirm the alert fires | 2026-12-01 **late** | Emergency sign-in works from outside the normal sign-in path; The alert reaches the on-call person within 15 minutes | Test record with alert time |
| Wed Jan 13, 09:00–10:30 | IAM-01-T1 Compare the app inventory to the single sign-on list (part 1 of 2) | 2027-01-15 | Every app in the inventory is marked connected, exempt, or has a connection date; Each exempt app has a named approver | Comparison list with a decision for each unconnected app |
| Thu Jan 14, 09:00–10:30 | IAM-01-T1 Compare the app inventory to the single sign-on list (part 2 of 2) | 2027-01-15 | Every app in the inventory is marked connected, exempt, or has a connection date; Each exempt app has a named approver | Comparison list with a decision for each unconnected app |

## Security Analyst: 7 hours

| When | Work | Due | Done when | Evidence |
|---|---|---|---|---|
| Thu Dec 31, 09:00–11:00 | IAM-03-T1 Review all admin role members and remove unneeded access (part 1 of 2) | 2027-01-05 | Every admin role member has a business reason dated this quarter; Access without a reason is removed, and the removal is confirmed in the admin console | Signed-off review listing removals |
| Mon Jan 4, 09:00–11:00 | IAM-03-T1 Review all admin role members and remove unneeded access (part 2 of 2) | 2027-01-05 | Every admin role member has a business reason dated this quarter; Access without a reason is removed, and the removal is confirmed in the admin console | Signed-off review listing removals |
| Fri Jan 8, 09:00–11:00 | IAM-02-T1 Review users and devices without MFA | 2027-01-10 | Every user without MFA has an approved exception or a fix date; The count of users without MFA is recorded and compared with last month | MFA coverage report and list of gaps |
| Thu Jan 14, 09:00–10:00 | IAM-04-T2 Spot-check that 10 leavers were disabled within 24 hours | 2027-01-15 | All 10 sampled accounts were disabled within 24 hours of the leave time; Any miss has a cause and a fix owner | Sample with leave and disable times |

## Security Manager: 1 hour

| When | Work | Due | Done when | Evidence |
|---|---|---|---|---|
| Thu Jan 7, 09:00–10:00 | IAM-02-T2 Re-approve or remove each MFA exception | 2027-01-08 | Every exception is re-approved with a new expiry date, or removed; No exception is past its expiry date | Exception list with decisions and expiry dates |

## Done when something changes (no meeting)

| Work | Owner | Done when |
|---|---|---|
| IAM-03-T2 Approve new admin role assignments | Security Manager | The request names the role, the reason, and an end date; Approval is recorded before access is granted |
