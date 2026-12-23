#!/usr/bin/env python3
"""Check, approve, schedule, and log upkeep for security controls. Standard library only.

  ops.py validate STATE [--domain D] [--program]
  ops.py approve  STATE --domain D --by NAME [--date YYYY-MM-DD]
  ops.py calendar STATE --out NAME [--as-of YYYY-MM-DD]      writes NAME.md and NAME.csv
  ops.py complete STATE --task ID --by NAME --result pass|fail --evidence REF [--date YYYY-MM-DD]
  ops.py diff     OLD NEW
"""
import argparse, calendar as cal, csv, datetime as dt, hashlib, importlib.util, json, os, pathlib, re, sys

DOMAINS = {"identity": ("IAM", "Identity"), "network-ot": ("NET", "Network and OT"), "endpoint": ("END", "Endpoint and email"),
           "cloud": ("CLD", "Cloud"), "data": ("DAT", "Data"), "detection": ("DET", "Detection and response"),
           "recovery": ("REC", "Recovery"), "governance": ("GOV", "Governance, people and vendors")}
FREQ = {"daily": ("Daily", 260), "weekly": ("Weekly", 52), "biweekly": ("Every two weeks", 26), "monthly": ("Monthly", 12),
        "quarterly": ("Quarterly", 4), "semiannual": ("Twice a year", 2), "annual": ("Annual", 1), "on-change": ("When something changes", 0)}
MONTHS = {"monthly": 1, "quarterly": 3, "semiannual": 6, "annual": 12}
DAYS = {"weekly": 7, "biweekly": 14}
TIERS = {"analyst": "Analyst", "engineer": "Engineer", "manager": "Manager", "partner": "Partner teams"}
CATS = ("GV.OC GV.RM GV.RR GV.PO GV.OV GV.SC ID.AM ID.RA ID.IM PR.AA PR.AT PR.DS PR.PS PR.IR "
        "DE.CM DE.AE RS.MA RS.AN RS.CO RS.MI RC.RP RC.CO").split()
LIVE = ("in-place", "partial")


def load(p):
    st = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    if st.get("meta", {}).get("schema_version") != "2.0":
        sys.exit(f"{p} isn't schema 2.0. Run cyber-program-navigator/scripts/migrate_state.py on it first.")
    return st


def save(p, st):
    tmp = pathlib.Path(str(p) + ".tmp")  # write fully, then swap, so a crash can't leave half a file
    tmp.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def parts(st):
    ops = st.get("operations") or {}
    return st.get("controls", []), ops.get("tasks", []), ops


def active(tasks):
    return [t for t in tasks if t.get("status", "active") == "active"]


def date(s):
    return dt.date.fromisoformat(s)


def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y, m = d.year + y, m + 1
    return dt.date(y, m, min(d.day, cal.monthrange(y, m)[1]))


def step(anchor, freq, n):
    """The nth due date after anchor. Counting from the anchor keeps month-end dates from sliding."""
    if freq in MONTHS:
        return add_months(anchor, MONTHS[freq] * n)
    if freq in DAYS:
        return anchor + dt.timedelta(days=DAYS[freq] * n)
    d = anchor  # daily = working days
    while n:
        d += dt.timedelta(days=1)
        n -= d.weekday() < 5
    return d


def hours_month(t):
    return t["hours"] * FREQ[t["frequency"]][1] / 12


def fingerprint(st, domain):
    controls, tasks, _ = parts(st)
    ids = {c["id"] for c in controls if c.get("domain") == domain}
    reg = [sorted((c for c in controls if c["id"] in ids), key=lambda c: c["id"]),
           sorted(({k: v for k, v in t.items() if k != "next_due"} for t in tasks if ids & set(t["control_ids"])), key=lambda t: t["id"])]
    return hashlib.sha256(json.dumps(reg, sort_keys=True).encode()).hexdigest()[:16]


def approvals(st):
    out = {}
    for a in (st.get("operations") or {}).get("approvals", []):
        if a.get("fingerprint") == fingerprint(st, a["domain"]):
            out[a["domain"]] = a
    return out


