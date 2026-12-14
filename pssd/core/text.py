"""Text checks behind every citation claim: does the paper we hold match the registry, and is a quote in it?

These were written three times (GenesisLab's audit, the pssdsim evidence page and the
Atlas proposal checker). This is now the one copy.
"""

from __future__ import annotations

import difflib
import hashlib
import re


def squash(text: str | None) -> str:
    """Lower-case letters and digits only, so markup and spacing cannot hide a mismatch."""
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def abstract_key(abstract: str | None) -> str:
    return hashlib.sha256(squash(abstract).encode("utf-8")).hexdigest()[:20]


def title_overlap(a: str, b: str) -> float:
    ta = set(re.findall(r"[a-z0-9]{3,}", a.lower()))
    tb = set(re.findall(r"[a-z0-9]{3,}", b.lower()))
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / max(len(ta), len(tb))


def same_text(ours: str, registry: str) -> bool:
    a, r = squash(ours), squash(registry)
    if not a or not r:
        return False
    if a == r or a in r or r in a:
        return True
    return difflib.SequenceMatcher(None, a, r, autojunk=False).ratio() >= 0.97


def judge(paper: dict, record: dict | None) -> str:
    """verified = title and abstract match; title_only = real paper, text not confirmed."""
    if record is None:
        return "not_found"
    if title_overlap(paper["title"], record["title"]) < 0.8:
        return "title_mismatch"
    if same_text(paper.get("abstract") or "", record["abstract"]):
        return "verified"
    return "title_only"


def quote_in(quote: str, source: str) -> bool:
    """True if `quote` appears word for word in `source`, ignoring case, spacing and markup."""
    q = squash(quote)
    return bool(q) and q in squash(re.sub(r"<[^>]+>", " ", source or ""))


def sentences(text: str) -> list[str]:
    clean = " ".join(re.sub(r"<[^>]+>", " ", text or "").split())
    return [s for s in re.split(r"(?<=[.!?])\s+", clean) if s]
