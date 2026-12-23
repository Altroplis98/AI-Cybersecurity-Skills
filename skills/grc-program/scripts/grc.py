#!/usr/bin/env python3
"""Keep GRC records honest: check them, log decisions, and report what needs attention.
Standard library only. Makes no network calls.

  grc.py validate STATE
  grc.py watch    STATE [--out digest.md] [--as-of DATE]           read-only
  grc.py import-risks STATE register.csv                           risk register export
  grc.py decide   STATE --id EX-001|R-001 --by NAME --ref REF --expires DATE [--executive]
  grc.py review   STATE --id POL-01|OB-01|R-001 --by NAME --ref REF --next DATE [--version V]
  grc.py close    STATE --id EX-001|F-001|R-001 --by NAME --ref REF

decide = approve or renew an exception, or accept a risk. Log only decisions a person has already made.
"""
import argparse, csv, datetime as dt, json, os, pathlib, re, sys

KINDS = {"risks": r"R-\d{3}", "policies": r"POL-\d{2}", "exceptions": r"EX-\d{3}", "obligations": r"OB-\d{2}", "findings": r"F-\d{3}"}
STATUS = {"risks": ("open", "accepted", "closed"), "policies": ("draft", "approved", "retired"),
          "exceptions": ("requested", "approved", "closed"), "obligations": ("active", "retired"), "findings": ("open", "closed")}
TREAT = ("undecided", "mitigate", "transfer", "avoid", "accept")
SEV = ("critical", "high", "medium", "low")
TIERS = ("analyst", "engineer", "manager", "partner")
MAX_DAYS = 366  # no exception or risk acceptance lasts longer than a year without a new decision


def date(s):
    return dt.date.fromisoformat(s)


def load(p):
    st = json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    if st.get("meta", {}).get("schema_version") != "2.0":
        sys.exit(f"{p} isn't schema 2.0. Run cyber-program-navigator/scripts/migrate_state.py on it first.")
    return st


def save(p, st):
    tmp = pathlib.Path(str(p) + ".tmp")
    tmp.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, p)


def guard(st, out, allow_repo=False):
    """Refuse to write company data into a git repository, where it could be pushed by accident."""
    if st.get("meta", {}).get("data_class") == "fictional" or allow_repo:
        return
    for d in pathlib.Path(out).resolve().parents:
        if (d / ".git").exists():
            sys.exit(f"Stopped: {out} is inside a git repository ({d}). Company risk data must stay on company systems.\n"
                     "Save it to approved company storage. Use --allow-repo only for a private, company-owned repository.")


def recs(st, kind):
    return (st.get("grc") or {}).get(kind, [])


def score(r):
    return r["impact"] * r["expectancy"]


def threshold(st):
    return ((st.get("grc") or {}).get("threshold") or {}).get("acceptable_below")


def accepted(r, today):
    """An acceptance counts only until it expires, and only while the risk hasn't grown."""
    a = r.get("acceptance")
    return bool(r["status"] == "accepted" and a and date(a["expires"]) >= today and score(r) <= a["score"])


