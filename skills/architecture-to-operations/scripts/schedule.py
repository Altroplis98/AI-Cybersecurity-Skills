#!/usr/bin/env python3
"""Turn the ownership calendar into work sessions with success criteria. Standard library only.

  schedule.py plan STATE --out NAME [--from YYYY-MM-DD] [--weeks 4] [--busy FILE.csv]   writes NAME.md and NAME.json
  schedule.py book STATE PLAN.json --by NAME [--ics FOLDER]                             records the sessions, writes .ics files

plan changes nothing. book is the approval step: it records who approved and what was booked. Neither sends anything.
Settings live in operations.scheduling in the state file. --busy is a CSV with the columns owner,start,end (local time).
"""
import argparse, csv, datetime as dt, hashlib, json, math, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ops as O

DEFAULTS = {"work_start": "09:00", "work_end": "16:00", "lunch_start": "12:00", "lunch_end": "13:00",
            "max_session_hours": 2, "max_hours_per_day": 4, "no_work_dates": []}
LEAD = {"weekly": 4, "biweekly": 7}  # how many days before the due date work may start; 10 for the rest
GRC_DONE = {"exception": "Renewed with a named approver and a new expiry date, or closed with the control restored",
            "policy": "Reviewed, with the approver, version, and next review date recorded",
            "risk": "A named owner's decision or finished treatment is logged on the risk record",
            "obligation": "Requirement met, with proof linked on the obligation record",
            "finding": "Fix verified by someone other than the person who made it, and the finding closed"}


def settings(st):
    s = {**DEFAULTS, **((st.get("operations") or {}).get("scheduling") or {})}
    if not s.get("timezone"):
        sys.exit('Set operations.scheduling.timezone in the state file first, for example "America/Chicago".')
    try:
        from zoneinfo import ZoneInfo
        s["zone"] = ZoneInfo(s["timezone"])
    except Exception:
        sys.exit(f"Time zone {s['timezone']!r} wasn't found. Check the spelling. On Windows, run: py -m pip install tzdata")
    for k in ("work_start", "work_end", "lunch_start", "lunch_end"):
        s[k] = dt.time.fromisoformat(s[k])
    s["off"] = {O.date(d) for d in s["no_work_dates"]}
    if s["work_start"] >= s["work_end"] or s["max_session_hours"] <= 0 or s["max_hours_per_day"] < s["max_session_hours"]:
        sys.exit("Check operations.scheduling: work hours must run forward, and max_hours_per_day can't be less than max_session_hours.")
    return s


def read_busy(path):
    out = {}
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rd = csv.DictReader(fh)
        if not {"owner", "start", "end"} <= set(rd.fieldnames or []):
            sys.exit("The busy file needs the columns owner,start,end.")
        for n, r in enumerate(rd, 2):
            try:
                a, b = (dt.datetime.fromisoformat(r[k].strip()) for k in ("start", "end"))
            except (ValueError, AttributeError):
                sys.exit(f"Busy file line {n}: use times like 2027-01-05T09:00.")
            if a.tzinfo or b.tzinfo:
                sys.exit(f"Busy file line {n}: use local times with no offset.")
            out.setdefault(r["owner"].strip(), []).append((a, b))
    return out


