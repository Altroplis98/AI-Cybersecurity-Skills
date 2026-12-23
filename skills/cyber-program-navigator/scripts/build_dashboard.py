#!/usr/bin/env python3
"""Build the health dashboard from a session-state JSON file. Standard library only.

    python3 build_dashboard.py state.json dashboard.html [--as-of YYYY-MM-DD] [--fragment]
"""
import argparse, datetime as dt, importlib.util, json, pathlib, sys

FUNCS = {"GV": "Govern", "ID": "Identify", "PR": "Protect", "DE": "Detect", "RS": "Respond", "RC": "Recover"}
CATS = {"GV.OC": "Org Context", "GV.RM": "Risk Strategy", "GV.RR": "Roles & Auth", "GV.PO": "Policy", "GV.OV": "Oversight",
        "GV.SC": "Supply Chain", "ID.AM": "Asset Mgmt", "ID.RA": "Risk Assess", "ID.IM": "Improvement", "PR.AA": "Identity/Access",
        "PR.AT": "Awareness", "PR.DS": "Data Security", "PR.PS": "Platform Sec", "PR.IR": "Infra Resilience",
        "DE.CM": "Cont. Monitoring", "DE.AE": "Event Analysis", "RS.MA": "Incident Mgmt", "RS.AN": "Incident Analysis",
        "RS.CO": "IR Comms", "RS.MI": "Mitigation", "RC.RP": "Recovery Exec", "RC.CO": "Recovery Comms"}
CIS = ["", "Enterprise Assets", "Software Assets", "Data Protection", "Secure Config", "Account Mgmt", "Access Control",
       "Vuln Mgmt", "Audit Logs", "Email & Browser", "Malware Defenses", "Data Recovery", "Network Infrastructure",
       "Network Monitoring", "Awareness Training", "Service Providers", "App Security", "Incident Response", "Pen Testing"]
# CIS controls mapped to each CSF category (see references/csf-cis-mapping.md). Govern is scored directly.
CSF_CIS = {"GV.SC": [15], "ID.AM": [1, 2, 3], "ID.RA": [7, 18], "ID.IM": [17, 18], "PR.AA": [5, 6], "PR.AT": [14],
           "PR.DS": [3, 11], "PR.PS": [4, 7, 10, 16], "PR.IR": [11, 12], "DE.CM": [8, 13], "DE.AE": [8, 13],
           "RS.MA": [17], "RS.AN": [17], "RS.CO": [17], "RS.MI": [17], "RC.RP": [11, 17], "RC.CO": [11, 17]}
PER_YEAR = {"daily": 260, "weekly": 52, "biweekly": 26, "monthly": 12, "quarterly": 4, "semiannual": 2, "annual": 1, "on-change": 0}
TIERS = [("analyst", "Analyst"), ("engineer", "Engineer"), ("manager", "Manager"), ("partner", "Partner teams")]
DOMAINS = {"identity": "Identity", "network-ot": "Network and OT", "endpoint": "Endpoint and email", "cloud": "Cloud", "data": "Data",
           "detection": "Detection and response", "recovery": "Recovery", "governance": "Governance, people and vendors"}