def check(st):
    err, warn, seen = [], [], set()
    ids = {k: {r.get("id") for r in recs(st, k)} for k in KINDS}
    controls = {c["id"] for c in st.get("controls", [])}
    for kind, pat in KINDS.items():
        for r in recs(st, kind):
            i = r.get("id", "?")
            live = r.get("status") not in ("closed", "retired")
            if not re.fullmatch(pat, i):
                err.append(f"{i}: ID doesn't fit the pattern for {kind}")
            if i in seen:
                err.append(f"{i}: duplicate ID")
            seen.add(i)
            if r.get("status") not in STATUS[kind]:
                err.append(f"{i}: unknown status {r.get('status')!r}")
            if not r.get("name"):
                err.append(f"{i}: no name")
            o = r.get("owner")
            if live and not o:
                warn.append(f"{i}: no owner")
            elif o and re.search(r"[,/;]", o):
                err.append(f"{i}: owner {o!r} lists more than one. Name one accountable owner")
            if r.get("tier", "manager") not in TIERS:
                err.append(f"{i}: unknown tier {r['tier']!r}")
            if "hours" in r and (not isinstance(r["hours"], (int, float)) or r["hours"] <= 0):
                err.append(f"{i}: hours must be more than 0")
            for c in r.get("control_ids", []):
                if c not in controls:
                    err.append(f"{i}: control {c} doesn't exist")
            for f, k in (("risk_id", "risks"), ("policy_id", "policies")):
                if r.get(f) and r[f] not in ids[k]:
                    err.append(f"{i}: {f} {r[f]} doesn't exist")
            for f in ("due", "next_review", "next_due", "expires", "approved_date", "opened"):
                if r.get(f):
                    try:
                        date(r[f])
                    except (TypeError, ValueError):
                        err.append(f"{i}: {f} isn't a date (YYYY-MM-DD)")
    for r in recs(st, "risks"):
        i = r.get("id", "?")
        for f in ("impact", "expectancy"):
            if r.get(f) not in (1, 2, 3, 4, 5):
                err.append(f"{i}: {f} must be 1 to 5")
        if r.get("treatment", "undecided") not in TREAT:
            err.append(f"{i}: unknown treatment {r['treatment']!r}")
        if r.get("status") == "accepted":
            a = r.get("acceptance") or {}
            miss = [f for f in ("by", "date", "expires", "ref", "score") if not a.get(f)]
            if miss:
                err.append(f"{i}: accepted without {', '.join(miss)}")
            else:
                try:
                    if date(a["expires"]) > date(a["date"]) + dt.timedelta(days=MAX_DAYS):
                        err.append(f"{i}: acceptance lasts more than a year")
                except ValueError:
                    err.append(f"{i}: acceptance dates must be YYYY-MM-DD")
            if (r.get("obligations_impact") or 0) == 5 and not a.get("executive"):
                err.append(f"{i}: harm to others is rated 5, so an executive must accept it")
        elif r.get("treatment") == "mitigate" and r.get("status") == "open" and not r.get("due"):
            warn.append(f"{i}: being fixed, but has no due date")
    for x in recs(st, "exceptions"):
        i = x.get("id", "?")
        if not x.get("reason"):
            err.append(f"{i}: no reason given")
        if x.get("status") == "approved":
            miss = [f for f in ("approver", "approved_date", "expires", "decision_ref") if not x.get(f)]
            if miss:
                err.append(f"{i}: approved without {', '.join(miss)}")
            if x.get("approver") and x["approver"] == x.get("requested_by"):
                err.append(f"{i}: {x['approver']} can't approve their own request")
            if not x.get("risk_id"):
                warn.append(f"{i}: not linked to a risk")
            if not x.get("compensating"):
                warn.append(f"{i}: nothing listed that lowers the risk meanwhile")
    for p in recs(st, "policies"):
        if p.get("status") == "approved" and not p.get("next_review"):
            err.append(f"{p.get('id')}: approved without a next review date")
    for f in recs(st, "findings"):
        if f.get("severity") not in SEV:
            err.append(f"{f.get('id')}: unknown severity {f.get('severity')!r}")
        if f.get("status") == "open" and not f.get("due"):
            err.append(f"{f.get('id')}: open without a due date")
    for o in recs(st, "obligations"):
        if o.get("status") == "active" and not o.get("control_ids"):
            warn.append(f"{o.get('id')}: no control meets this obligation")
    if recs(st, "risks") and threshold(st) is None:
        warn.append("Risk threshold not set. Risks can be ranked, but not judged acceptable or not")
    return err, warn


def due_items(st, today=None):
    """Every dated GRC action, worked out from the records so there's no second copy to fall out of date."""
    out = []

    def add(r, due, action, kind):
        if due:
            out.append(dict(id=r["id"], name=f"{action}: {r['name']}", owner=r.get("owner"), due=due, kind=kind, tier=r.get("tier", "manager"),
                            hours=r.get("hours", 1), estimated="hours" not in r, control_ids=r.get("control_ids", [])))
    for x in recs(st, "exceptions"):
        if x["status"] == "approved":
            add(x, x["expires"], "Renew or close exception", "exception")
    for p in recs(st, "policies"):
        if p["status"] == "approved":
            add(p, p["next_review"], "Review policy", "policy")
    for r in recs(st, "risks"):
        if r["status"] == "accepted":
            add(r, r["acceptance"]["expires"], "Decide again on accepted risk", "risk")
        elif r["status"] == "open":
            add(r, r.get("due"), "Finish risk treatment", "risk")
            if r.get("next_review") and r["next_review"] != r.get("due"):
                add(r, r["next_review"], "Review risk", "risk")
    for o in recs(st, "obligations"):
        if o["status"] == "active":
            add(o, o.get("next_due"), "Meet obligation", "obligation")
    for f in recs(st, "findings"):
        if f["status"] == "open":
            add(f, f["due"], f"Fix {f['severity']} finding", "finding")
    return sorted(out, key=lambda d: (d["due"], d["id"]))


