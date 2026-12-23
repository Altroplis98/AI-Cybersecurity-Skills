# Security Architecture: [Organization alias]

**Confidential** · Version [x.y] · [Date] · Owner: [Name or role] · Next review: [Date]

## 1. Overview
**Purpose:** [What this architecture protects and why, in two sentences.]

**Crown jewels**

| Asset | Why it matters | Main protecting controls |
|---|---|---|
| [Asset] | [Business impact if lost] | [IDs] |

**Design principles:** [3–5 principles that settle real arguments, such as "No standing admin access."]

**Assumptions and exclusions:** [What's assumed true, and what's out of scope.]

**Domain status**

| Domain | In place | Partial | Planned | Register approved |
|---|---|---|---|---|
| [Domain] | [n] | [n] | [n] | [Date or no] |

---

<!-- Repeat section 2 for each domain. -->
## 2. [Domain]

**Goal:** [One sentence on what this domain must achieve.]

**Current design:** [Short description. Include trust boundaries and what may cross them. Add a diagram if it helps.]

**Controls**

| ID | Control | Status | What it does and where | Owner | CSF | CIS |
|---|---|---|---|---|---|---|
| [IAM-01] | [Name] | [In place / Partial / Planned] | [Scope, and any gap] | [One owner, or "No owner"] | [PR.AA] | [6.3] |

**How an attacker would get past this:** [The most likely path, which control stops or detects it, and what's left exposed.]

**Key decisions**

| Decision | Why | Alternative rejected | Revisit when |
|---|---|---|---|
| [Decision] | [Reason] | [Option] | [Trigger] |

**Known gaps:** [Each gap, linked to a roadmap initiative or a documented risk acceptance.]

---

## 3. Change log

| Date | Version | Change | Controls affected | Approved by |
|---|---|---|---|---|
