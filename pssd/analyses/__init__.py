"""Registered analyses: what each research script reads and writes, and whether it is out of date.

The registry (`registry.toml`) declares every analysis. The manifest
(`data/analyses/manifest.json`) records, for each run, a hash of every input,
the version of every live source, and a hash of every output. An analysis is
stale when an input changed, a source published a newer version, an upstream
analysis re-ran after it, or it has never run. The weekly loop re-runs stale
`auto` analyses in dependency order and reports stale `manual` ones.
"""

from __future__ import annotations

import datetime as dt
import glob
import hashlib
import json
import shlex
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
REGISTRY_PATH = Path(__file__).with_name("registry.toml")
GENERATED_PATH = Path(__file__).with_name("generated.toml")
MANIFEST_PATH = REPO_ROOT / "data" / "analyses" / "manifest.json"
OPENFDA_META = "https://api.fda.gov/drug/event.json?limit=1"


@dataclass
class Analysis:
    id: str
    title: str
    run: str
    cadence: str = "auto"
    inputs: list[str] = field(default_factory=list)
    sources: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    after: list[str] = field(default_factory=list)
    needs: list[str] = field(default_factory=list)
    # Set on analyses declared by pssd.discover (generated.toml), empty otherwise.
    template: str = ""
    param: str = ""
    origin: str = ""
    added: str = ""
    why: str = ""


