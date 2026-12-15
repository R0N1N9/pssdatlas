"""What changed between two research states."""

from __future__ import annotations

HUMAN_DESIGNS = {"rct", "observational", "case_report", "case_series", "cohort", "case_control", "cross_sectional"}
ROR_SHIFT = 0.20     # relative change in a FAERS ROR worth reporting
SIM_SHIFT = 0.02     # absolute change in a simulator share worth reporting


def _added(old: dict, new: dict) -> list[str]:
    return sorted(set(new) - set(old))


def _removed(old: dict, new: dict) -> list[str]:
    return sorted(set(old) - set(new))


def diff(old: dict, new: dict) -> dict:
    """Structured changes. An empty `old` (first run) gives a baseline with no changes."""
    if not old:
        return {"baseline": True}
    d: dict = {"baseline": False}

    op, np_ = old.get("papers", {}), new.get("papers", {})
    d["papers_added"] = _added(op, np_)
    d["papers_removed"] = _removed(op, np_)

    ot, nt = old.get("trials", {}), new.get("trials", {})
    d["trials_added"] = _added(ot, nt)
    d["trials_status"] = [(i, ot[i]["status"], nt[i]["status"]) for i in sorted(set(ot) & set(nt))
                          if ot[i]["status"] != nt[i]["status"]]
    d["trials_results"] = [i for i in sorted(set(ot) & set(nt)) if nt[i]["has_results"] and not ot[i]["has_results"]]

    of, nf = old.get("faers", {}), new.get("faers", {})
    d["faers_flips"] = [(k, of[k]["signal"], nf[k]["signal"]) for k in sorted(set(of) & set(nf))
                        if of[k]["signal"] != nf[k]["signal"]]
    d["faers_shifts"] = [(k, of[k]["ror"], nf[k]["ror"]) for k in sorted(set(of) & set(nf))
                         if of[k]["ror"] and nf[k]["ror"] and abs(nf[k]["ror"] / of[k]["ror"] - 1) >= ROR_SHIFT]
    d["faers_added"] = _added(of, nf)

    oi, ni = old.get("faers_ic", {}), new.get("faers_ic", {})
    d["ic_flips"] = [(k, oi[k]["signal"], ni[k]["signal"], ni[k]["ic025"]) for k in sorted(set(oi) & set(ni))
                     if oi[k]["signal"] != ni[k]["signal"]]
    d["ic_added"] = [(k, ni[k]["signal"], ni[k]["ic025"]) for k in _added(oi, ni)]

    os_, ns = old.get("statements", {}), new.get("statements", {})
    d["statements_added"] = _added(os_, ns)
    d["statements_removed"] = _removed(os_, ns)

    ol, nl = old.get("ledger", {}), new.get("ledger", {})
    d["ledger_failures_new"] = sorted(set(nl.get("failed", [])) - set(ol.get("failed", [])))
    d["ledger_counts"] = ((ol.get("verified", 0), ol.get("papers", 0)), (nl.get("verified", 0), nl.get("papers", 0)))

    d["gaps_new"] = sorted(set(new.get("gaps", [])) - set(old.get("gaps", [])))
    d["gaps_closed"] = sorted(set(old.get("gaps", [])) - set(new.get("gaps", [])))

    osim, nsim = old.get("sim", {}), new.get("sim", {})
    sim: list[str] = []
    if osim.get("faers_rho") is not None and nsim.get("faers_rho") is not None \
            and round(osim["faers_rho"], 2) != round(nsim["faers_rho"], 2):
        sim.append(f"FAERS rank check moved from {osim['faers_rho']:+.2f} to {nsim['faers_rho']:+.2f} "
                   f"({nsim.get('faers_n')} drugs)")
    if osim.get("gain_median") != nsim.get("gain_median"):
        sim.append(f"fitted typical susceptibility moved from {osim.get('gain_median')} to {nsim.get('gain_median')}")
    for size, row in sorted(nsim.get("best_by_size", {}).items(), key=lambda kv: int(kv[0])):
        prev = osim.get("best_by_size", {}).get(size)
        if prev and abs(prev["best"] - row["best"]) >= SIM_SHIFT:
            sim.append(f"best {size}-target combination: lasting recovery {100 * prev['best']:.0f}% -> {100 * row['best']:.0f}%")
    added = sorted(set(nsim.get("drugs", [])) - set(osim.get("drugs", [])))
    if added:
        sim.append("new drugs in the simulator: " + ", ".join(added))
    d["sim"] = sim

    oau, nau = old.get("auto", {}), new.get("auto", {})
    d["auto_added"] = _added(oau, nau)
    d["auto_signals"] = [(k, s) for k in sorted(nau) for s in nau[k]["signals"]
                         if s not in oau.get(k, {}).get("signals", [])]

    oa, na = old.get("analyses", {}), new.get("analyses", {})
    d["analyses_ran"] = sorted(k for k in na if na[k]["ran"] and na[k]["ran"] != oa.get(k, {}).get("ran"))
    return d


def changed(d: dict) -> bool:
    if d.get("baseline"):
        return True
    return any(v for k, v in d.items() if k not in ("baseline", "ledger_counts"))
