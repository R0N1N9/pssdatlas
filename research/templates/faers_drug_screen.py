"""Template: screen one drug against the PSSD endpoints in FAERS.

Declared automatically by `python -m pssd.discover`. Usage:
    python research/templates/faers_drug_screen.py --drug "vilazodone"
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _faers  # noqa: E402


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--drug", required=True)
    args = ap.parse_args(argv)
    drug = args.drug.lower()
    u = _faers.universe()
    rows = [_faers.cell(drug, terms, u) for _, terms in _faers.fp.ENDPOINTS]
    for r, (label, _) in zip(rows, _faers.fp.ENDPOINTS):
        r["endpoint"] = label
    stem = "faers_drug_" + _faers.slug(drug)
    _faers.write(stem, f"Auto-screen: {drug} against the PSSD endpoints", {"drug": drug}, rows)


if __name__ == "__main__":
    main()
