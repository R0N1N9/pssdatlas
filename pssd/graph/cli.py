"""Command line: python -m pssd.graph <command>."""

from __future__ import annotations

import argparse
import sys

from . import __version__


def _update(args) -> None:
    from pssd import ledger

    from . import graph, site
    from .atlas import load
    if not args.offline:
        print("Citation ledger:", ledger.audit(load("papers"), recheck=args.recheck))
    g = graph.build()
    L = g["ledger"]
    print(f"Graph: {L['statements']} sentences from {L['papers_quoted']} papers, "
          f"{len(g['nodes'])} things, {len(g['edges'])} links.")
    print("Page:", "rewritten" if site.render() else "unchanged")


def _ask(args) -> None:
    from .graph import load_graph
    from .query import describe, search
    g = load_graph()
    hits = search(g, " ".join(args.name))
    if not hits:
        sys.exit("Nothing in the graph matches that. Try a drug name such as sertraline.")
    print(describe(g, hits[0]["id"], limit=args.limit))


def _check(_args) -> None:
    from .check import run
    problems = run()
    for p in problems:
        print("FAIL:", p)
    if problems:
        sys.exit(1)
    print("All integrity checks passed.")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m pssd.graph", description="Sentence-level evidence graph for PSSD research.")
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    up = sub.add_parser("update", help="Audit new citations against PubMed, rebuild graph and page.")
    up.add_argument("--offline", action="store_true", help="Rebuild from the stored data and ledger, no network.")
    up.add_argument("--recheck", action="store_true", help="Re-audit every citation, not only new ones.")
    up.set_defaults(func=_update)

    ask = sub.add_parser("ask", help="Print what the graph holds about a drug, symptom or receptor.")
    ask.add_argument("name", nargs="+")
    ask.add_argument("--limit", type=int, default=8)
    ask.set_defaults(func=_ask)

    sub.add_parser("check", help="Verify the stored graph against the audit and snapshot.").set_defaults(func=_check)
    sub.add_parser("mcp", help="Serve the graph to an AI assistant over MCP (stdio).").set_defaults(
        func=lambda _a: __import__("pssd.graph.mcp_server", fromlist=["serve"]).serve())

    args = parser.parse_args(argv)
    args.func(args)
