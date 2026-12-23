# Record Guide

Every record has `id`, `name`, `status`, and one `owner`. Optional on all: `control_ids`, `tier` (who does the work, default `manager`), and `hours` (default 1, shown as an estimate).

## Risks
Write each as **threat → asset → harm**: "Stolen store password → payment system → card data exposed."

- `impact` and `expectancy`: 1–5 each. Score = impact × expectancy (1–25). This is CIS RAM risk scoring, not the 0–3 control scale. Don't mix them.
- `obligations_impact`: 1–5, harm to others. A 5 needs an executive to accept it.
- `treatment`: `undecided`, `mitigate`, `transfer`, `avoid`, or `accept`
- `status`: `open`, `accepted`, or `closed`
- `due`: when treatment should finish. `next_review`: when to look again.

A risk needs a decision when its score is at or above the threshold.

### Importing from a workbook
Export the risk register tab to CSV. Required columns, matched by how the header starts: **ID**, **Threat**, **Impact**, **Expectancy**. Also read if present: CSF, CIS, Recommended, Owner, Due (YYYY-MM-DD). Risks missing from the file are left alone and listed. Links and acceptances are kept.

## Policies
`version`, `approver`, `approved_date`, `next_review`, `location` (a link to the company document, not its text). Status: `draft`, `approved`, or `retired`.

## Exceptions
`policy_id`, `risk_id`, `reason`, `compensating` (what lowers the risk meanwhile), `requested_by`, then `approver`, `approved_date`, `expires`, and `decision_ref`. Status: `requested`, `approved`, or `closed`.

After two renewals the digest flags it. It may be a permanent risk that needs a real decision or a fix.

## Obligations
`type`: `law`, `regulation`, `contract`, `insurance`, or `standard`. `requirement`: a one-line summary with a pointer to the source clause. `next_due`: the next filing, renewal, or proof.

## Findings
`source`, `severity` (`critical`, `high`, `medium`, `low`), `opened`, `due`, `risk_id`. Close one only when a retest or evidence shows it's fixed.
