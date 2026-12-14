"""Entities the sentence reader recognises, built from the shared vocabulary
(`pssd/vocab/vocab.toml`) plus the drugs and targets in the Atlas snapshot."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from pssd import vocab as shared

from .atlas import load

CLASS_OF = {
    "SSRI": "class:ssri", "SNRI": "class:snri", "Antipsychotic": "class:antipsychotic",
    "Tricyclic": "class:antidepressant", "Other antidepressant": "class:antidepressant",
}


@dataclass
class Entity:
    id: str
    type: str  # drug | class | molecule | target | outcome
    label: str
    plain: str = ""
    group: str = ""  # drug class label or hypothesis tag
    url: str = ""
    name: str = ""  # everyday name, used for targets
    patterns: list[tuple[str, str]] = field(default_factory=list)  # (regex, polarity)


def _compile(pattern: str) -> re.Pattern[str]:
    # Short all-capital symbols (AR, LH, DHT) must match case exactly.
    symbol = re.fullmatch(r"[A-Z0-9]{2,7}", pattern) is not None
    return re.compile(rf"(?<![\w-]){pattern}(?![\w])", 0 if symbol else re.IGNORECASE)


class Vocabulary:
    def __init__(self, v: shared.Vocab | None = None) -> None:
        v = v or shared.default()
        self.relations: dict[str, str] = dict(v.relations)
        self.entities: dict[str, Entity] = {}

        targets = load("targets")
        faers = load("faers")
        drug_class = {r["drug"]: r["drug_class"] for r in faers["rows"]}
        for name in sorted(set(targets["binding"]) | set(drug_class)):
            profile = targets["profiles"].get(name, {})
            known = v.drug(name) or {}
            self._add(Entity(
                id=f"drug:{name}", type="drug", label=name.capitalize(),
                group=drug_class.get(name, ""), url=profile.get("url") or "",
                patterns=[(p, "") for p in known.get("patterns") or [re.escape(name)]],
            ))
        for t in targets["targets"]:
            known = v.target(t["symbol"]) or {}
            pats = [re.escape(t["symbol"])] + known.get("patterns", [])
            self._add(Entity(
                id=f"target:{t['symbol']}", type="target", label=t["symbol"],
                plain=t.get("rationale") or t["name"], group=t.get("hypothesis") or "",
                url=t.get("url") or "", patterns=[(p, "") for p in pats],
                name=known.get("plain") or t["name"].capitalize(),
            ))
        # Reader-only entities: classes with patterns, drugs outside the Atlas grid,
        # molecules and outcomes.
        extra = [("class", c) for c in v.classes if c.get("patterns")]
        extra += [("drug", d) for d in v.drugs if not d.get("faers")]
        extra += [("molecule", m) for m in v.molecules] + [("outcome", o) for o in v.outcomes]
        for kind, e in extra:
            pats = [(p, "") for p in e.get("patterns", [])]
            pats += [(p, "good") for p in e.get("good", [])] + [(p, "bad") for p in e.get("bad", [])]
            prefix = {"class": "class", "drug": "drug", "molecule": "mol", "outcome": "out"}[kind]
            self._add(Entity(
                id=f"{prefix}:{e['id']}", type=kind, label=e["label"], plain=e.get("plain", ""),
                group=e.get("hypothesis", ""), patterns=pats,
            ))
        self._matchers = [
            (_compile(p), ent, polarity)
            for ent in self.entities.values() for p, polarity in ent.patterns
        ]

    def _add(self, ent: Entity) -> None:
        self.entities[ent.id] = ent

    def find(self, sentence: str) -> list[dict]:
        """All non-overlapping mentions in a sentence, longest match first."""
        hits = []
        for rx, ent, polarity in self._matchers:
            for m in rx.finditer(sentence):
                hits.append({"start": m.start(), "end": m.end(), "ent": ent, "polarity": polarity})
        hits.sort(key=lambda h: (-(h["end"] - h["start"]), h["start"]))
        taken: list[dict] = []
        for h in hits:
            if all(h["end"] <= t["start"] or h["start"] >= t["end"] for t in taken):
                taken.append(h)
        return sorted(taken, key=lambda h: h["start"])
