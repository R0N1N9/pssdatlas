"""python -m pssd.loop run | agenda | done ID"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys

from . import agenda as ag
from . import state as st
from .diff import changed, diff
from .report import headline, render
from .site import build as build_site

REPORTS = st.REPO_ROOT / "reports"
SUMMARY = st.REPO_ROOT / "data" / "loop" / "summary.json"


def run(today: dt.date, offline: bool) -> int:
    old = st.load()
    new = st.collect(offline=offline)
    d = diff(old, new)
    agenda = ag.load()
    change = ag.update(agenda, ag.raise_items(new, d, today.isoformat()), today.isoformat())
    y, wk, _ = today.isocalendar()
    week = f"{y}-W{wk:02d}"
    is_change = changed(d) or bool(change["opened"] or change["closed"])
    target = REPORTS / f"{week}.md"
    if not is_change and target.exists():
        # A second run in the same week with nothing new keeps that week's report.
        print(f"{week}: no changes since the last run; kept {target.name}")
        SUMMARY.write_text(json.dumps({"week": week, "changed": False, "headline": "No changes since the last run.",
                                       "report": f"reports/{week}.md", "opened": [], "closed": []}, indent=1) + "\n",
                           encoding="utf-8")
        return 0
    text = render(week, d, new, agenda, change)
    REPORTS.mkdir(exist_ok=True)
    target.write_text(text, encoding="utf-8")
    (REPORTS / "latest.md").write_text(text, encoding="utf-8")
    ag.save(agenda)
    st.save(new)
    summary = {"week": week, "changed": is_change,
               "headline": headline(d, new, change), "report": f"reports/{week}.md",
               "opened": change["opened"], "closed": change["closed"]}
    SUMMARY.write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    build_site()
    print(f"{week}: {summary['headline']}")
    print(f"Wrote reports/{week}.md")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="python -m pssd.loop")
    p.add_argument("--offline", action="store_true", help="Do not look up live source versions.")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="Snapshot, diff, update the agenda, write the report.")
    r.add_argument("--date", help="Report date (YYYY-MM-DD), default today")
    sub.add_parser("agenda", help="List open agenda items.")
    sub.add_parser("site", help="Rebuild the report pages in docs/reports/ from reports/*.md.")
    dn = sub.add_parser("done", help="Close an agenda item.")
    dn.add_argument("id")
    dn.add_argument("--note", default="")
    args = p.parse_args(argv)

    if args.cmd == "run":
        return run(dt.date.fromisoformat(args.date) if args.date else dt.date.today(), args.offline)
    if args.cmd == "site":
        print("\n".join(build_site()))
        return 0
    agenda = ag.load()
    if args.cmd == "agenda":
        for i in ag.ranked(agenda):
            print(f"[{i['priority']:<6}] {i['id']:<40} {i['title']}")
        return 0
    ag.close(agenda, args.id, dt.date.today().isoformat(), args.note)
    ag.save(agenda)
    print(f"Closed {args.id}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