def grc_module():
    """The grc-program skill owns the GRC rules, so use its copy instead of repeating them here."""
    p = pathlib.Path(__file__).resolve().parents[2] / "grc-program/scripts/grc.py"
    if not p.exists():
        return None
    spec = importlib.util.spec_from_file_location("grc", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def grc_view(st, today):
    if not st.get("grc"):
        return None
    m = grc_module()
    if not m:
        print("WARNING GRC tab left out: the grc-program skill isn't installed next to this one.", file=sys.stderr)
        return None
    err, _ = m.check(st)
    if err:
        sys.exit("Fix these GRC records first:\n" + "\n".join(err))
    return m.analyze(st, today)


def guard(st, out, allow_repo):
    if st["meta"].get("data_class") == "fictional" or allow_repo:
        return
    for d in pathlib.Path(out).resolve().parents:
        if (d / ".git").exists():
            sys.exit(f"Stopped: {out} is inside a git repository ({d}). The health dashboard must stay on company systems.\n"
                     "Save it to approved company storage. Use --allow-repo only for a private, company-owned repository.")


def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def status_of(s):
    if s.get("score") is not None:
        return "implemented" if s["score"] == 3 else "not-implemented" if s["score"] == 0 else "partial"
    return s.get("status")


def ops_view(st, cats, today):
    controls = [c for c in st.get("controls", []) if c["status"] != "retired"]
    ops = st.get("operations") or {}
    if not controls:
        return None
    tasks = [t for t in ops.get("tasks", []) if t.get("status", "active") == "active"]
    by_id = {t["id"]: t for t in tasks}
    comps = ops.get("completions", [])
    late = [t for t in tasks if t.get("next_due") and dt.date.fromisoformat(t["next_due"]) < today]
    start = today - dt.timedelta(days=365)
    done = [c for c in comps if c.get("due") and start <= dt.date.fromisoformat(c["due"]) <= today]
    on_time = sum(c["completed"] <= c["due"] for c in done)
    # An overdue task counts as a miss, so skipped work can't inflate the rate.
    denom = len(done) + sum(dt.date.fromisoformat(t["next_due"]) >= start for t in late)
    last = {}
    for c in sorted(comps, key=lambda c: c["completed"]):
        last[c["task_id"]] = c
    failed = [by_id[k] for k, c in last.items() if c["result"] == "fail" and k in by_id]
    unowned = [c for c in controls if not c.get("owner") and c["status"] != "planned"]

    att = [dict(id=t["id"], name=t["name"], owner=t.get("owner"),
                issue=f"{(today - dt.date.fromisoformat(t['next_due'])).days} days overdue") for t in sorted(late, key=lambda t: t["next_due"])]
    att += [dict(id=t["id"], name=t["name"], owner=t.get("owner"), issue="last check failed") for t in failed]
    att += [dict(id=c["id"], name=c["name"], owner=None, issue="control has no owner") for c in unowned]
    att += [dict(id=t["id"], name=t["name"], owner=None, issue="task has no owner") for t in tasks if not t.get("owner")]

    cap = {c["tier"]: c["hours_per_month"] for c in ops.get("capacity", [])}
    capacity = []
    for tier, label in TIERS:
        mine = [t for t in tasks if t["tier"] == tier]
        if mine or tier in cap:
            need, have = sum(t["hours"] * PER_YEAR[t["frequency"]] for t in mine) / 12, cap.get(tier)
            capacity.append(dict(tier=tier, label=label, available=have, planned=round(need, 1), pct=round(need / have * 100) if have else None))

    trouble = {}
    ctl = {c["id"]: c for c in controls}
    for t, why in [(t, "overdue") for t in late] + [(t, "failed") for t in failed]:
        for cid in t["control_ids"]:
            for cat in ctl.get(cid, {}).get("csf", []):
                trouble.setdefault(cat, []).append(f"{t['id']} {why}")
    revisit = [dict(id=c["id"], reason=f"scored 3, but {', '.join(sorted(set(trouble[c['id']])))}")
               for c in cats if c["current"] == 3 and c["id"] in trouble]

    soon = (today + dt.timedelta(days=30)).isoformat()
    upcoming = sorted((t for t in tasks if t.get("next_due") and today.isoformat() <= t["next_due"] <= soon), key=lambda t: t["next_due"])
    return dict(on_time_pct=round(on_time / denom * 100) if denom else None, on_time_n=on_time, on_time_d=denom,
                overdue=len(late), unowned_controls=len(unowned), failed=len(failed), attention=att, capacity=capacity, revisit=revisit,
                upcoming=[dict(id=t["id"], name=t["name"], owner=t.get("owner"), due=t["next_due"], hours=t["hours"]) for t in upcoming],
                domains=[dict(name=n, **{k: sum(c["domain"] == d and c["status"] == s for c in controls)
                                         for k, s in (("in_place", "in-place"), ("partial", "partial"), ("planned", "planned"))})
                         for d, n in DOMAINS.items() if any(c["domain"] == d for c in controls)])


def view(st, today):
    if st.get("meta", {}).get("schema_version") != "2.0":
        sys.exit("This file isn't schema 2.0 (0-3 scoring). Run migrate_state.py on it first.")
    safe = [s for s in st["assessment"].get("cis_safeguards", []) if status_of(s) != "N-A"]
    ig1_miss = {s["control"] for s in safe if s.get("ig") == "IG1" and status_of(s) == "not-implemented"}
    cats = []
    for c in st["assessment"]["categories"]:
        cur = c.get("current")
        tgt = c.get("target", st["target_profile"].get(c["id"][:2], {}).get("target_score", 3))
        for v in (cur, tgt):
            if v is not None and not 0 <= v <= 3:
                sys.exit(f"{c['id']}: score {v} is outside 0-3.")
        if cur is not None and cur > 2 and c.get("confidence") != "evidence-backed":
            print(f"WARNING {c['id']}: scored {cur} without evidence. Scores above 2 need proof.", file=sys.stderr)
        delta = round(tgt - (cur or 0), 2)
        miss = bool(ig1_miss & set(CSF_CIS.get(c["id"], [])))
        cats.append(dict(id=c["id"], name=CATS.get(c["id"], c["id"]), current=cur, target=tgt, confidence=c.get("confidence", "unknown"),
                         delta=delta, ig1_miss=miss, critical=delta >= 2 or cur == 0 or miss))
    funcs = []
    for f, n in FUNCS.items():
        mine = [c for c in cats if c["id"].startswith(f)]
        funcs.append(dict(id=f, name=n, current=mean([c["current"] for c in mine]),
                          target=st["target_profile"].get(f, {}).get("target_score") or mean([c["target"] for c in mine]) or 0))
    cis = []
    for n in range(1, 19):
        mine = [status_of(s) for s in safe if s["control"] == n]
        if mine:
            pct = [round(mine.count(k) / len(mine) * 100) for k in ("implemented", "partial", "not-implemented")]
            cis.append(dict(n=n, name=CIS[n], imp=pct[0], par=pct[1], no=pct[2]))
    ig1 = [status_of(s) for s in safe if s.get("ig") == "IG1"]
    m = st["meta"]
    return dict(meta=dict(org_alias=m.get("org_alias", ""), assessor=m.get("assessor", ""), as_of_date=today.isoformat(),
                          assessment_version=m.get("assessment_version", 1), fictional=m.get("data_class") == "fictional",
                          frameworks=dict(implementation_group=m.get("frameworks", {}).get("implementation_group", ""))),
                functions=funcs, categories=cats, cis=cis,
                ig1_complete=round(ig1.count("implemented") / len(ig1) * 100) if ig1 else None,
                stack=[dict(domain=s["domain"], tool=s["tool"], coverage=s.get("coverage_pct", 0), owner=s.get("owner") or "(unowned)",
                            shelfware=s.get("shelfware", False)) for s in st.get("stack_map", [])],
                roadmap=[dict(name=r["name"], horizon=r["horizon"], moves=r.get("score_movement") or ", ".join(r.get("moves", [])),
                              effort=r.get("effort", ""), cost=r.get("cost_band", "")) for r in st.get("roadmap", [])],
                ops=ops_view(st, cats, today), grc=grc_view(st, today))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("state"); ap.add_argument("out")
    ap.add_argument("--as-of", type=dt.date.fromisoformat, default=dt.date.today())
    ap.add_argument("--fragment", action="store_true", help="leave out the html/head/body wrapper")
    ap.add_argument("--allow-repo", action="store_true", help="only for a private, company-owned repository")
    a = ap.parse_args()
    st = json.loads(pathlib.Path(a.state).read_text(encoding="utf-8"))
    guard(st, a.out, a.allow_repo)
    tpl = (pathlib.Path(__file__).resolve().parent.parent / "assets/dashboard-template.html").read_text(encoding="utf-8")
    data = json.dumps(view(st, a.as_of), ensure_ascii=False).replace("<", "\\u003c")
    head, rest = tpl.split("/*STATE_BEGIN*/"); tail = rest.split("/*STATE_END*/")[1]
    page = head + data + tail
    if not a.fragment:
        page = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
                "<title>Cybersecurity Program Health</title></head><body>" + page + "</body></html>")
    pathlib.Path(a.out).write_text(page, encoding="utf-8")
    print(f"Wrote {a.out}")


if __name__ == "__main__":
    main()
