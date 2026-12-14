"""The one PSSD research vocabulary (`vocab.toml`) and lookups over it.

Every module asks this package for drugs, classes, hypotheses, targets, molecules
and outcomes instead of keeping its own list.
"""

from __future__ import annotations

import tomllib
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

DEFAULT_PATH = Path(__file__).with_name("vocab.toml")


@dataclass
class Vocab:
    classes: list[dict]
    drugs: list[dict]
    hypotheses: list[dict]
    interventions: list[dict]
    targets: list[dict]
    molecules: list[dict]
    outcomes: list[dict]
    relations: dict[str, str]
    _names: dict[str, dict] = field(default_factory=dict, repr=False)

    def __post_init__(self):
        for d in self.drugs:
            for name in (d["id"], *d.get("aliases", [])):
                key = name.lower()
                if key in self._names and self._names[key] is not d:
                    raise ValueError(f"vocab: name '{name}' is used by two drugs")
                self._names[key] = d

    # ---- drugs ---------------------------------------------------------------
    def drug(self, name: str) -> dict | None:
        """The drug record for a generic or brand name (case-insensitive), or None."""
        return self._names.get(name.strip().lower())

    def drug_class(self, name: str) -> str:
        """Class label for a drug ('SSRIs', 'Antipsychotics', ...), or 'Other'."""
        d = self.drug(name)
        c = self.cls(d.get("class", "")) if d else None
        return c["label"] if c else "Other"

    def cls(self, class_id: str) -> dict | None:
        return next((c for c in self.classes if c["id"] == class_id), None)

    def members(self, class_id: str) -> list[str]:
        """Drug ids in a class, including its sub-classes (e.g. 'antidepressant' covers SSRIs)."""
        ids = {class_id} | {c["id"] for c in self.classes if c.get("parent") == class_id}
        return [d["id"] for d in self.drugs if d.get("class") in ids]

    def faers_drugs(self) -> list[dict]:
        """The Atlas FAERS / ChEMBL drug grid in the Atlas config format."""
        out = []
        for d in self.drugs:
            if not d.get("faers"):
                continue
            row = {"name": d["id"], "aliases": d.get("aliases", []), "class": d["group"]}
            if d.get("control"):
                row["control"] = True
            out.append(row)
        return out

    # ---- everything else ------------------------------------------------------
    def hypothesis(self, hid: str) -> dict | None:
        return next((h for h in self.hypotheses if h["id"] == hid), None)

    def target(self, symbol: str) -> dict | None:
        return next((t for t in self.targets if t["symbol"] == symbol), None)

    def check(self) -> list[str]:
        """Problems that would make modules disagree. Empty means consistent."""
        problems = []
        class_ids = {c["id"] for c in self.classes}
        hyp_ids = {h["id"] for h in self.hypotheses}
        for c in self.classes:
            if c.get("parent") and c["parent"] not in class_ids:
                problems.append(f"class {c['id']}: unknown parent {c['parent']}")
        for d in self.drugs:
            if d.get("class") and d["class"] not in class_ids:
                problems.append(f"drug {d['id']}: unknown class {d['class']}")
            if d.get("faers") and not d.get("group"):
                problems.append(f"drug {d['id']}: FAERS drug without a group")
            if d.get("hypothesis") and d["hypothesis"] not in hyp_ids:
                problems.append(f"drug {d['id']}: unknown hypothesis {d['hypothesis']}")
        for x in [*self.targets, *self.molecules]:
            if x.get("hypothesis") and x["hypothesis"] not in hyp_ids:
                problems.append(f"{x.get('symbol') or x.get('id')}: unknown hypothesis {x['hypothesis']}")
        for kind in ("drugs", "hypotheses", "interventions", "molecules", "outcomes"):
            ids = [x["id"] for x in getattr(self, kind)]
            problems += [f"{kind}: duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
        syms = [t["symbol"] for t in self.targets]
        problems += [f"targets: duplicate symbol {s}" for s in sorted({s for s in syms if syms.count(s) > 1})]
        return problems


def load(path: Path | None = None) -> Vocab:
    raw = tomllib.loads((path or DEFAULT_PATH).read_text(encoding="utf-8"))
    return Vocab(
        classes=raw.get("class", []),
        drugs=raw.get("drug", []),
        hypotheses=raw.get("hypothesis", []),
        interventions=raw.get("intervention", []),
        targets=raw.get("target", []),
        molecules=raw.get("molecule", []),
        outcomes=raw.get("outcome", []),
        relations=raw.get("relation", {}),
    )


@lru_cache(maxsize=1)
def default() -> Vocab:
    """The shared vocabulary, loaded once."""
    return load()