class Diary:
    """Finds free time for one owner, in 15-minute steps, inside working hours."""

    def __init__(self, s, busy):
        self.s, self.busy, self.used = s, list(busy), {}

    def workday(self, d):
        return d.weekday() < 5 and d not in self.s["off"]

    def before(self, first, due, hours, avoid):
        """The day before the due date if it's free, then earlier days, then the due date itself.
        Working back keeps the check close to its due date, so it covers the period it's meant to."""
        days = [first + dt.timedelta(days=i) for i in range((due - first).days + 1)][::-1]
        days = days[1:] + days[:1]
        for d in [d for d in days if d not in avoid] + [d for d in days if d in avoid]:
            sl = self.slot(d, d, hours)
            if sl:
                return sl
        return None

    def slot(self, first, last, hours):
        need, d = dt.timedelta(hours=hours), first
        while d <= last:
            if self.workday(d) and self.used.get(d, 0) + hours <= self.s["max_hours_per_day"]:
                a, end = dt.datetime.combine(d, self.s["work_start"]), dt.datetime.combine(d, self.s["work_end"])
                lunch = (dt.datetime.combine(d, self.s["lunch_start"]), dt.datetime.combine(d, self.s["lunch_end"]))
                while a + need <= end:
                    clash = [y for x, y in self.busy + [lunch] if a < y and a + need > x]
                    if not clash:
                        self.busy.append((a, a + need))
                        self.used[d] = self.used.get(d, 0) + hours
                        return a, a + need
                    a = max(clash)
                    a += (dt.datetime.min - a) % dt.timedelta(minutes=15)
            d += dt.timedelta(days=1)
        return None


def split(hours, most):
    """4 h with a 2 h limit -> [2, 2]. Rounded up to quarter hours."""
    n = max(1, math.ceil(hours / most - 1e-9))
    each = math.ceil(hours / n * 4 - 1e-9) / 4
    return [each] * n


