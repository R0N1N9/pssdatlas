"""python -m pssd.assist [setup | check | models | start | review | ask | propose | claude]

Run with no command for the guided setup. See LOCAL_AI.md.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

from . import catalogue, handoff, hardware, review, runtime

STATE = review.REPO_ROOT / ".pssd-assist.json"


def _load_state() -> dict:
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _save_state(**kw) -> None:
    s = _load_state()
    s.update(kw)
    STATE.write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")


def _confirm(question: str, yes: bool) -> bool:
    if yes:
        return True
    if not sys.stdin.isatty():
        print(f"{question} [skipped: no terminal; pass --yes to allow]")
        return False
    return input(f"{question} [y/N] ").strip().lower() in ("y", "yes")


def _h(title: str) -> None:
    print(f"\n== {title} ==")


# ---- check / models ------------------------------------------------------------------------------

def cmd_check(args) -> int:
    hw = hardware.detect()
    _h("This computer")
    print(hw.summary())
    print(f"Budget: {catalogue.budget(hw).label}")
    _h("Local model apps")
    for rt in runtime.probe_all():
        state = "running" if rt.running else ("installed, not running" if rt.cli else "not installed")
        print(f"{rt.label:<10} {state}" + (f" ({rt.url})" if rt.running else ""))
        for m in rt.models[:15]:
            print(f"           - {m}")
    if os.environ.get("ANTHROPIC_API_KEY"):
        print("Claude     ANTHROPIC_API_KEY is set (use --claude on review/ask/propose)")
    if args.json:
        print(json.dumps(hw.as_dict(), indent=1))
    return 0


def _catalogue(args) -> list[catalogue.Model]:
    if getattr(args, "refresh", False):
        try:
            date, models = catalogue.refresh()
            print(f"Model list refreshed from Hugging Face ({len(models)} chat models, {date}).")
            return models
        except Exception as e:
            print(f"Could not refresh the model list ({e}); using the saved one.")
            date, models, src = catalogue.load(online=False)
    else:
        date, models, src = catalogue.load()
    print(f"Model list: {src}, {date}, {len(models)} chat models.")
    return models


def cmd_models(args) -> int:
    hw = hardware.detect()
    models = _catalogue(args)
    b = catalogue.budget(hw)
    print(f"Budget: {b.label}\n")
    picks = catalogue.recommend(hw, models, prefer=args.prefer, top=args.top)
    if not picks:
        print("Nothing in the list fits comfortably. Try a 1-2B model by name, or use Claude (--claude).")
        return 1
    print(f"{'':2}{'model':<42}{'size':>8}{'runs on':>9}  updated     downloads")
    for i, (m, where) in enumerate(picks):
        star = "* " if i == 0 else "  "
        print(f"{star}{m.name:<42}{m.size_gb:>6.1f}GB{where:>9}  {m.updated}  {m.downloads:>10,}")
    best = picks[0][0]
    print(f"\nRecommended: {best.name} ({best.repo})")
    print(f"  Ollama:    ollama pull {best.ollama_tag}")
    print(f"  LM Studio: lms get {best.lmstudio_key}")
    if args.all:
        print("\nEverything in the list (fit for this computer):")
        for m in models:
            print(f"  {m.name:<42}{m.size_gb:>6.1f}GB  {catalogue.fit(m, b) or '-'}")
    return 0


# ---- start ---------------------------------------------------------------------------------------

def ensure_running(wanted_runtime: str | None, wanted_model: str | None, yes: bool, prefer: str = "",
                   refresh: bool = False) -> dict | None:
    """Start a local app and a model. Returns the backend dict, or None if that is not possible."""
    state = _load_state()
    rts = runtime.probe_all()
    rt = runtime.pick(rts, wanted_runtime or state.get("runtime"))
    if rt is None or not rt.installed:
        print(runtime.INSTALL_HELP)
        return None
    if not rt.running:
        print(f"Starting {rt.label}...")
        if not runtime.start_server(rt):
            print(f"Could not start {rt.label}. Open the app once (LM Studio: enable the local server), then retry.")
            return None
    print(f"{rt.label} is running at {rt.url}.")

    model = wanted_model or (state.get("model") if state.get("runtime") == rt.name else None)
    if model and (runtime.has_model(rt, model) or model == runtime.LMS_IDENTIFIER):
        pass
    elif model and not wanted_model:
        model = None                                   # saved model was removed; choose again
    if not model and rt.models and not refresh:
        chat_models = [m for m in rt.models if "embed" not in m.lower()]
        if chat_models:
            model = chat_models[0]
            print(f"Using the model you already have: {model} (choose another with --model).")
    if not model or not runtime.has_model(rt, model):
        hw = hardware.detect()
        date, models, src = catalogue.load()
        if refresh:
            try:
                date, models = catalogue.refresh()
                src = "refreshed"
            except Exception as e:
                print(f"Could not refresh the model list ({e}); using {src}.")
        picks = [m for m, _ in catalogue.recommend(hw, models, prefer=prefer, top=3)]
        if wanted_model:
            picks = [m for m in models if wanted_model.lower() in (m.name.lower(), m.repo.lower())] or picks
        if not picks:
            print("No model in the list fits this computer comfortably.")
            return None
        for m in picks:
            print(f"Suggested model for this computer: {m.name}, about {m.size_gb:.1f} GB to download "
                  f"(list: {src}, {date}).")
            if not _confirm("Download it now?", yes):
                print(f"Skipped. Later: ollama pull {m.ollama_tag}   or   lms get {m.lmstudio_key}")
                return None
            if runtime.download(rt, m.ollama_tag, m.lmstudio_key):
                model = m.ollama_tag if rt.name == "ollama" else m.repo
                break
            print(f"{rt.label} could not download {m.name}; trying the next suggestion.")
        else:
            return None
    model = runtime.load(rt, model)
    _save_state(runtime=rt.name, model=model, base_url=rt.base_url)
    print(f"Ready: {model} on {rt.label}.")
    return {"kind": "local", "runtime": rt.name, "base_url": rt.base_url, "model": model}


def cmd_start(args) -> int:
    return 0 if ensure_running(args.runtime, args.model, args.yes, args.prefer, args.refresh) else 1


def backend_for(args) -> dict | None:
    if getattr(args, "claude", False):
        if not os.environ.get("ANTHROPIC_API_KEY"):
            print("Set ANTHROPIC_API_KEY first (https://console.anthropic.com/settings/keys).")
            return None
        return {"kind": "claude"}
    be = ensure_running(getattr(args, "runtime", None), getattr(args, "model", None), getattr(args, "yes", False))
    if be is None and os.environ.get("ANTHROPIC_API_KEY"):
        print("No local model available; using Claude through ANTHROPIC_API_KEY instead.")
        return {"kind": "claude"}
    return be


# ---- review / ask / propose / claude -------------------------------------------------------------

def cmd_review(args) -> int:
    be = backend_for(args)
    if not be:
        return 1
    print("\nReviewing reports/latest.md (a local model can take a few minutes)...\n")
    try:
        note, path = review.review(be)
    except Exception as e:
        print(f"The model call failed: {e}")
        return 1
    print(note)
    if path:
        print(f"Saved to {path.relative_to(review.REPO_ROOT).as_posix()}")
    return 0


def cmd_ask(args) -> int:
    be = backend_for(args)
    if not be:
        return 1
    try:
        print("\n" + review.question(" ".join(args.question), be))
    except Exception as e:
        print(f"The model call failed: {e}")
        return 1
    return 0


def cmd_propose(args) -> int:
    """Run the weekly loop's AI proposal step (pssd.discover llm) with this backend."""
    be = backend_for(args)
    if not be:
        return 1
    env = dict(os.environ)
    if be["kind"] == "local":
        env.pop("ANTHROPIC_API_KEY", None)
        env.update(LLM_API_KEY="local", LLM_BASE_URL=be["base_url"], LLM_MODEL=be["model"])
    print("Asking the model for one new screening analysis (checked against the templates and papers)...")
    return subprocess.run([sys.executable, "-m", "pssd.discover", "llm"], env=env, cwd=review.REPO_ROOT).returncode


