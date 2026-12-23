#!/usr/bin/env python3
"""Convert a v1 (0-4) session-state file to v2.0 (0-3). The original is left unchanged.

    python3 migrate_state.py old.json new.json
"""
import json, pathlib, sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
src, dst = map(pathlib.Path, sys.argv[1:])
if src.resolve() == dst.resolve():
    sys.exit("Choose a different output file, so the original is kept.")
st = json.loads(src.read_text(encoding="utf-8"))
if st.get("meta", {}).get("schema_version") == "2.0":
    sys.exit("Already schema 2.0. Nothing to do.")

notes = []
for f, p in st.get("target_profile", {}).items():
    tier = p.pop("target_tier", None)
    if tier is not None:
        p["target_score"] = min(tier, 3)
        notes.append(f"{f}: target Tier {tier} became target score {p['target_score']}. Confirm it.")
for c in st.get("assessment", {}).get("categories", []):
    old = c.get("current")
    if old is not None and old >= 3:
        c["current"] = 3 if c.get("confidence") == "evidence-backed" else 2
        notes.append(f"{c['id']}: {old} became {c['current']}. " +
                     ("Confirm the evidence shows it was verified." if c["current"] == 3 else "No evidence on file, so it's capped at 2."))
    if c.get("target") is not None:
        c["target"] = min(c["target"], 3)
for g in st.get("gaps", []):
    c = next((c for c in st["assessment"]["categories"] if c["id"] == g.get("category")), None)
    if c and c.get("target") is not None:
        g["delta"] = c["target"] - (c.get("current") or 0)
if st.get("gaps"):
    notes.append("Gap sizes were recalculated. Recheck which gaps are critical and their order.")
for r in st.get("roadmap", []):
    if "4" in (r.get("score_movement") or ""):
        notes.append(f"Roadmap '{r['name']}': '{r['score_movement']}' uses the old scale. Update it.")
st.setdefault("meta", {})["schema_version"] = "2.0"
dst.write_text(json.dumps(st, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
print(f"Wrote {dst}\n\nTo confirm ({len(notes)}):")
print("\n".join("- " + n for n in notes) or "- nothing")