def analyze(st, today):
    """Everything the dashboard tab and the digest show."""
    items = due_items(st)
    late = [d for d in items if date(d["due"]) < today]
    soon = [d for d in items if today <= date(d["due"]) <= today + dt.timedelta(days=30)]
    lim = threshold(st)
    risks = [r for r in recs(st, "risks") if r["status"] != "closed"]
    rows = []
    for r in sorted(risks, key=lambda r: (-score(r), r["id"])):
        ok = accepted(r, today)
        state = "accepted" if ok else "acceptance lapsed" if r["status"] == "accepted" else r.get("treatment", "undecided")
        rows.append(dict(id=r["id"], name=r["name"], score=score(r), impact=r["impact"], expectancy=r["expectancy"], owner=r.get("owner"),
                         treatment=state, above=lim is not None and score(r) >= lim, accepted=ok, due=r.get("due")))
    above = [r for r in rows if r["above"] and not r["accepted"]]
    verb = {"exception": "expired", "policy": "review overdue", "risk": "overdue", "obligation": "overdue", "finding": "overdue"}
    att = [dict(id=d["id"], name=d["name"], owner=d["owner"], issue=f"{verb[d['kind']]} {(today - date(d['due'])).days} days") for d in late]
    att += [dict(id=r["id"], name=r["name"], owner=r.get("owner"), issue="risk grew since it was accepted")
            for r in risks if r["status"] == "accepted" and score(r) > r["acceptance"]["score"]]
    att += [dict(id=r["id"], name=r["name"], owner=r["owner"], issue="not acceptable, no decision") for r in above if r["treatment"] == "undecided"]
    att += [dict(id=x["id"], name=x["name"], owner=x.get("owner"), issue="waiting for a decision") for x in recs(st, "exceptions") if x["status"] == "requested"]
    att += [dict(id=x["id"], name=x["name"], owner=x.get("owner"), issue=f"renewed {x['renewals']} times") for x in recs(st, "exceptions")
            if x["status"] == "approved" and x.get("renewals", 0) >= 2]
    att += [dict(id=r["id"], name=r["name"], owner=None, issue="no owner") for k in KINDS for r in recs(st, k)
            if r["status"] not in ("closed", "retired") and not r.get("owner")]

    # Which verified (3) scores do these records call into question?
    csf = {c["id"]: c.get("csf", []) for c in st.get("controls", [])}
    sev = {f["id"]: f["severity"] for f in recs(st, "findings")}
    doubt = {}
    for d in late:
        if d["kind"] == "exception" or (d["kind"] == "finding" and sev[d["id"]] in ("critical", "high")):
            for c in d["control_ids"]:
                for cat in csf.get(c, []):
                    doubt.setdefault(cat, set()).add(f"{d['id']} {verb[d['kind']]}")
    newest = {}
    for e in st.get("evidence_register", []):
        for k in e.get("informs", []):
            if e.get("doc_date"):
                newest[k] = max(newest.get(k, ""), e["doc_date"])
    old = (today - dt.timedelta(days=365)).isoformat()
    for c in st.get("assessment", {}).get("categories", []):
        if c.get("current") == 3:
            if c["id"] not in newest:
                doubt.setdefault(c["id"], set()).add("no dated evidence on file")
            elif newest[c["id"]] < old:
                doubt.setdefault(c["id"], set()).add(f"newest evidence is from {newest[c['id']]}")
    top = {c["id"] for c in st.get("assessment", {}).get("categories", []) if c.get("current") == 3}
    revisit = [dict(id=k, reason="scored 3, but " + ", ".join(sorted(v))) for k, v in sorted(doubt.items()) if k in top]

    n = lambda kind: sum(d["kind"] == kind for d in late)
    ctl = {c["id"]: c for c in st.get("controls", [])}
    obl = []
    for o in recs(st, "obligations"):
        if o["status"] == "active":
            ok = [c for c in o.get("control_ids", []) if ctl.get(c, {}).get("status") == "in-place"]
            obl.append(dict(id=o["id"], name=o["name"], type=o.get("type", ""), owner=o.get("owner"), due=o.get("next_due"),
                            in_place=len(ok), controls=len(o.get("control_ids", []))))
    return dict(threshold=lim, above=len(above) if lim is not None else None, risks=rows, exceptions_expired=n("exception"),
                exceptions_active=sum(x["status"] == "approved" for x in recs(st, "exceptions")), policies_overdue=n("policy"),
                findings_open=sum(f["status"] == "open" for f in recs(st, "findings")), findings_overdue=n("finding"),
                attention=att, upcoming=soon, revisit=revisit, obligations=obl)


