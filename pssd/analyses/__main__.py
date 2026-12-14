"""python -m pssd.analyses status | run [IDS...] [--due] | baseline | check"""

from __future__ import annotations

import argparse
import sys

from . import adopt_versions, load, load_manifest, now, record, run, save_manifest, source_versions, status


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pssd.analyses", description="Registered research analyses.")
    ap.add_argument("--offline", action="store_true", help="Do not look up live source versions.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status", help="Show which analyses are up to date and why the others are not.")
    sub.add_parser("check", help="Validate the registry (scripts and inputs exist, no cycles).")
    b = sub.add_parser("baseline", help="Record the committed outputs as current, without running anything.")
    b.add_argument("ids", nargs="*")
    r = sub.add_parser("run", help="Run analyses (and record them in the manifest).")
    r.add_argument("ids", nargs="*")
    r.add_argument("--due", action="store_true", help="Run every stale 'auto' analysis, upstream first.")
    r.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    reg = load()
    if args.cmd == "check":
        problems = reg.check()
        for p in problems:
            print("FAIL:", p)
        print("Registry OK." if not problems else f"{len(problems)} problem(s).")
        return 1 if problems else 0

    manifest = load_manifest()
    versions = source_versions(reg, offline=args.offline)
    if adopt_versions(manifest, versions):
        save_manifest(manifest)
    reasons = status(reg, manifest, versions)

    if args.cmd == "status":
        for a in reg.order():
            why = reasons[a.id]
            mark = "ok   " if not why else ("STALE" if a.cadence == "auto" else "stale")
            last = manifest.get(a.id, {}).get("ran", "-")
            print(f"{mark} {a.id:<18} {a.cadence:<6} last run {last:<10} {'; '.join(why)}")
        return 0

    today = now()
    if args.cmd == "baseline":
        ids = args.ids or [a.id for a in reg.analyses]
        for a in reg.order(ids):
            record(manifest, a, versions, today, note="baseline: outputs committed before the registry existed")
        save_manifest(manifest)
        print(f"Recorded {len(ids)} analyses as baseline.")
        return 0

    if args.due:
        ids = [a.id for a in reg.order() if a.cadence == "auto" and reasons[a.id]]
    else:
        ids = args.ids
    if not ids:
        print("Nothing to run.")
        return 0
    failed = []
    for a in reg.order(ids):
        print(f"-> {a.id}: {a.run}" + (f"   ({'; '.join(reasons[a.id])})" if reasons[a.id] else ""))
        if args.dry_run:
            continue
        res = run(a)
        if res.returncode != 0:
            failed.append(a.id)
            print(f"   FAILED ({res.returncode}): {(res.stderr or res.stdout).strip().splitlines()[-1:]}")
            continue
        record(manifest, a, versions, today)
        save_manifest(manifest)
        print("   done")
    if failed:
        print("Failed:", ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
