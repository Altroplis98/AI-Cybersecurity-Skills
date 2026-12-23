"""Offline tests with fictional data: python -m pytest skills/architecture-to-operations/tests"""
import copy
import datetime as dt
import json
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import ops as O  # noqa: E402
import schedule as S  # noqa: E402

START = dt.date(2026, 12, 28)


@pytest.fixture
def st():
    return copy.deepcopy(O.load(ROOT / "assets/example/session-state.json"))


def approve(st):
    st["operations"]["approvals"] = [dict(domain="identity", approved_by="x", date="2026-12-22", fingerprint=O.fingerprint(st, "identity"))]


def task(st, i):
    return next(t for t in st["operations"]["tasks"] if t["id"] == i)


def times(p):
    return [(x["owner"], x["work_id"], dt.datetime.fromisoformat(x["start"]), dt.datetime.fromisoformat(x["end"])) for x in p["sessions"]]


def test_sessions_respect_hours_holidays_and_never_overlap(st):
    for t in st["operations"]["tasks"]:
        t["owner"] = "One Person"
    approve(st)
    ts = sorted(times(S.make_plan(st, START, 12, {})), key=lambda x: x[2])
    assert len(ts) > 10
    for _, _, a, b in ts:
        assert a.weekday() < 5 and a.date().isoformat() != "2027-01-01" and a.hour >= 9 and b <= b.replace(hour=16, minute=0)
        assert not (a.hour < 13 and b > b.replace(hour=12, minute=0))
    assert all(x[3] <= y[2] for x, y in zip(ts, ts[1:]))


def test_busy_time_is_avoided_and_full_diary_is_reported(st):
    p = S.make_plan(st, START, 4, {"Security Manager": [(dt.datetime(2026, 12, 28), dt.datetime(2027, 2, 1))]})
    assert not [x for x in p["sessions"] if x["owner"] == "Security Manager"]
    assert any("No free time" in d and "IAM-02-T2" in d for d in p["decide"])


def test_work_lands_near_its_due_date_and_parts_on_separate_days(st):
    p = S.make_plan(st, START, 4, {})
    assert next(x for x in p["sessions"] if x["work_id"] == "IAM-04-T1")["start"].startswith("2027-01-04")
    days = [x["start"][:10] for x in p["sessions"] if x["work_id"] == "IAM-03-T1"]
    assert len(set(days)) == 2 and max(days) <= "2027-01-05"


def test_no_owner_no_criteria_or_no_approval_means_no_session(st):
    task(st, "IAM-02-T1").pop("success_criteria")
    p = S.make_plan(st, START, 4, {})  # that edit also voided the approval
    assert not p["sessions"] and all("Not approved" in d for d in p["decide"])
    approve(st)
    p = S.make_plan(st, START, 4, {})
    assert not {"IAM-02-T1", "IAM-05-T1"} & {x["work_id"] for x in p["sessions"]}
    assert any("success criteria" in d and "IAM-02-T1" in d for d in p["decide"])


def test_overdue_is_first_and_flagged(st):
    x = next(x for x in S.make_plan(st, START, 4, {})["sessions"] if x["work_id"] == "IAM-06-T1")
    assert x["late"] and x["start"].startswith("2026-12-28")


def test_booked_work_is_not_planned_twice_and_missed_work_comes_back(st):
    p = S.make_plan(st, START, 4, {})
    S.book(st, p, "Security Manager")
    again = S.make_plan(st, START, 4, {})
    assert not again["sessions"] and again["already_booked"]
    later = S.make_plan(st, dt.date(2027, 1, 11), 1, {})
    assert "IAM-04-T1" in {x["work_id"] for x in later["sessions"]} and any("Not logged" in d for d in later["decide"])
    with pytest.raises(SystemExit):
        S.book(st, p, "Security Manager")


@pytest.mark.parametrize("change", [lambda t: t.update(owner="Someone Else"), lambda t: t.update(next_due="2027-02-10"), lambda t: t.update(success_criteria=["x"])])
def test_stale_plan_is_refused_and_nothing_is_recorded(st, change):
    p = S.make_plan(st, START, 4, {})
    change(task(st, "IAM-02-T1"))
    approve(st)
    with pytest.raises(SystemExit):
        S.book(st, p, "x")
    assert not st["operations"].get("sessions")


def test_daily_tasks_share_one_session(st):
    for i in ("IAM-02-T1", "IAM-04-T2"):
        task(st, i).update(frequency="daily", hours=0.5, next_due="2026-12-28")
    approve(st)
    p = S.make_plan(st, START, 1, {})
    day = [x for x in p["sessions"] if x["due"] == "2026-12-29" and x["owner"] == "Security Analyst"]
    assert len(day) == 2 and len({(x["start"], x["end"]) for x in day}) == 1


def test_calendar_files_are_valid_private_and_in_utc_across_dst(st, tmp_path):
    t = task(st, "IAM-02-T1")
    t.update(name="Review; users, \\ café " + "x" * 80 + "\nBEGIN:VEVENT", next_due="2027-03-17", frequency="annual")
    approve(st)
    p = S.make_plan(st, dt.date(2027, 3, 15), 1, {})
    p["sessions"] = [x for x in p["sessions"] if x["work_id"] == "IAM-02-T1"]
    raw = S.write_ics(p, tmp_path, S.settings(st)["zone"])[0].read_bytes()
    assert all(len(line) <= 75 for line in raw.split(b"\r\n")) and b"\n" not in raw.replace(b"\r\n", b"")
    text = raw.decode().replace("\r\n ", "")
    assert text.count("\r\nBEGIN:VEVENT") == 1 and "CLASS:PRIVATE" in text and "ATTENDEE" not in text and "[ ] " in text
    local = dt.datetime.fromisoformat(p["sessions"][0]["start"])  # Chicago is UTC-5 once daylight time starts
    assert f"DTSTART:{local + dt.timedelta(hours=5):%Y%m%dT%H%M%SZ}" in text


def test_real_data_is_refused_inside_a_git_repo(st, tmp_path):
    (tmp_path / ".git").mkdir()
    st["meta"].pop("data_class")
    with pytest.raises(SystemExit):
        O.guard(st, tmp_path / "schedule", False)
    O.guard({"meta": {"data_class": "fictional"}}, tmp_path / "schedule", False)