def digest(st, today):
    a = analyze(st, today)
    err, warn = check(st)
    own = lambda x: x.get("owner") or "**no owner**"
    L = [f"# GRC Digest: {st['meta'].get('org_alias', '')}", "", "**Fictional example data**" if st["meta"].get("data_class") == "fictional" else "**Confidential: keep on company systems**", "", f"As of {today}", ""]
    L += [f"- Unacceptable risks (score {a['threshold']} or higher): {a['above']}" if a["above"] is not None else "- Unacceptable risks: unknown, threshold not set",
          f"- Exceptions: {a['exceptions_active']} active, {a['exceptions_expired']} expired", f"- Policies overdue for review: {a['policies_overdue']}",
          f"- Findings: {a['findings_open']} open, {a['findings_overdue']} overdue", "", "## Needs attention", ""]
    L += [f"- **{x['id']}** {x['name']}: {x['issue']} ({own(x)})" for x in a["attention"]] or ["Nothing right now."]
    L += ["", "## Due in the next 30 days", ""]
    L += [f"- {d['due']} · **{d['id']}** {d['name']} ({own(d)})" for d in a["upcoming"]] or ["Nothing due."]
    if a["revisit"]:
        L += ["", "## Scores to revisit", ""] + [f"- **{x['id']}** {x['reason']}" for x in a["revisit"]]
    rest = [w for w in warn if not w.endswith("no owner")]
    if err or rest:
        L += ["", "## Record problems", ""] + [f"- {e}" for e in err + rest]
    return "\n".join(L) + "\n"


def import_risks(st, path):
    """Columns follow the csf-cis-ram risk register. Matched by how each header starts."""
    want = dict(id="id", csf="csf", cis="cis", threat="threat", impact="impact", exp="expectancy", fix="recommended", owner="owner", due="due")
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rd = csv.DictReader(fh)
        cols = {k: next((h for h in rd.fieldnames or [] if h and h.strip().lower().startswith(p)), None) for k, p in want.items()}
        miss = [want[k] for k in ("id", "threat", "impact", "exp") if not cols[k]]
        if miss:
            sys.exit(f"Can't find these columns: {', '.join(miss)}. Nothing was imported.")
        rows = [r for r in rd if (r[cols["id"]] or "").strip()]
    new, have = [], {r["id"]: r for r in recs(st, "risks")}
    for r in rows:
        g = lambda k: (r[cols[k]] or "").strip() if cols[k] else ""
        i = g("id")
        try:
            imp, ex = int(float(g("impact"))), int(float(g("exp")))
            due = date(g("due")).isoformat() if g("due") else None
        except ValueError:
            sys.exit(f"{i}: impact and expectancy must be numbers, and due must be YYYY-MM-DD. Nothing was imported.")
        cur = dict(have.get(i) or dict(id=i, status="open", treatment="mitigate" if g("fix") else "undecided", control_ids=[]))
        cur.update(name=g("threat"), impact=imp, expectancy=ex, csf=re.findall(r"[A-Z]{2}\.[A-Z]{2}", g("csf")), cis=re.findall(r"\d+\.\d+", g("cis")))
        for f, v in (("owner", g("owner")), ("due", due), ("plan", g("fix"))):
            if v or f not in cur:
                cur[f] = v or None
        new.append(cur)
    got = {r["id"] for r in new}
    if len(got) != len(new):
        sys.exit("The file repeats a risk ID. Nothing was imported.")
    kept = [r for i, r in have.items() if i not in got]
    st.setdefault("grc", {})["risks"] = sorted(new + kept, key=lambda r: r["id"])
    print(f"Imported {len(new)} risks: {len(got - have.keys())} new, {len(got & have.keys())} updated.")
    if kept:
        print("Not in the file, left as they were: " + ", ".join(r["id"] for r in kept))


