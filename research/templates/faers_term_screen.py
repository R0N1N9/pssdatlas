"""Template: screen one MedDRA reaction term across the focus drugs in FAERS.

Declared automatically by `python -m pssd.discover`. Usage:
    python research/templates/faers_term_screen.py --term "PENILE SIZE REDUCED"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _faers  # noqa: E402


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--term", required=True)
    args = ap.parse_args(argv)
    term = args.term.upper()
    u = _faers.universe()
    rows = [_faers.cell(drug, [term], u) for drug, _ in _faers.fp.DRUGS]
    stem = "faers_term_" + _faers.slug(term)
    _faers.write(stem, f"Auto-screen: '{term.lower()}' across the focus drugs", {"term": term}, rows)


if __name__ == "__main__":
    main()