def check(st, domain=None, program=False):
    controls, tasks, ops = parts(st)
    err, warn = [], []
    byid = {}
    for c in controls:
        i = c.get("id", "?")
        if i in byid:
            err.append(f"{i}: duplicate control ID")
        byid[i] = c
        if c.get("domain") not in DOMAINS:
            err.append(f"{i}: unknown domain {c.get('domain')!r}")
        elif not re.fullmatch(DOMAINS[c["domain"]][0] + r"-\d{2}", i):
            err.append(f"{i}: ID should look like {DOMAINS[c['domain']][0]}-01")
        if c.get("status") not in LIVE + ("planned", "retired"):
            err.append(f"{i}: unknown status {c.get('status')!r}")
        if not c.get("csf"):
            err.append(f"{i}: no CSF category")
        for x in c.get("csf", []):
            if x not in CATS:
                err.append(f"{i}: unknown CSF category {x!r}")
    seen, covered = set(), {}
    for t in tasks:
        i = t.get("id", "?")
        if i in seen:
            err.append(f"{i}: duplicate task ID")
        seen.add(i)
        if not t.get("control_ids"):
            err.append(f"{i}: not linked to a control")
        for cid in t.get("control_ids", []):
            if cid not in byid:
                err.append(f"{i}: control {cid} doesn't exist")
            elif t.get("status", "active") == "active":
                covered.setdefault(cid, []).append(i)
        if not re.fullmatch(r"[A-Z]{3}-\d{2}-T\d+", i) or i.rsplit("-", 1)[0] not in t.get("control_ids", []):
            err.append(f"{i}: task ID should start with its main control's ID, like IAM-01-T1")
        if t.get("status", "active") != "active":
            continue
        if t.get("frequency") not in FREQ:
            err.append(f"{i}: unknown frequency {t.get('frequency')!r}")
        if t.get("tier") not in TIERS:
            err.append(f"{i}: unknown tier {t.get('tier')!r}")
        if not isinstance(t.get("hours"), (int, float)) or t["hours"] <= 0:
            err.append(f"{i}: hours must be more than 0")
        sc = t.get("success_criteria")
        if sc is None or sc == []:
            warn.append(f"{i}: no success criteria, so it can't be scheduled")
        elif not isinstance(sc, list) or not all(isinstance(x, str) and x.strip() for x in sc):
            err.append(f"{i}: success_criteria must be a list of sentences")
        if not (t.get("evidence") or "").strip():
            err.append(f"{i}: no evidence defined")
        if t.get("frequency") != "on-change":
            try:
                date(t["next_due"])
            except (KeyError, TypeError, ValueError):
                err.append(f"{i}: needs a next_due date (YYYY-MM-DD)")
    for x in controls + active(tasks):
        i, o = x.get("id", "?"), x.get("owner")
        if x.get("status") in ("planned", "retired"):
            continue
        if not o:
            warn.append(f"{i}: no owner")
        elif re.search(r"[,/;]", o):
            err.append(f"{i}: owner {o!r} lists more than one. Name one accountable owner")
        elif re.search(r" and |&", o):
            warn.append(f"{i}: owner {o!r} may be more than one")
    for i, c in byid.items():
        if c.get("status") in LIVE and i not in covered:
            err.append(f"{i}: {c['status']} but has no upkeep task")
        if c.get("status") in LIVE and not c.get("drift"):
            warn.append(f"{i}: no drift described")
        if c.get("status") in ("planned", "retired") and i in covered:
            err.append(f"{i}: {c['status']} controls can't have active tasks ({', '.join(covered[i])})")
        if c.get("status") == "planned":
            if not c.get("roadmap_ref"):
                warn.append(f"{i}: planned, but not linked to the roadmap")
            elif c["roadmap_ref"] not in [r.get("name") for r in st.get("roadmap", [])]:
                warn.append(f"{i}: roadmap item {c['roadmap_ref']!r} not found")
    if domain:
        pre = DOMAINS[domain][0]
        err = [e for e in err if e.startswith((pre, "?"))]
        warn = [w for w in warn if w.startswith((pre, "?"))]
        if not any(c.get("domain") == domain for c in controls):
            err.append(f"{DOMAINS[domain][1]}: no controls yet")
    if not err:  # capacity math needs clean data
        cap = {c["tier"]: c["hours_per_month"] for c in ops.get("capacity", [])}
        for tier in ("analyst", "engineer", "manager"):
            mine = [t for t in active(tasks) if t.get("tier") == tier and t.get("frequency") in FREQ and isinstance(t.get("hours"), (int, float))]
            need = sum(map(hours_month, mine))
            if mine and tier not in cap:
                warn.append(f"{TIERS[tier]}: no capacity set, so workload can't be checked")
            elif need > cap.get(tier, 0):
                warn.append(f"{TIERS[tier]}: {need:.1f} h/month planned, {cap[tier]} h available")
    if program:
        have = {x for c in controls if c.get("status") != "retired" for x in c.get("csf", [])}
        for x in CATS:
            if x not in have:
                warn.append(f"{x}: no control supports this CSF category")
    return err, warn


