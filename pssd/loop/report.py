"""Write the weekly report as Markdown."""

from __future__ import annotations

from collections import Counter

from .agenda import ranked

DISCLAIMER = ("_Not medical advice. This report describes what changed in a research data set. "
              "A signal or a model result is a reason to look closer, not evidence that a drug causes or treats anything._")


def _counts(items, key) -> str:
    c = Counter(x for i in items for x in (key(i) if isinstance(key(i), list) else [key(i)]) if x)
    return ", ".join(f"{k} {v}" for k, v in c.most_common(6)) or "none"


def headline(d: dict, state: dict, agenda_change: dict) -> str:
    if d.get("baseline"):
        return "Baseline: the loop starts tracking from this snapshot."
    parts = []
    if d["papers_added"]:
        parts.append(f"{len(d['papers_added'])} new paper{'s' * (len(d['papers_added']) != 1)}")
    if d["trials_added"] or d["trials_status"] or d["trials_results"]:
        parts.append(f"{len(d['trials_added']) + len(d['trials_status']) + len(d['trials_results'])} trial updates")
    flips = len(d["ic_flips"]) + len(d["faers_flips"])
    if flips:
        parts.append(f"{flips} drug-safety signal change{'s' * (flips != 1)}")
    if d["statements_added"]:
        parts.append(f"{len(d['statements_added'])} newly quoted sentences")
    if d["sim"]:
        parts.append("simulator results moved")
    if agenda_change["opened"]:
        parts.append(f"{len(agenda_change['opened'])} new agenda items")
    return ("; ".join(parts) + ".") if parts else "No changes this week."