def act(st, a):
    kind = next((k for k, p in KINDS.items() if re.fullmatch(p, a.id)), None)
    r = next((r for r in recs(st, kind) if r["id"] == a.id), None) if kind else None
    if not r:
        sys.exit(f"No record {a.id}")
    if not a.ref.strip() or not a.by.strip():
        sys.exit("A name and a reference (ticket, email, or minutes) are required.")
    if a.date > dt.date.today():
        sys.exit("The decision date is in the future.")
    allowed = dict(decide=("exceptions", "risks"), review=("policies", "obligations", "risks"), close=("exceptions", "findings", "risks"))[a.cmd]
    if kind not in allowed:
        sys.exit(f"'{a.cmd}' doesn't apply to {a.id}.")
    if r["status"] in ("closed", "retired"):
        sys.exit(f"{a.id} is already {r['status']}.")
    if a.cmd == "decide":
        if not a.date < a.expires <= a.date + dt.timedelta(days=MAX_DAYS):
            sys.exit("The expiry must be after the decision and within a year.")
        if kind == "exceptions":
            if r["status"] == "approved":
                r["renewals"] = r.get("renewals", 0) + 1
            r.update(status="approved", approver=a.by, approved_date=a.date.isoformat(), expires=a.expires.isoformat(), decision_ref=a.ref)
        else:
            r.update(status="accepted", treatment="accept", acceptance=dict(by=a.by, date=a.date.isoformat(), expires=a.expires.isoformat(),
                                                                           ref=a.ref, score=score(r), executive=a.executive))
    elif a.cmd == "review":
        if a.next <= a.date:
            sys.exit("The next review must be after this one.")
        if kind == "policies":
            r.update(status="approved", approver=a.by, approved_date=a.date.isoformat(), next_review=a.next.isoformat(), version=a.version or r.get("version"))
        else:
            r["next_due" if kind == "obligations" else "next_review"] = a.next.isoformat()
        if kind != "risks":
            c = {x["id"]: x for x in st.get("controls", [])}
            inf = {x for i in r.get("control_ids", []) if i in c for x in c[i]["csf"]} | set(r.get("csf", []))
            st.setdefault("evidence_register", []).append(dict(type="artifact", name=f"{r['name']}: {a.ref}", doc_date=a.date.isoformat(), owner=a.by,
                                                               informs=sorted(inf), quality="high"))
    else:
        r.update(status="closed", closed=dict(by=a.by, date=a.date.isoformat(), ref=a.ref))
    bad = [e for e in check(st)[0] if e.startswith(a.id)]
    if bad:
        sys.exit("Not logged. " + "; ".join(bad))
    st["grc"].setdefault("log", []).append(dict(date=a.date.isoformat(), id=a.id, action=a.cmd, by=a.by, ref=a.ref))
    print(f"Logged: {a.cmd} {a.id} by {a.by}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    today = dt.date.today()
    p = s.add_parser("validate"); p.add_argument("state")
    p = s.add_parser("watch"); p.add_argument("state"); p.add_argument("--out"); p.add_argument("--as-of", type=date, default=today); p.add_argument("--allow-repo", action="store_true")
    p = s.add_parser("import-risks"); p.add_argument("state"); p.add_argument("csv"); p.add_argument("--allow-repo", action="store_true")
    for c in ("decide", "review", "close"):
        p = s.add_parser(c); p.add_argument("state")
        for f in ("id", "by", "ref"):
            p.add_argument("--" + f, required=True)
        p.add_argument("--date", type=date, default=today); p.add_argument("--allow-repo", action="store_true")
        if c == "decide":
            p.add_argument("--expires", type=date, required=True); p.add_argument("--executive", action="store_true", help="the person deciding is an executive")
        if c == "review":
            p.add_argument("--next", type=date, required=True); p.add_argument("--version")
    a = ap.parse_args()
    st = load(a.state)
    if a.cmd == "validate":
        err, warn = check(st)
        for tag, xs in (("ERROR  ", err), ("WARNING", warn)):
            for x in xs:
                print(tag, x)
        print(f"{len(err)} errors, {len(warn)} warnings")
        sys.exit(bool(err))
    if a.cmd == "watch":
        err, _ = check(st)
        if err:
            print("\n".join("ERROR   " + e for e in err), file=sys.stderr)
            sys.exit("Fix these records first, so the digest can be trusted.")
        text = digest(st, a.as_of)
        if not a.out:
            return print(text, end="")
        guard(st, a.out, a.allow_repo)
        if pathlib.Path(a.out).resolve() == pathlib.Path(a.state).resolve():
            sys.exit("Choose a different output file.")
        pathlib.Path(a.out).write_text(text, encoding="utf-8")
        return print(f"Wrote {a.out}")
    guard(st, a.state, a.allow_repo)
    import_risks(st, a.csv) if a.cmd == "import-risks" else act(st, a)
    save(a.state, st)


if __name__ == "__main__":
    main()