@dataclass
class Registry:
    analyses: list[Analysis]
    sources: dict[str, dict]

    def get(self, aid: str) -> Analysis:
        for a in self.analyses:
            if a.id == aid:
                return a
        raise KeyError(f"no analysis '{aid}'; known: {', '.join(a.id for a in self.analyses)}")

    def upstream(self, a: Analysis) -> list[str]:
        """`after`, plus any generated analysis that writes one of this one's inputs.

        A hand-written analysis cannot name a generated one in `after`, because
        generated entries can be retired; reading its output is enough.
        """
        made = [g.id for g in self.analyses if g.origin and set(g.outputs) & set(a.inputs)]
        return a.after + [i for i in made if i not in a.after]

    def order(self, ids: list[str] | None = None) -> list[Analysis]:
        """Analyses in dependency order (upstream first)."""
        want = set(ids) if ids is not None else {a.id for a in self.analyses}
        done: list[str] = []
        visiting: set[str] = set()

        def visit(aid: str) -> None:
            if aid in done:
                return
            if aid in visiting:
                raise ValueError(f"dependency cycle at {aid}")
            visiting.add(aid)
            for up in self.upstream(self.get(aid)):
                visit(up)
            visiting.discard(aid)
            done.append(aid)

        for a in self.analyses:
            if a.id in want:
                visit(a.id)
        return [self.get(i) for i in done if i in want]

    def check(self, root: Path = REPO_ROOT) -> list[str]:
        problems = []
        ids = [a.id for a in self.analyses]
        problems += [f"duplicate id {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]
        for a in self.analyses:
            if a.cadence not in ("auto", "manual"):
                problems.append(f"{a.id}: cadence must be auto or manual")
            problems += [f"{a.id}: unknown upstream {u}" for u in a.after if u not in ids]
            problems += [f"{a.id}: unknown source {s}" for s in a.sources if s not in self.sources]
            problems += [f"{a.id}: input {p} does not exist" for p in a.inputs if not (root / p).exists()]
            parts = shlex.split(a.run)
            script = parts[1] if parts[0] == "python" and len(parts) > 1 and not parts[1].startswith("-") else None
            if script and not (root / script).exists():
                problems.append(f"{a.id}: script {script} does not exist")
            if a.cadence == "manual" and not a.needs:
                problems.append(f"{a.id}: manual analyses must say what they need")
        try:
            self.order()
        except ValueError as e:
            problems.append(str(e))
        return problems


def load(path: Path = REGISTRY_PATH, generated: Path | None = GENERATED_PATH) -> Registry:
    """The hand-written registry plus the analyses pssd.discover declared from templates."""
    raw = tomllib.loads(path.read_text(encoding="utf-8"))
    entries = list(raw.get("analysis", []))
    if generated is not None and generated.exists():
        entries += tomllib.loads(generated.read_text(encoding="utf-8")).get("analysis", [])
    return Registry([Analysis(**a) for a in entries], raw.get("source", {}))


# ---------------------------------------------------------------- fingerprints
def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def fingerprint(patterns: list[str], root: Path = REPO_ROOT) -> dict[str, str | None]:
    out: dict[str, str | None] = {}
    for pat in patterns:
        matches = sorted(glob.glob(str(root / pat))) if any(c in pat for c in "*?[") else [str(root / pat)]
        if not matches:
            out[pat] = None
        for m in matches:
            p = Path(m)
            out[str(p.relative_to(root))] = _sha(p) if p.exists() else None
    return out


def source_versions(registry: Registry, today: dt.date | None = None, offline: bool = False) -> dict[str, str | None]:
    """Current version of each live source. None means unknown (offline or unreachable)."""
    today = today or dt.date.today()
    out: dict[str, str | None] = {}
    for sid, spec in registry.sources.items():
        kind = spec.get("version", "week")
        if kind == "week":
            y, w, _ = today.isocalendar()
            out[sid] = f"{y}-W{w:02d}"
        elif kind == "month":
            out[sid] = today.strftime("%Y-%m")
        elif kind == "openfda_last_updated":
            out[sid] = None if offline else _openfda_last_updated()
        else:
            out[sid] = None
    return out


def _openfda_last_updated() -> str | None:
    from pssd.core import Client
    try:
        return Client(retries=1).get_json(OPENFDA_META)["meta"]["last_updated"]
    except Exception:  # noqa: BLE001 - unreachable source means "unknown", never a crash
        return None


# ---------------------------------------------------------------- manifest and status
def load_manifest(path: Path = MANIFEST_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_manifest(manifest: dict, path: Path = MANIFEST_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def status(registry: Registry, manifest: dict, versions: dict[str, str | None],
           root: Path = REPO_ROOT) -> dict[str, list[str]]:
    """Reasons each analysis is stale (empty list = up to date)."""
    reasons: dict[str, list[str]] = {}
    for a in registry.order():
        rec = manifest.get(a.id)
        why: list[str] = []
        if rec is None:
            why.append("never run")
        else:
            now = fingerprint(a.inputs, root)
            why += [f"input changed: {p}" for p, h in now.items() if rec.get("inputs", {}).get(p) != h]
            for s in a.sources:
                cur, old = versions.get(s), rec.get("sources", {}).get(s)
                if cur is not None and old is not None and cur != old:
                    why.append(f"new {s} data ({old} -> {cur})")
            for up in registry.upstream(a):
                if reasons.get(up) or manifest.get(up, {}).get("ran", "") > rec.get("ran", ""):
                    why.append(f"upstream {up} is newer")
        reasons[a.id] = why
    return reasons


def now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def adopt_versions(manifest: dict, versions: dict[str, str | None]) -> bool:
    """Fill in source versions that were unknown when a run was recorded (offline baseline).

    The committed outputs are taken as matching the source version first seen online,
    so a baseline does not trigger a re-run of everything; the next new version will.
    """
    changed = False
    for rec in manifest.values():
        for s, v in rec.get("sources", {}).items():
            if v is None and versions.get(s) is not None:
                rec["sources"][s] = versions[s]
                changed = True
    return changed


def record(manifest: dict, a: Analysis, versions: dict[str, str | None], ran: str,
           root: Path = REPO_ROOT, note: str = "") -> None:
    manifest[a.id] = {
        "ran": ran,
        "inputs": fingerprint(a.inputs, root),
        "sources": {s: versions.get(s) for s in a.sources},
        "outputs": fingerprint(a.outputs, root),
        **({"note": note} if note else {}),
    }


def run(a: Analysis, root: Path = REPO_ROOT) -> subprocess.CompletedProcess:
    cmd = shlex.split(a.run)
    if cmd[0] == "python":
        cmd[0] = sys.executable
    return subprocess.run(cmd, cwd=root, capture_output=True, text=True)
