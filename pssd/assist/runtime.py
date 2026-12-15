"""Find, start and talk to a local model app: Ollama or LM Studio.

Both serve an OpenAI-compatible chat endpoint once running, so the rest of the
helper only needs a base URL and a model name:

* Ollama     http://localhost:11434/v1   (`ollama serve`, models via `ollama pull`)
* LM Studio  http://localhost:1234/v1    (`lms server start`, models via `lms get` / `lms load`)

OLLAMA_HOST and LMSTUDIO_URL override the addresses.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path


def _ollama_url() -> str:
    host = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
    if not host.startswith("http"):
        host = "http://" + host
    return host.rstrip("/").replace("0.0.0.0", "localhost")


def _lmstudio_url() -> str:
    return os.environ.get("LMSTUDIO_URL", "http://localhost:1234").rstrip("/")


@dataclass
class Runtime:
    name: str                       # "ollama" | "lmstudio"
    label: str
    url: str                        # server root
    cli: str | None                 # path to `ollama` / `lms`, if installed
    running: bool = False
    models: list[str] = field(default_factory=list)

    @property
    def base_url(self) -> str:      # OpenAI-compatible
        return self.url + "/v1"

    @property
    def installed(self) -> bool:
        return bool(self.cli) or self.running


def _get_json(url: str, timeout: float = 3) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return json.loads(r.read().decode())
    except (urllib.error.URLError, OSError, ValueError):
        return None


def _find_lms() -> str | None:
    found = shutil.which("lms")
    if found:
        return found
    home = Path.home()
    for p in (home / ".lmstudio" / "bin" / "lms", home / ".lmstudio" / "bin" / "lms.exe",
              home / ".cache" / "lm-studio" / "bin" / "lms"):
        if p.exists():
            return str(p)
    return None


def _find_ollama() -> str | None:
    found = shutil.which("ollama")
    if found:
        return found
    for p in ("/Applications/Ollama.app/Contents/Resources/ollama", "/usr/local/bin/ollama",
              os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Ollama", "ollama.exe")):
        if p and os.path.exists(p):
            return p
    return None


def probe(name: str) -> Runtime:
    if name == "ollama":
        rt = Runtime("ollama", "Ollama", _ollama_url(), _find_ollama())
        tags = _get_json(rt.url + "/api/tags")
        if tags is not None:
            rt.running = True
            rt.models = [m.get("name", "") for m in tags.get("models", [])]
        return rt
    rt = Runtime("lmstudio", "LM Studio", _lmstudio_url(), _find_lms())
    models = _get_json(rt.url + "/v1/models")
    if models is not None:
        rt.running = True
        rt.models = [m.get("id", "") for m in models.get("data", [])]
    return rt


def probe_all() -> list[Runtime]:
    return [probe("ollama"), probe("lmstudio")]


def pick(runtimes: list[Runtime], wanted: str | None = None) -> Runtime | None:
    """The runtime to use: the one asked for, else a running one with models, else any installed one."""
    if wanted:
        return next((r for r in runtimes if r.name == wanted), None)
    for test in (lambda r: r.running and r.models, lambda r: r.running, lambda r: r.installed):
        hit = next((r for r in runtimes if test(r)), None)
        if hit:
            return hit
    return None


INSTALL_HELP = """No local model app found. Install one (both are free), open it once, then run this again:

  Ollama     https://ollama.com/download      simple, runs in the background
  LM Studio  https://lmstudio.ai/download     desktop app with a model browser

On Linux, Ollama's site gives a one-line install command."""


def _wait_until_up(rt: Runtime, seconds: float = 30) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        fresh = probe(rt.name)
        if fresh.running:
            rt.running, rt.models = True, fresh.models
            return True
        time.sleep(1)
    return False


def start_server(rt: Runtime) -> bool:
    """Start the app's server in the background if it is not running. True when it is up."""
    if rt.running:
        return True
    if not rt.cli:
        return False
    if rt.name == "ollama":
        kwargs: dict = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL, "stdin": subprocess.DEVNULL}
        if os.name == "nt":
            kwargs["creationflags"] = 0x00000008 | 0x00000200   # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        subprocess.Popen([rt.cli, "serve"], **kwargs)
    else:
        subprocess.run([rt.cli, "server", "start"], check=False)
    return _wait_until_up(rt)


def has_model(rt: Runtime, tag: str) -> bool:
    t = tag.lower()
    short = t.split("/")[-1].split(":")[0].split("@")[0].replace("-gguf", "")
    return any(t == m.lower() or short in m.lower() for m in rt.models)


def download(rt: Runtime, ollama_tag: str, lmstudio_key: str) -> bool:
    """Download a model with the app's own command (shows its progress bar). True on success."""
    if not rt.cli:
        return False
    cmd = [rt.cli, "pull", ollama_tag] if rt.name == "ollama" else [rt.cli, "get", lmstudio_key]
    print("$ " + " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=False).returncode == 0


LMS_IDENTIFIER = "pssd-assist"


def load(rt: Runtime, model: str) -> str:
    """Make sure the model is ready to answer; returns the name to send in API calls."""
    if rt.name == "ollama":
        return model                                  # Ollama loads on the first request
    if model == LMS_IDENTIFIER or model in rt.models:
        return model                                  # already loaded in LM Studio
    if rt.cli:
        repo = model.split("@")[0]
        short = repo.split("/")[-1]
        keys = [repo, short, short.lower(), short.lower().removesuffix("-gguf")]
        for key in dict.fromkeys(keys):
            ok = subprocess.run([rt.cli, "load", key, "--identifier", LMS_IDENTIFIER], check=False,
                                stdout=sys.stdout, stderr=sys.stderr).returncode == 0
            if ok:
                rt.models = probe("lmstudio").models
                return LMS_IDENTIFIER
    return model


def chat(base_url: str, model: str, messages: list[dict], api_key: str = "local", timeout: float = 600,
         max_tokens: int = 2000) -> str:
    body = {"model": model, "messages": messages, "temperature": 0.3, "max_tokens": max_tokens, "stream": False}
    req = urllib.request.Request(base_url.rstrip("/") + "/chat/completions", data=json.dumps(body).encode(),
                                 method="POST", headers={"content-type": "application/json",
                                                         "authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read().decode())
    msg = out["choices"][0]["message"]
    return msg.get("content") or msg.get("reasoning_content") or ""
