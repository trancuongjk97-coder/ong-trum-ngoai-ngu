"""Validate daily.json. Run: python3 -X utf8 check_daily.py   (exit 1 on any problem)"""
import datetime
import json
import pathlib
import re
import sys

here = pathlib.Path(__file__).resolve().parent
html = (here / "index.html").read_text(encoding="utf-8")
base = html[: html.find("window.DAILY=")]
seen = {"en": {x.lower() for x in re.findall(r'"w":"([^"]+)"', base)}, "zh": set(re.findall(r'"zh":"([^"]+)"', base))}
bad, dates = [], []
days = json.loads((here / "daily.json").read_text(encoding="utf-8"))["days"]
for d in days:
    dates.append(d["date"])
    datetime.date.fromisoformat(d["date"])
    for lang in ("en", "zh"):
        x, at = d[lang], d["date"] + " " + lang
        if x["level"] not in (1, 2, 3, 4) or not x["topic"].strip():
            bad.append(at + ": level/topic")
        if not 5 <= len(x["words"]) <= 8:
            bad.append("%s: %d words (need 5-8)" % (at, len(x["words"])))
        if len({w["vi"] for w in x["words"]}) != len(x["words"]):
            bad.append(at + ": two words share the same vi meaning")
        for w in x["words"]:
            need = ("w", "ipa", "pos", "vi", "ex", "exVi") if lang == "en" else ("zh", "py", "hv", "vi", "en")
            if any(not str(w.get(k, "")).strip() for k in need):
                bad.append("%s: missing field in %s" % (at, w))
            if lang == "zh" and any(not str(w.get("ex", {}).get(k, "")).strip() for k in ("zh", "py", "vi")):
                bad.append("%s: missing example in %s" % (at, w))
            key = str(w.get("w", "")).lower() if lang == "en" else str(w.get("zh", ""))
            if key in seen[lang]:
                bad.append("%s: duplicate word %s" % (at, key))
            seen[lang].add(key)
        if not 4 <= len(x["quiz"]) <= 6:
            bad.append(at + ": need 4-6 quiz questions")
        for q in x["quiz"]:
            o = q["options"]
            if len(o) != 4 or len(set(o)) != 4 or q["answer"] not in (0, 1, 2, 3) or not q["q"].strip() or not q["explain"].strip():
                bad.append("%s: bad question %s" % (at, q["q"]))
if dates != sorted(set(dates)):
    bad.append("dates must be unique and ascending")
print("\n".join(bad) if bad else "OK: %d days, last %s" % (len(days), dates[-1]))
sys.exit(1 if bad else 0)