def make_plan(st, first, weeks, busy):
    s = settings(st)
    err, _ = O.check(st)
    if err:
        O.report(err, [])
        sys.exit("Fix the errors before scheduling.")
    last = first + dt.timedelta(weeks=weeks) - dt.timedelta(days=1)
    controls, tasks, op = O.parts(st)
    ok, dom = O.approvals(st), {c["id"]: c["domain"] for c in controls}
    grc, note = O.grc_items(st)
    decide, trigger, jobs, daily = [], [], [], {}
    if note:
        decide.append(note)
    booked = {}
    for b in op.get("sessions", []):
        booked.setdefault((b["work_id"], b["due"]), []).append(b)
    now = dt.datetime.combine(first, dt.time())
    kept = 0

    def held(work_id, name, due):
        """Already booked? A session that has passed with nothing logged gets a new time and is named."""
        nonlocal kept
        b = booked.get((work_id, due))
        if not b:
            return False
        if max(dt.datetime.fromisoformat(x["end"]) for x in b) >= now:
            kept += 1
            return True
        decide.append(f"**Not logged:** {work_id} {name}, due {due}, had a session that has passed. Log it if it's done; otherwise use the new time below.")
        return False

    for t in sorted(O.active(tasks), key=lambda t: t["id"]):
        label = f"{t['id']} {t['name']}"
        if any(dom[c] not in ok for c in t["control_ids"]):
            decide.append(f"**Not approved:** {label}. Approve its domain first.")
            continue
        missing = [w for w, v in (("an owner", t.get("owner")), ("success criteria", t.get("success_criteria"))) if not v]
        if missing:
            decide.append(f"**Needs {' and '.join(missing)}:** {label}")
            continue
        job = dict(work_id=t["id"], name=t["name"], owner=t["owner"], hours=t["hours"], criteria=t["success_criteria"], evidence=t["evidence"])
        if t["frequency"] == "on-change":
            trigger.append(job)
        elif t["frequency"] == "daily":
            daily.setdefault(t["owner"], []).append((job, O.date(t["next_due"])))
        else:
            n, prev = 0, None
            while (due := O.step(O.date(t["next_due"]), t["frequency"], n)) <= last:
                if not held(t["id"], t["name"], due.isoformat()):
                    start = max(first, due - dt.timedelta(days=LEAD.get(t["frequency"], 10)), prev + dt.timedelta(days=1) if prev else first)
                    jobs.append({**job, "due": due, "start": start})
                prev, n = due, n + 1
    for g in grc:
        due = O.date(g["due"])
        if due > last:
            continue
        if not g["owner"]:
            decide.append(f"**Needs an owner:** {g['id']} {g['name']}")
        elif not held(g["id"], g["name"], g["due"]):
            jobs.append(dict(work_id=g["id"], name=g["name"], owner=g["owner"], hours=g["hours"], criteria=[GRC_DONE[g["kind"]]],
                             evidence="The updated GRC record", due=due, start=max(first, due - dt.timedelta(days=10))))
    diaries, out = {}, []

    def diary(owner):
        return diaries.setdefault(owner, Diary(s, busy.get(owner, []) + [
            (dt.datetime.fromisoformat(b["start"]), dt.datetime.fromisoformat(b["end"])) for b in op.get("sessions", []) if b["owner"] == owner]))

    def add(job, due, a, b, part, of, late):
        out.append({k: job[k] for k in ("work_id", "name", "owner", "criteria", "evidence")} |
                   dict(due=due.isoformat(), start=a.isoformat(timespec="minutes"), end=b.isoformat(timespec="minutes"), part=part, parts=of, late=late))

    for owner, items in sorted(daily.items()):  # fixed routine goes in first
        for i in range((last - first).days + 1):
            d = first + dt.timedelta(days=i)
            todo = [j for j, begin in items if d >= begin and not held(j["work_id"], j["name"], d.isoformat())] if diary(owner).workday(d) else []
            if todo:
                hrs = split(sum(j["hours"] for j in todo), 24)[0]
                sl = diary(owner).slot(d, d, hrs)
                if not sl:
                    decide.append(f"**No free time:** {owner}'s daily checks on {d}")
                    continue
                for j in todo:
                    add(j, d, *sl, 1, 1, False)
    for j in sorted(jobs, key=lambda j: (j["due"], j["work_id"])):
        sizes, got = split(j["hours"], s["max_session_hours"]), []
        for h in sizes:
            sl = diary(j["owner"]).before(j["start"], j["due"], h, {a.date() for a, _ in got}) if j["due"] >= first else None
            sl = sl or diary(j["owner"]).slot(max(first, j["due"]), last, h)
            if sl:
                got.append(sl)
        got.sort()
        for i, (a, b) in enumerate(got, 1):
            add(j, j["due"], a, b, i, len(got), a.date() > j["due"])
        if len(got) < len(sizes):
            decide.append(f"**No free time:** {j['work_id']} {j['name']} ({j['owner']}): {len(got)} of {len(sizes)} sessions fit")
        elif got[-1][0].date() > j["due"]:
            why = "is overdue" if j["due"] < first else "doesn't fit before its due date"
            decide.append(f"**Late:** {j['work_id']} {j['name']} {why} ({j['due']}). Session set for {got[-1][0]:%Y-%m-%d} ({j['owner']})")
    out.sort(key=lambda x: (x["start"], x["owner"], x["work_id"]))
    return dict(org=st["meta"].get("org_alias", ""), fictional=st["meta"].get("data_class") == "fictional", timezone=s["timezone"], first=first.isoformat(),
                last=last.isoformat(), busy_checked=sorted(busy), already_booked=kept, sessions=out, decide=decide, on_change=trigger)


def when(x):
    a, b = dt.datetime.fromisoformat(x["start"]), dt.datetime.fromisoformat(x["end"])
    return f"{a:%a %b} {a.day}, {a:%H:%M}–{b:%H:%M}"


def title(x):
    return f"{x['work_id']} {x['name']}" + (f" (part {x['part']} of {x['parts']})" if x["parts"] > 1 else "")


