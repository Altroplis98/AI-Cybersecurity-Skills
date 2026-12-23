# Security Architecture: Larkspur Outfitters

> Fictional company and data, showing one finished domain.

**Confidential** · Version 1.0 · 2026-10-01 · Owner: Security Manager · Next review: 2027-10-01

## 1. Overview
**Purpose:** Protect online sales, customer data, and store payments, and limit how far an attacker can get with one stolen account.

**Crown jewels**

| Asset | Why it matters | Main protecting controls |
|---|---|---|
| Online store | Main source of revenue | IAM-01, IAM-03 |
| Customer data | Privacy obligations and trust | IAM-02, IAM-03 |
| Payment systems | Card processing in 22 stores | IAM-02, IAM-05 |

**Design principles**
- Every person signs in as themselves, through one identity provider.
- Admin access is reviewed, and will become temporary.
- Every exception has an owner and an expiry date.

**Assumptions and exclusions:** The payment processor secures its own platform. Only identity is documented so far.

**Domain status**

| Domain | In place | Partial | Planned | Register approved |
|---|---|---|---|---|
| Identity | 4 | 2 | 1 | 2026-10-01 |

---

## 2. Identity

**Goal:** Only the right people and services get in, with no more access than they need.

**Current design:** HR records drive account creation and removal. Staff reach business apps through the identity provider, which requires MFA. Two emergency accounts bypass it. Store devices without MFA can reach only the store sales app.

**Controls**

| ID | Control | Status | What it does and where | Owner | CSF | CIS |
|---|---|---|---|---|---|---|
| IAM-01 | Single sign-on for business apps | In place | All business apps sign in through the central identity provider. | Identity Engineer | PR.AA | 6.7 |
| IAM-02 | MFA for all users | Partial | All staff use MFA. 14 store devices still use a shared sign-in without it. | Identity Engineer | PR.AA | 6.3, 6.4, 6.5 |
| IAM-03 | Privileged access reviews | In place | Every admin role is reviewed and re-approved. | Security Manager | PR.AA | 5.4, 6.1, 6.2 |
| IAM-04 | Leaver process | In place | Accounts are disabled within 24 hours of a leaver's last day. | HR Operations Lead | PR.AA | 5.3, 6.2 |
| IAM-05 | Service account management | Partial | Service accounts are inventoried. About a third have no known owner. | **No owner** | PR.AA, ID.AM | 5.5 |
| IAM-06 | Emergency access accounts | In place | Two sealed accounts bypass normal sign-in and raise an alert when used. | Identity Engineer | PR.AA, PR.IR | 5.1 |
| IAM-07 | Just-in-time admin access | Planned | Admin rights are granted on request and expire automatically. | Identity Engineer | PR.AA | 5.4, 6.8 |

**How an attacker would get past this:** The easiest path is an unowned service account with an old secret (IAM-05). MFA doesn't apply to it, and nobody would notice unusual use. IAM-05-T1 finds these accounts, but only twice a year, so the exposure stays high until each one has an owner.

**Key decisions**

| Decision | Why | Alternative rejected | Revisit when |
|---|---|---|---|
| Keep shared sign-in on 14 store devices for now | Replacing them mid-season would disrupt sales | Force MFA immediately | Store devices are replaced |
| Review admin access quarterly | Admin rights are permanent today | Annual review | IAM-07 is live |

**Known gaps**
- Store devices without MFA: roadmap, "Close MFA gaps in stores"
- Permanent admin rights: roadmap, "Just-in-time admin access"
- Service accounts with no owner: needs a decision on who owns IAM-05

---

## 3. Change log

| Date | Version | Change | Controls affected | Approved by |
|---|---|---|---|---|
| 2026-10-01 | 1.0 | First version of the identity domain | IAM-01 to IAM-07 | Security Manager |
