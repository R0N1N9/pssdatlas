"""The list of local models to choose from, and the pick for this computer.

`refresh()` asks the Hugging Face API for the most-downloaded GGUF chat models
from the main community uploaders (the same files Ollama and LM Studio
download), and caches the list in the user's cache folder. When there is no
network, the snapshot shipped in catalogue.json is used, so a recommendation
always works offline.

Sizes are for the Q4_K_M quantisation, the usual default for both apps:
about 0.62 bytes per parameter, which matches the real files to within ~5%.
"""

from __future__ import annotations

import datetime as dt
import json
import math
import os
import re
import urllib.request
from dataclasses import dataclass
from pathlib import Path

from .hardware import Hardware

HERE = Path(__file__).resolve().parent
SNAPSHOT = HERE / "catalogue.json"
UPLOADERS = ("lmstudio-community", "unsloth", "ggml-org")   # first wins when names clash
HF_API = "https://huggingface.co/api/models"
QUANT = "Q4_K_M"
BYTES_PER_PARAM_Q4 = 0.62
CHAT_PIPELINES = {"", "text-generation", "image-text-to-text", "any-to-any"}
NOT_CHAT = re.compile(r"coder|ocr|asr|rerank|embed|tts|voxtral|smolvlm|research|moved|drama|image-|-image|"
                      r"flux|ltx|whisper|guard", re.I)


def cache_path() -> Path:
    base = os.environ.get("XDG_CACHE_HOME") or (
        os.path.join(os.environ.get("LOCALAPPDATA", ""), "pssd") if os.name == "nt" and os.environ.get("LOCALAPPDATA")
        else os.path.join(os.path.expanduser("~"), ".cache"))
    return Path(base) / "pssd-assist" / "catalogue.json"


@dataclass
class Model:
    repo: str            # Hugging Face repo, e.g. lmstudio-community/Qwen3.5-9B-GGUF
    name: str            # short name, e.g. Qwen3.5-9B
    params_b: float      # total parameters, billions
    active_b: float      # parameters used per token (= params_b for dense models)
    arch: str
    context: int
    downloads: int
    updated: str         # YYYY-MM-DD

    @property
    def moe(self) -> bool:
        return self.active_b < self.params_b * 0.6

    @property
    def size_gb(self) -> float:
        return self.params_b * BYTES_PER_PARAM_Q4

    @property
    def ollama_tag(self) -> str:
        return f"hf.co/{self.repo}:{QUANT}"

    @property
    def lmstudio_key(self) -> str:
        return f"{self.repo}@{QUANT.lower()}"

    @property
    def medical(self) -> bool:
        return bool(re.search(r"med|clinic|bio", self.name, re.I))

    def as_dict(self) -> dict:
        return {k: getattr(self, k) for k in ("repo", "name", "params_b", "active_b", "arch", "context",
                                              "downloads", "updated")}


def _active_from_name(name: str, total_b: float, arch: str = "") -> float:
    m = re.search(r"[-_]A(\d+(?:\.\d+)?)B\b", name)
    if m:
        return float(m.group(1))
    m = re.search(r"[-_]E(\d+(?:\.\d+)?)B\b", name)          # Gemma "effective" sizes (E2B, E4B)
    if m:
        return min(total_b, float(m.group(1)))
    if "moe" in arch or arch == "gpt-oss":                  # mixture-of-experts without the size in its name
        return round(max(3.0, total_b * 0.1), 1)
    return total_b


def normalise(raw: list[dict]) -> list[Model]:
    """Turn Hugging Face API rows into Model entries: chat models only, one per name."""
    by_name: dict[str, Model] = {}
    order = {u: i for i, u in enumerate(UPLOADERS)}
    for r in raw:
        repo = r.get("id", "")
        gguf = r.get("gguf") or {}
        total = gguf.get("total") or 0
        if "/" not in repo or not total or not gguf.get("architecture"):
            continue
        if (r.get("pipeline_tag") or "") not in CHAT_PIPELINES or NOT_CHAT.search(repo):
            continue
        name = re.sub(r"-GGUF$", "", repo.split("/", 1)[1], flags=re.I)
        params = round(total / 1e9, 1)
        m = Model(repo=repo, name=name, params_b=params, active_b=_active_from_name(name, params, gguf["architecture"]),
                  arch=gguf["architecture"], context=int(gguf.get("context_length") or 0),
                  downloads=int(r.get("downloads") or 0), updated=(r.get("lastModified") or "")[:10])
        key = name.lower()
        old = by_name.get(key)
        if old is None:
            by_name[key] = m
        else:
            keep = old if order.get(old.repo.split("/")[0], 9) <= order.get(repo.split("/")[0], 9) else m
            keep.downloads = max(old.downloads, m.downloads)
            by_name[key] = keep
    return sorted(by_name.values(), key=lambda m: -m.downloads)