def cmd_claude(args) -> int:
    text = handoff.build(task=args.task)
    out = review.OUT_DIR / "claude-prompt.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    if args.open:
        if not handoff.claude_code_available():
            print("Claude Code is not installed: https://claude.com/claude-code")
            return 1
        return subprocess.run(["claude", text], cwd=review.REPO_ROOT).returncode
    print(text)
    print("-" * 72)
    print(f"Saved to {out.relative_to(review.REPO_ROOT).as_posix()}"
          + (" and copied to the clipboard." if args.copy and handoff.copy_to_clipboard(text) else "."))
    print(handoff.how_to())
    return 0


def cmd_setup(args) -> int:
    cmd_check(argparse.Namespace(json=False))
    _h("Model")
    be = ensure_running(args.runtime, args.model, args.yes, args.prefer, args.refresh)
    if be is None:
        if os.environ.get("ANTHROPIC_API_KEY"):
            be = {"kind": "claude"}
            print("Using Claude through ANTHROPIC_API_KEY for the review.")
        else:
            print("\nYou can still hand the work to Claude: python -m pssd.assist claude")
            return 1
    _h("Review of this week's report")
    try:
        note, path = review.review(be)
        print(note)
        if path:
            print(f"Saved to {path.relative_to(review.REPO_ROOT).as_posix()}")
    except Exception as e:
        print(f"The review failed: {e}")
    _h("Next")
    print("  python -m pssd.assist ask \"...\"      ask about the report or agenda")
    print("  python -m pssd.assist propose        let the model declare one new screen (checked by rules)")
    print("  python -m pssd.assist claude --copy  prompt for Claude to make deeper edits")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="python -m pssd.assist",
                                 description="Local AI helper: pick and start a local model, review the weekly "
                                             "report, and hand work to Claude.")
    sub = ap.add_subparsers(dest="cmd")

    def model_opts(p, start=True):
        p.add_argument("--runtime", choices=["ollama", "lmstudio"], help="which local app to use")
        p.add_argument("--model", help="model to use (an installed name, or a name from `models`)")
        p.add_argument("--yes", "-y", action="store_true", help="download the suggested model without asking")
        if start:
            p.add_argument("--prefer", choices=["", "medical"], default="", help="favour medical models")
            p.add_argument("--refresh", action="store_true", help="refresh the model list first")

    model_opts(sub.add_parser("setup", help="guided: check, start a model, review the report (default)"))
    c = sub.add_parser("check", help="show hardware, local apps and installed models")
    c.add_argument("--json", action="store_true")
    m = sub.add_parser("models", help="recommend models that fit this computer")
    m.add_argument("--refresh", action="store_true", help="fetch the latest list from Hugging Face")
    m.add_argument("--prefer", choices=["", "medical"], default="")
    m.add_argument("--top", type=int, default=5)
    m.add_argument("--all", action="store_true", help="also list every model with its fit")
    model_opts(sub.add_parser("start", help="start Ollama or LM Studio with a suitable model"))
    for name, hlp in (("review", "review reports/latest.md and suggest next analyses"),
                      ("propose", "let the model declare one new screen via pssd.discover (rule-checked)")):
        p = sub.add_parser(name, help=hlp)
        model_opts(p, start=False)
        p.add_argument("--claude", action="store_true", help="use Claude (ANTHROPIC_API_KEY) instead")
    a = sub.add_parser("ask", help="ask a question about the report and agenda")
    model_opts(a, start=False)
    a.add_argument("--claude", action="store_true")
    a.add_argument("question", nargs="+")
    cl = sub.add_parser("claude", help="print a ready-to-paste prompt for Claude")
    cl.add_argument("--task", help="what Claude should do (default: the top agenda item)")
    cl.add_argument("--copy", action="store_true", help="also copy it to the clipboard")
    cl.add_argument("--open", action="store_true", help="start Claude Code here with the prompt")

    args = ap.parse_args(argv)
    if args.cmd is None:
        args = ap.parse_args(["setup", *(argv or [])])
    return {"setup": cmd_setup, "check": cmd_check, "models": cmd_models, "start": cmd_start,
            "review": cmd_review, "ask": cmd_ask, "propose": cmd_propose, "claude": cmd_claude}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