def write_plan(p, out):
    owners = sorted({x["owner"] for x in p["sessions"]})
    unchecked = [o for o in owners if o not in p["busy_checked"]]
    L = [f"# Security Work Schedule: {O.md(p['org'])}", "",
         ("**Fictional example data**" if p["fictional"] else "**Confidential: keep on company systems**") + f" · {p['first']} to {p['last']} · Times are {p['timezone']}", "",
         f"**Proposed, not booked.** {len(p['sessions'])} new sessions" + (f"; {p['already_booked']} pieces of work already booked." if p["already_booked"] else ".")]
    if unchecked:
        L += ["", f"**Calendars not checked for conflicts:** {', '.join(map(O.md, unchecked))}"]
    L += ["", "## Needs a decision", ""] + ([f"- {O.md(d)}" for d in p["decide"]] or ["Nothing right now."])
    for o in owners:
        mine = [x for x in p["sessions"] if x["owner"] == o]
        hrs = sum({(x["start"], x["end"]): (dt.datetime.fromisoformat(x["end"]) - dt.datetime.fromisoformat(x["start"])).total_seconds() / 3600 for x in mine}.values())
        L += ["", f"## {O.md(o)}: {hrs:g} hour{'' if hrs == 1 else 's'}", "", "| When | Work | Due | Done when | Evidence |", "|---|---|---|---|---|"]
        L += [f"| {when(x)} | {O.md(title(x))} | {x['due']}{' **late**' if x['late'] else ''} | {O.md('; '.join(x['criteria']))} | {O.md(x['evidence'])} |" for x in mine]
    if p["on_change"]:
        L += ["", "## Done when something changes (no meeting)", "", "| Work | Owner | Done when |", "|---|---|---|"]
        L += [f"| {O.md(x['work_id'] + ' ' + x['name'])} | {O.md(x['owner'])} | {O.md('; '.join(x['criteria']))} |" for x in p["on_change"]]
    pathlib.Path(out + ".md").write_text("\n".join(L) + "\n", encoding="utf-8")
    pathlib.Path(out + ".json").write_text(json.dumps(p, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {out}.md and {out}.json: {len(p['sessions'])} sessions proposed, {len(p['decide'])} need a decision. Nothing is booked yet.")


def esc(s):
    return re.sub(r"([\\;,])", r"\\\1", str(s)).replace("\r", "").replace("\n", "\\n")


def fold(line):
    out, cur = [], ""
    for ch in line:  # 75 bytes a line, never splitting a character
        if len((cur + ch).encode()) > 74:
            out.append(cur)
            cur = " "
        cur += ch
    return "\r\n".join(out + [cur])


def write_ics(p, folder, zone):
    folder = pathlib.Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    utc = lambda s: dt.datetime.fromisoformat(s).replace(tzinfo=zone).astimezone(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    files = []
    for o in sorted({x["owner"] for x in p["sessions"]}):
        groups = {}
        for x in p["sessions"]:
            if x["owner"] == o:
                groups.setdefault((x["start"], x["end"]), []).append(x)
        L = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//architecture-to-operations//schedule//EN", "METHOD:PUBLISH"]
        for (a, b), xs in groups.items():
            body = "\n\n".join(f"{title(x)}\nOwner: {x['owner']}\nDue: {x['due']}\nDone when:\n" + "\n".join(f"[ ] {c}" for c in x["criteria"]) +
                               f"\nEvidence to save: {x['evidence']}" for x in xs)
            uid = hashlib.sha256("|".join([p["org"]] + [f"{x['work_id']}@{x['due']}#{x['part']}@{x['start']}" for x in xs]).encode()).hexdigest()[:32]
            L += ["BEGIN:VEVENT", f"UID:{uid}@ops-schedule", f"DTSTAMP:{stamp}", f"DTSTART:{utc(a)}", f"DTEND:{utc(b)}",
                  "SUMMARY:" + esc("Security work: " + (title(xs[0]) if len(xs) == 1 else "daily checks")), "DESCRIPTION:" + esc(body),
                  "CLASS:PRIVATE", "TRANSP:OPAQUE", "END:VEVENT"]
        slug = re.sub(r"[^a-z0-9]+", "-", o.lower()).strip("-") or "owner"
        f = folder / f"{slug}.ics"
        if f in files:
            f = folder / f"{slug}-{hashlib.sha256(o.encode()).hexdigest()[:6]}.ics"
        f.write_bytes(("\r\n".join(map(fold, L + ["END:VCALENDAR"])) + "\r\n").encode())
        files.append(f)
    return files


def book(st, p, by):
    """Refuse a plan that no longer matches the register, so nobody books work that has changed or is already done."""
    _, tasks, op = O.parts(st)
    ok = O.approvals(st)
    dom = {c["id"]: c["domain"] for c in O.parts(st)[0]}
    live = {t["id"]: t for t in O.active(tasks)}
    grc = {(g["id"], g["due"]): g for g in O.grc_items(st)[0]}
    now, have, bad = dt.datetime.now(), {b["id"] for b in op.get("sessions", [])}, []
    for x in p["sessions"]:
        t, g = live.get(x["work_id"]), grc.get((x["work_id"], x["due"]))
        key = f"{x['work_id']}@{x['due']}#{x['part']}@{x['start']}"
        if t:
            if any(dom[c] not in ok for c in t["control_ids"]):
                bad.append(f"{key}: domain is no longer approved")
            elif t["owner"] != x["owner"] or t.get("success_criteria") != x["criteria"]:
                bad.append(f"{key}: owner or success criteria changed")
            elif x["due"] < t["next_due"]:
                bad.append(f"{key}: already completed")
        elif not g:
            bad.append(f"{key}: no longer on the calendar")
        elif g["owner"] != x["owner"]:
            bad.append(f"{key}: owner changed")
        if key in have:
            bad.append(f"{key}: already booked")
        if dt.datetime.fromisoformat(x["start"]) >= dt.datetime.fromisoformat(x["end"]):
            bad.append(f"{key}: ends before it starts")
    if bad:
        sys.exit("Not booked. The plan is out of date; run plan again.\n" + "\n".join(bad))
    if not p["sessions"]:
        sys.exit("The plan has no sessions to book.")
    op.setdefault("sessions", []).extend(
        dict(id=f"{x['work_id']}@{x['due']}#{x['part']}@{x['start']}", work_id=x["work_id"], due=x["due"], owner=x["owner"], start=x["start"], end=x["end"],
             approved_by=by, approved_on=now.date().isoformat()) for x in p["sessions"])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("plan"); q.add_argument("state"); q.add_argument("--out", required=True); q.add_argument("--from", dest="first", type=O.date, default=dt.date.today() + dt.timedelta(days=1))
    q.add_argument("--weeks", type=int, default=4); q.add_argument("--busy")
    b = s.add_parser("book"); b.add_argument("state"); b.add_argument("plan"); b.add_argument("--by", required=True); b.add_argument("--ics")
    for x in (q, b):
        x.add_argument("--allow-repo", action="store_true", help="only for a private, company-owned repository")
    a = ap.parse_args()
    st = O.load(a.state)
    if a.cmd == "plan":
        if not 1 <= a.weeks <= 26:
            sys.exit("--weeks must be 1 to 26.")
        O.guard(st, a.out, a.allow_repo)
        write_plan(make_plan(st, a.first, a.weeks, read_busy(a.busy) if a.busy else {}), a.out)
        return
    if not a.by.strip():
        sys.exit("Name the person who approved the schedule.")
    p, zone = json.loads(pathlib.Path(a.plan).read_text(encoding="utf-8")), settings(st)["zone"]
    if p["timezone"] != settings(st)["timezone"]:
        sys.exit("The time zone changed since this plan was made. Run plan again.")
    if a.ics:
        O.guard(st, pathlib.Path(a.ics) / "x", a.allow_repo)
    book(st, p, a.by)
    files = write_ics(p, a.ics, zone) if a.ics else []
    O.save(a.state, st)
    print(f"Recorded {len(p['sessions'])} sessions, approved by {a.by}." + (" Calendar files: " + ", ".join(map(str, files)) if files else "") + " No invitations were sent.")


if __name__ == "__main__":
    main()
