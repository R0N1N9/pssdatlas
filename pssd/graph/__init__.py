"""GenesisLab: the sentence-level evidence graph (formerly the R0N1N9/genesislab repo).

The Atlas collects and tags the papers. This package reads their abstracts and
keeps only statements it can show as an exact quote from a paper whose citation
passed the shared ledger (`pssd.ledger`).
"""

from pathlib import Path

__version__ = "1.0.0"

PACKAGE_DIR = Path(__file__).resolve().parent
REPO_ROOT = PACKAGE_DIR.parents[1]
ATLAS_DIR = REPO_ROOT / "data"           # the Atlas snapshot, read in place
DATA_DIR = REPO_ROOT / "data" / "graph"  # graph.json, statements.csv
DOCS_DIR = REPO_ROOT / "docs" / "evidence"

FAMILY = [
    {"id": "rxisk", "name": "RoninRxISK", "role": "Start here: what PSSD is and how to report it",
     "url": "https://r0n1n9.github.io/roninrxisk/"},
    {"id": "atlas", "name": "PSSD Atlas", "role": "Every paper, trial and FDA signal",
     "url": "https://r0n1n9.github.io/roninrxisk/atlas/"},
    {"id": "genesislab", "name": "GenesisLab", "role": "What the papers actually say, sentence by sentence",
     "url": "https://r0n1n9.github.io/roninrxisk/genesislab/"},
    {"id": "sim", "name": "pssdsim", "role": "A what-if simulator of the hypotheses",
     "url": "https://r0n1n9.github.io/pssdsim/"},
]