def render(week: str, d: dict, state: dict, agenda: dict, agenda_change: dict) -> str:
    w: list[str] = []
    a = w.append
    a(f"# Weekly research report, {week}")
    a("")
    a(f"**{headline(d, state, agenda_change)}**")
    a("")
    led = state.get("ledger", {})
    sim = state.get("sim", {})
    a(f"Tracking {len(state.get('papers', {}))} papers, {len(state.get('trials', {}))} trials, "
      f"{len(state.get('faers', {}))} drugs in the FAERS grid, {len(state.get('statements', {}))} quoted sentences "
      f"({led.get('verified', 0)} of {led.get('papers', 0)} abstracts matched to PubMed). "
      f"Atlas data of {state.get('meta', {}).get('atlas_generated', '?')}.")
    a("")

    if d.get("baseline"):
        a("This is the first run, so there is nothing to compare against yet. Next week's report lists what changed.")
        a("")
    else:
        papers, trials = state["papers"], state["trials"]
        a("## What changed")
        a("")
        a("### Literature")
        if d["papers_added"]:
            new = [papers[i] for i in d["papers_added"]]
            a(f"{len(new)} new: by scope {_counts(new, lambda p: p['scope'])}; by design {_counts(new, lambda p: p['design'])}; "
              f"by hypothesis {_counts(new, lambda p: p['hypotheses'])}.")
            a("")
            for i in d["papers_added"][:15]:
                p = papers[i]
                a(f"- [{p['title']}]({p['url']}) ({p['scope']}, {p['design'].replace('_', ' ')}, {p['year']})")
            if len(new) > 15:
                a(f"- and {len(new) - 15} more")
        else:
            a("No new papers or preprints.")
        if d["papers_removed"]:
            a(f"\n{len(d['papers_removed'])} records dropped out of the searches: {', '.join(d['papers_removed'][:10])}.")
        a("")
        a("### Trials")
        lines = [f"- New: [{trials[t]['title']}]({trials[t]['url']}) ({trials[t]['status'].lower()})" for t in d["trials_added"]]
        lines += [f"- {t}: {b.lower()} -> {n.lower()} ({trials[t]['title']})" for t, b, n in d["trials_status"]]
        lines += [f"- {t}: results posted ({trials[t]['title']})" for t in d["trials_results"]]
        w.extend(lines or ["No trial changes."])
        a("")
        a("### Drug-safety signals (FAERS)")
        lines = [f"- {k.split('|')[0].capitalize()}, {k.split('|')[1].lower()}: Bayesian signal "
                 f"{'appeared' if n else 'disappeared'} (IC025 {ic})" for k, _, n, ic in d["ic_flips"]]
        lines += [f"- {k.capitalize()}: ROR signal {'appeared' if n else 'disappeared'}" for k, _, n in d["faers_flips"]]
        lines += [f"- {k.capitalize()}: ROR {o:.2f} -> {n:.2f}" for k, o, n in d["faers_shifts"]]
        lines += [f"- New in the grid: {k}" for k in d["faers_added"]]
        w.extend(lines or ["No signal changes. (FAERS data refreshes quarterly.)"])
        a("")
        a("### Quoted evidence")
        if d["statements_added"] or d["statements_removed"]:
            for sid in d["statements_added"][:10]:
                s = state["statements"][sid]
                a(f"- {s['subject']} {s['relation'].replace('_', ' ')} {s['object']}: \"{s['quote'][:220]}\" ({s['paper']})")
            if d["statements_removed"]:
                a(f"- {len(d['statements_removed'])} sentences no longer quoted (their paper or abstract changed).")
        else:
            a("No new quoted sentences.")
        if d["ledger_failures_new"]:
            a(f"\n**Citation check failures:** {', '.join(d['ledger_failures_new'])}.")
        if d["gaps_closed"]:
            a(f"\nGaps closed: {len(d['gaps_closed'])}. New gaps: {len(d['gaps_new'])}.")
        a("")
        a("### Simulator")
        w.extend([f"- {s}" for s in d["sim"]] or ["No change in the simulator's headline results."])
        a("")
        a("### Self-generated analyses")
        auto = state.get("auto", {})
        lines = [f"- New ({auto[k]['origin']}): {auto[k]['title']}. Why: {auto[k]['why']}." for k in d.get("auto_added", [])]
        lines += [f"- Signal in {k}: {s.split('|')[0]} / {s.split('|')[1].lower()} (unreviewed; see `{auto[k]['report']}`)"
                  for k, s in d.get("auto_signals", [])]
        w.extend(lines or ["None added this week."])
        a("")
        if d["analyses_ran"]:
            a("### Analyses re-run")
            a(", ".join(d["analyses_ran"]))
            a("")

    a("## Where things stand")
    a("")
    if sim.get("faers_rho") is not None:
        a(f"- Simulator vs FAERS: rank correlation {sim['faers_rho']:+.2f} over {sim.get('faers_n')} drugs "
          f"(it {'passes' if sim['faers_rho'] >= 0.3 else 'fails'} the check). Best 2-target combination: lasting recovery in "
          f"{100 * sim.get('best_by_size', {}).get('2', {}).get('best', 0):.0f}% of model cases.")
    signals = sorted({k.split('|')[0] for k, v in state.get("faers_ic", {}).items() if v["signal"] and "NUMBNESS" in k})
    if signals:
        a(f"- Bayesian genital-numbness signals (IC025 > 0): {', '.join(signals)}.")
    auto = state.get("auto", {})
    if auto:
        flagged = sorted({s.split("|")[0] for v in auto.values() for s in v["signals"]})
        a(f"- Self-generated screens: {len(auto)} (auto-generated, unreviewed); drugs with a signal in one: "
          f"{', '.join(flagged) or 'none'}.")
    stale = [k for k, v in state.get("analyses", {}).items() if v["stale"]]
    a(f"- Analyses out of date: {', '.join(stale) if stale else 'none'}.")
    a("")

    a("## Agenda")
    a("")
    items = ranked(agenda)
    if not items:
        a("Nothing open.")
    for i in items[:12]:
        new = " **(new)**" if i["id"] in agenda_change["opened"] else ""
        a(f"- [{i['priority']}] {i['title']}{new}  \n  {i['why']}  \n  `{i['id']}`")
    if len(items) > 12:
        a(f"- and {len(items) - 12} more in `data/loop/agenda.json`")
    if agenda_change["closed"]:
        a(f"\nClosed this run: {', '.join(agenda_change['closed'])}.")
    a("")
    a(DISCLAIMER)
    return "\n".join(w) + "\n"
