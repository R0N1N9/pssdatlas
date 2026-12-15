"""python -m pssd.discover run [--max N] | llm | list"""

from __future__ import annotations

import argparse
import json
import sys

from pssd.vocab import load as load_vocab

from . import CANDIDATES_PATH, MAX_NEW, REPO_ROOT, load_generated, openfda_fetch, run


def _papers() -> list[dict]:
    p = REPO_ROOT / "data" / "papers.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pssd.discover")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="Find new leads in FAERS and declare screening analyses for them.")
    r.add_argument("--max", type=int, default=MAX_NEW, help=f"most analyses to add (default {MAX_NEW})")
    sub.add_parser("llm", help="Optional: ask an AI model for one more screen (skipped without an API key).")
    sub.add_parser("list", help="List the generated analyses and this week's candidates.")
    args = ap.parse_args(argv)

    drugs = load_vocab().drugs
    if args.cmd == "run":
        res = run(openfda_fetch, drugs, _papers(), max_new=args.max)
        print(f"{res['candidates']} candidate(s); added {len(res['added'])} analyses:")
        for e in res["added"]:
            print(f"  + {e['id']}: {e['why']}")
        return 0
    if args.cmd == "llm":
        from . import llm
        try:
            res = llm.run(drugs, _papers())
        except Exception as e:  # never fail the weekly job over the optional step
            print(f"AI step failed, skipped: {e}")
            return 0
        if "added" in res:
            print(f"AI step ({res['model']}) added {res['added']['id']}: {res['added']['why']}")
        else:
            print("AI step:", res.get("skipped") or f"refused the proposal ({res['refused']})")
        return 0
    for e in load_generated():
        print(f"{e['id']:<40} {e.get('origin', ''):<10} {e.get('added', '')}  {e.get('why', '')}")
    if CANDIDATES_PATH.exists():
        c = json.loads(CANDIDATES_PATH.read_text())
        print(f"\n{len(c['candidates'])} candidate(s) on {c['date']}; top 10:")
        for x in c["candidates"][:10]:
            print(f"  {x['template']:<18} {x['value']:<30} {x['why']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