def fetch_hf(limit: int = 60, timeout: float = 20) -> list[dict]:
    rows: list[dict] = []
    for author in UPLOADERS:
        q = (f"{HF_API}?author={author}&filter=gguf&sort=downloads&direction=-1&limit={limit}"
             "&expand[]=gguf&expand[]=downloads&expand[]=lastModified&expand[]=pipeline_tag")
        req = urllib.request.Request(q, headers={"user-agent": "pssd-assist"})
        with urllib.request.urlopen(req, timeout=timeout) as r:
            for row in json.loads(r.read().decode()):
                g = row.get("gguf") or {}
                row["gguf"] = {k: g.get(k) for k in ("total", "architecture", "context_length")}
                rows.append(row)
    return rows


def _save(path: Path, models: list[Model], source: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"fetched": dt.date.today().isoformat(), "source": source,
                                "models": [m.as_dict() for m in models]}, indent=1) + "\n", encoding="utf-8")


def _load(path: Path) -> tuple[str, list[Model]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("fetched", "?"), [Model(**m) for m in data["models"]]


def refresh(fetch=None) -> tuple[str, list[Model]]:
    """Fetch the current list and cache it. Raises on network errors."""
    models = normalise((fetch or fetch_hf)())
    if not models:
        raise RuntimeError("Hugging Face returned no usable models")
    _save(cache_path(), models, "huggingface.co")
    return dt.date.today().isoformat(), models


def load(max_age_days: int = 7, fetch=None, online: bool = True) -> tuple[str, list[Model], str]:
    """(date, models, where from): fresh cache, else a refresh, else the stale cache or the shipped snapshot."""
    cp = cache_path()
    if cp.exists():
        date, models = _load(cp)
        try:
            age = (dt.date.today() - dt.date.fromisoformat(date)).days
        except ValueError:
            age = 999
        if age <= max_age_days or not online:
            return date, models, "cache"
    if online:
        try:
            date, models = refresh(fetch)
            return date, models, "refreshed"
        except Exception:
            pass
    if cp.exists():
        date, models = _load(cp)
        return date, models, "cache (could not refresh)"
    date, models = _load(SNAPSHOT)
    return date, models, "built-in snapshot (could not refresh)"


# ---- Recommendation ------------------------------------------------------------------------------

@dataclass
class Budget:
    gpu_gb: float        # model memory that fits on the GPU (or Apple unified memory)
    ram_gb: float        # model memory the CPU side can hold
    label: str


def budget(hw: Hardware) -> Budget:
    g = hw.best_gpu
    ram_free = max(0.0, hw.ram_gb * 0.6 - 2)          # leave room for the OS and the browser
    if g and g.unified:
        return Budget(gpu_gb=max(0.0, g.vram_gb * 0.65 - 2), ram_gb=0.0,
                      label=f"Apple unified memory, about {max(0, g.vram_gb * 0.65 - 2):.0f} GB usable for a model")
    if g and g.vendor in ("nvidia", "amd") and g.vram_gb >= 3:
        return Budget(gpu_gb=max(0.0, g.vram_gb * 0.9 - 1), ram_gb=ram_free,
                      label=f"{g.name}, about {g.vram_gb * 0.9 - 1:.0f} GB VRAM plus {ram_free:.0f} GB RAM")
    return Budget(gpu_gb=0.0, ram_gb=ram_free, label=f"CPU only, about {ram_free:.0f} GB RAM usable for a model")


def fit(m: Model, b: Budget) -> str | None:
    """'gpu', 'split' (GPU + RAM, MoE only), 'cpu', or None if it won't run well."""
    need = m.size_gb * 1.15 + 0.5                      # context cache and runtime overhead
    if need <= b.gpu_gb:
        return "gpu"
    if b.gpu_gb > 0 and m.moe and m.active_b <= 12 and need <= b.gpu_gb + b.ram_gb:
        return "split"
    if m.active_b <= 9 and need <= b.ram_gb:
        return "cpu"
    return None


FIT_WEIGHT = {"gpu": 1.0, "split": 0.8, "cpu": 0.7}


def score(m: Model, where: str, today: dt.date | None = None, prefer: str = "") -> float:
    """Bigger is better, newer is better; MoE counts between its active and total size."""
    today = today or dt.date.today()
    effective = math.sqrt(m.params_b * m.active_b) if m.moe else m.params_b
    try:
        age_months = (today - dt.date.fromisoformat(m.updated)).days / 30
    except ValueError:
        age_months = 24
    recency = max(0.5, 1 - max(0.0, age_months - 6) / 24)   # full marks for six months, then fades
    s = math.log1p(effective) * recency * FIT_WEIGHT[where] + 0.12 * math.log10(1 + m.downloads)
    if m.repo.startswith("lmstudio-community/"):     # curated by LM Studio's staff: well-known, well-supported
        s *= 1.1
    if prefer == "medical" and m.medical:
        s *= 1.5
    return s


def recommend(hw: Hardware, models: list[Model], prefer: str = "", top: int = 3,
              today: dt.date | None = None) -> list[tuple[Model, str]]:
    b = budget(hw)
    ranked = []
    for m in models:
        where = fit(m, b)
        if where:
            ranked.append((score(m, where, today, prefer), m, where))
    ranked.sort(key=lambda t: -t[0])
    return [(m, w) for _, m, w in ranked[:top]]