def report(err, warn):
    for e in err:
        print("ERROR  ", e)
    for w in warn:
        print("WARNING", w)
    print(f"{len(err)} errors, {len(warn)} warnings")


def md(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def cell(s):
    s = str(s)
    return "'" + s if s and s[0] in "=+-@\t\r" else s  # stop spreadsheets from running text as a formula


def grc_items(st):
    """Dated GRC work, as one-time tasks. The grc-program skill owns those rules."""
    if not st.get("grc"):
        return [], ""
    p = pathlib.Path(__file__).resolve().parents[2] / "grc-program/scripts/grc.py"
    if not p.exists():
        return [], "GRC items are missing: the grc-program skill isn't installed next to this one."
    spec = importlib.util.spec_from_file_location("grc", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    err, _ = m.check(st)
    if err:
        sys.exit("Fix these GRC records first:\n" + "\n".join(err))
    return m.due_items(st), ""


def guard(st, out, allow_repo):
    if st["meta"].get("data_class") == "fictional" or allow_repo:
        return
    for d in pathlib.Path(out).resolve().parents:
        if (d / ".git").exists():
            sys.exit(f"Stopped: {out} is inside a git repository ({d}). Company security data must stay on company systems.\n"
                     "Save it to approved company storage. Use --allow-repo only for a private, company-owned repository.")


def make_calendar(st, out, today):
    grc, note = grc_items(st)
    controls, tasks, ops = parts(st)
    ok = approvals(st)
    dom = {c["id"]: c["domain"] for c in controls}
    present = [d for d in DOMAINS if any(c["domain"] == d and c["status"] in LIVE for c in controls)]
    waiting = [d for d in present if d not in ok]
    if not set(present) & set(ok) and not grc:
        sys.exit("No approved domains. Get the register approved, then run: ops.py approve")
    use = [t for t in active(tasks) if all(dom[c] in ok for c in t["control_ids"])]
    names = {c["id"]: c["name"] for c in controls}
    late = sorted((t for t in use if t.get("next_due") and date(t["next_due"]) < today), key=lambda t: t["next_due"])
    own = lambda t: t.get("owner") or "**No owner**"
    L = [f"# Security Ownership Calendar: {md(st['meta'].get('org_alias', ''))}", "",
         ("**Fictional example data**" if st["meta"].get("data_class") == "fictional" else "**Confidential: keep on company systems**") + f" · As of {today} · {len(use)} recurring tasks" + (f", {len(grc)} one-time GRC items" if grc else ""), "",
         "Approved: " + "; ".join(f"{DOMAINS[d][1]} ({md(ok[d]['approved_by'])}, {ok[d]['date']})" for d in DOMAINS if d in ok) or "Approved: none yet"]
    if note:
        L += ["", f"**{note}**"]
        print("WARNING", note, file=sys.stderr)
    if waiting:
        L += ["", f"**Not included, awaiting approval:** {', '.join(DOMAINS[d][1] for d in waiting)}"]
    L += ["", "## Needs a decision", ""]
    need = [f"- **Overdue:** {t['id']} {md(t['name'])}, due {t['next_due']} ({own(t)})" for t in late]
    need += [f"- **No owner:** {c['id']} {md(c['name'])}" for c in controls if c["domain"] in ok and c["status"] in LIVE and not c.get("owner")]
    need += [f"- **No owner:** {t['id']} {md(t['name'])}" for t in use if not t.get("owner")]
    need += [f"- **{'Expired' if g['kind'] == 'exception' else 'Overdue'}:** {g['id']} {md(g['name'])}, due {g['due']} ({own(g)})" for g in grc if date(g["due"]) < today]
    need += [f"- **No owner:** {g['id']} {md(g['name'])}" for g in grc if not g["owner"]]
    cap = {c["tier"]: c["hours_per_month"] for c in ops.get("capacity", [])}
    rows = []
    for tier, label in TIERS.items():
        mine = [t for t in use if t["tier"] == tier]
        if mine:
            n = sum(map(hours_month, mine)); a = cap.get(tier)
            rows.append(f"| {label} | {len(mine)} | {n:.1f} | {a if a is not None else 'Outside security' if tier == 'partner' else 'Not set'} | {f'{n / a:.0%}' if a else '—'} |")
            if a is not None and n > a:
                need.append(f"- **Over capacity:** {label} needs {n:.1f} hours a month and has {a}")
    L += need or ["Nothing right now."]
    L += ["", "## Workload", "", "| Role | Tasks | Hours needed per month | Hours available | Used |", "|---|---|---|---|---|"] + rows
    soon = [g for g in grc if date(g["due"]) <= today + dt.timedelta(days=30)]
    if soon:
        by = {t: sum(g["hours"] for g in soon if g["tier"] == t) for t in TIERS}
        L += ["", "One-time GRC work due within 30 days, on top of the hours above: " + ", ".join(f"{TIERS[t]} {h:g} h" for t, h in by.items() if h) + "."]
    if grc:
        L += ["", "## One-time GRC items", "", "Dates come from the GRC records. Hours marked ~ are estimates.", "",
              "| Due | ID | Task | Owner | Role | Hours |", "|---|---|---|---|---|---|"]
        L += [f"| {g['due']} | {g['id']} | {md(g['name'])} | {md(own(g))} | {TIERS[g['tier']]} | {'~' if g['estimated'] else ''}{g['hours']:g} |" for g in grc]
    L += ["", "## Tasks by frequency"]
    for f, (label, _) in FREQ.items():
        group = [t for t in use if t["frequency"] == f]
        if not group:
            continue
        L += ["", f"### {label}"]
        for tier, tl in TIERS.items():
            mine = sorted((t for t in group if t["tier"] == tier), key=lambda t: (t.get("next_due") or "", t["id"]))
            if mine:
                L += ["", f"**{tl}**", "", "| ID | Task | Owner | Next due | Hours | Done when | Evidence |", "|---|---|---|---|---|---|---|"]
                L += [f"| {t['id']} | {md(t['name'])} | {md(own(t))} | {t.get('next_due') or 'On change'} | {t['hours']} | {md('; '.join(t.get('success_criteria') or []) or '**Not defined**')} | {md(t['evidence'])} |" for t in mine]
    L += ["", "## Next 12 months", "", "Monthly and less frequent tasks, plus one-time GRC items. Overdue work appears in the current month.", "", "| Month | Due |", "|---|---|"]
    first = today.replace(day=1)
    due = {add_months(first, i): [] for i in range(12)}
    for t in use:
        if t["frequency"] in MONTHS:
            d0, n, d = date(t["next_due"]), 0, None
            while (d := step(d0, t["frequency"], n)) < add_months(first, 12):
                k = max(d, today).replace(day=1)
                if t["id"] not in due[k]:
                    due[k].append(t["id"])
                n += 1
    for g in grc:
        k = max(date(g["due"]), today).replace(day=1)
        if k in due and g["id"] not in due[k]:
            due[k].append(g["id"])
    L += [f"| {m:%b %Y} | {', '.join(sorted(v)) or '—'} |" for m, v in due.items()]
    L += ["", "## Controls covered", "", "| Control | Status | Owner | Tasks |", "|---|---|---|---|"]
    L += [f"| {c['id']} {md(names[c['id']])} | {c['status'].replace('-', ' ').capitalize()} | {md(c.get('owner') or '**No owner**')} | "
          f"{', '.join(t['id'] for t in use if c['id'] in t['control_ids'])} |" for c in controls if c["domain"] in ok and c["status"] in LIVE]
    pathlib.Path(out + ".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    with open(out + ".csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["Frequency", "Role", "Task ID", "Task", "Controls", "Domain", "Owner", "Next due", "Overdue", "Hours each", "Hours per month", "Evidence", "Success criteria"])
        for t in sorted(use, key=lambda t: (list(FREQ).index(t["frequency"]), list(TIERS).index(t["tier"]), t.get("next_due") or "")):
            w.writerow(map(cell, [FREQ[t["frequency"]][0], TIERS[t["tier"]], t["id"], t["name"], " ".join(t["control_ids"]),
                                  DOMAINS[dom[t["control_ids"][0]]][1], t.get("owner") or "NO OWNER", t.get("next_due") or "",
                                  "Yes" if t in late else "", t["hours"], round(hours_month(t), 2), t["evidence"], "; ".join(t.get("success_criteria") or []) or "NOT DEFINED"]))
        for g in grc:
            w.writerow(map(cell, ["One time", TIERS[g["tier"]], g["id"], g["name"], " ".join(g["control_ids"]), "GRC", g["owner"] or "NO OWNER", g["due"],
                                  "Yes" if date(g["due"]) < today else "", g["hours"], "", "Decision, review, or closure logged in the GRC record", "See the GRC record"]))
    print(f"Wrote {out}.md and {out}.csv" + (f". Left out (not approved): {', '.join(waiting)}" if waiting else ""))


def complete(st, a):
    controls, tasks, ops = parts(st)
    t = next((t for t in active(tasks) if t["id"] == a.task), None)
    if not t:
        sys.exit(f"No active task {a.task}")
    if not a.evidence.strip():
        sys.exit("Evidence is required.")
    if a.date > dt.date.today():
        sys.exit("The completion date is in the future.")
    comps = ops.setdefault("completions", [])
    cid = f"{t['id']}@{a.date}"
    if any(c["id"] == cid for c in comps):
        sys.exit(f"{cid} is already logged.")
    comps.append(dict(id=cid, task_id=t["id"], due=t.get("next_due"), completed=a.date.isoformat(), by=a.by, result=a.result, evidence_ref=a.evidence))
    if t.get("next_due"):
        anchor, n = date(t["next_due"]), 1
        while (nxt := step(anchor, t["frequency"], n)) <= a.date:
            n += 1
        t["next_due"] = nxt.isoformat()
    if a.result == "pass":
        cs = [c for c in controls if c["id"] in t["control_ids"]]
        st.setdefault("evidence_register", []).append(dict(
            type="artifact", name=f"{t['name']}: {a.evidence}", doc_date=a.date.isoformat(), owner=a.by, review_cadence=t["frequency"],
            informs=sorted({x for c in cs for x in c["csf"] + c.get("cis", [])}), quality="high", source_completion=cid))
    print(f"Logged {cid} ({a.result}). Next due: {t.get('next_due') or 'on change'}")


def diff(old, new):
    def by(xs):
        return {x["id"]: x for x in xs}
    hit = set()
    for label, i in (("Control", 0), ("Task", 1)):
        a, b = by(parts(old)[i]), by(parts(new)[i])
        for k in sorted(a.keys() | b.keys()):
            if k not in a or k not in b:
                print(f"{label} {k}: {'added' if k in b else 'removed'}")
            else:
                ch = [f for f in sorted(a[k].keys() | b[k].keys()) if a[k].get(f) != b[k].get(f)]
                if not ch:
                    continue
                print(f"{label} {k}: changed {', '.join(ch)}")
            if i == 0:
                hit.add(k)
    todo = [t["id"] for t in active(parts(new)[1]) if hit & set(t["control_ids"])]
    print("Tasks to review:", ", ".join(todo) or "none")
    gone = [d for d in approvals(old) if d not in approvals(new)]
    print("Approval needed again:", ", ".join(gone) or "none")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    today = dt.date.today()
    p = s.add_parser("validate"); p.add_argument("state"); p.add_argument("--domain", choices=DOMAINS); p.add_argument("--program", action="store_true", help="also check that every CSF category has a control")
    p = s.add_parser("approve"); p.add_argument("state"); p.add_argument("--domain", choices=DOMAINS, required=True); p.add_argument("--by", required=True); p.add_argument("--date", type=date, default=today)
    p = s.add_parser("calendar"); p.add_argument("state"); p.add_argument("--out", required=True); p.add_argument("--as-of", type=date, default=today); p.add_argument("--allow-repo", action="store_true", help="only for a private, company-owned repository")
    p = s.add_parser("complete"); p.add_argument("state"); p.add_argument("--task", required=True); p.add_argument("--by", required=True)
    p.add_argument("--result", choices=["pass", "fail"], required=True); p.add_argument("--evidence", required=True); p.add_argument("--date", type=date, default=today)
    p = s.add_parser("diff"); p.add_argument("old"); p.add_argument("new")
    a = ap.parse_args()
    if a.cmd == "diff":
        return diff(load(a.old), load(a.new))
    st = load(a.state)
    if a.cmd == "validate":
        err, warn = check(st, a.domain, a.program)
        report(err, warn)
        sys.exit(bool(err))
    if a.cmd == "approve":
        err, warn = check(st, a.domain)
        if err:
            report(err, warn)
            sys.exit("Not approved. Fix the errors first.")
        ops = st.setdefault("operations", {})
        ops["approvals"] = [x for x in ops.get("approvals", []) if x["domain"] != a.domain] + [
            dict(domain=a.domain, approved_by=a.by, date=a.date.isoformat(), fingerprint=fingerprint(st, a.domain))]
        print(f"{DOMAINS[a.domain][1]} approved by {a.by} with {len(warn)} open warnings.")
    elif a.cmd == "calendar":
        err, warn = check(st)
        if err:
            report(err, warn)
            sys.exit("Fix the errors before building the calendar.")
        guard(st, a.out, a.allow_repo)
        return make_calendar(st, a.out, a.as_of)
    elif a.cmd == "complete":
        complete(st, a)
    save(a.state, st)


if __name__ == "__main__":
    main()
