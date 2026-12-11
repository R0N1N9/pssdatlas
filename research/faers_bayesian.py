"""Bayesian shrinkage (BCPNN information component) for the FAERS genital-numbness analysis.

Reads the 2x2 counts already computed by `faers_publication.py` (no new API calls)
from `faers_publication.json` and adds the information component (IC) with its
95% credibility interval, using the closed-form shrinkage of Noren et al.
(Stat Methods Med Res 2013;22:57-69):

    E    = (a + b) * (a + c) / N          expected count under independence
    IC   = log2((a + 0.5) / (E + 0.5))
    IC025, IC975 = log2(Gamma quantile(0.025 / 0.975; shape a + 0.5, rate E + 0.5))

A signal is IC025 > 0. The +0.5 shrinkage pulls estimates from small counts
toward zero, which matters here because most cells have a < 25.

Pure Python, no dependencies. Usage: python research/faers_bayesian.py
"""

from __future__ import annotations

import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _lower_reg_gamma(s: float, x: float) -> float:
    """Regularized lower incomplete gamma P(s, x)."""
    if x <= 0:
        return 0.0
    if x < s + 1.0:
        term = total = 1.0 / s
        n = s
        for _ in range(10000):
            n += 1.0
            term *= x / n
            total += term
            if abs(term) < abs(total) * 1e-15:
                break
        return total * math.exp(-x + s * math.log(x) - math.lgamma(s))
    # Continued fraction for the upper tail (Lentz)
    b = x + 1.0 - s
    c = 1.0 / 1e-300
    d = 1.0 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - s)
        b += 2.0
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 1e-15:
            break
    return 1.0 - math.exp(-x + s * math.log(x) - math.lgamma(s)) * h


def gamma_quantile(p: float, shape: float, rate: float) -> float:
    lo, hi = 0.0, max(10.0, shape * 10.0 + 50.0)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if _lower_reg_gamma(shape, mid) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi) / rate


def information_component(a: int, drug_total: int, reaction_total: int, n: int) -> dict:
    expected = drug_total * reaction_total / n
    ic = math.log2((a + 0.5) / (expected + 0.5))
    lo = math.log2(gamma_quantile(0.025, a + 0.5, expected + 0.5))
    hi = math.log2(gamma_quantile(0.975, a + 0.5, expected + 0.5))
    return {"expected": expected, "ic": ic, "ic025": lo, "ic975": hi, "signal": lo > 0}


def main() -> None:
    src = json.loads((HERE / "faers_publication.json").read_text())
    n = src["n_clean"]
    rows = []
    for r in src["main_rows"]:
        res = information_component(r["a"], r["drug_total_clean"], r["reaction_total_clean"], n)
        rows.append({
            "drug": r["drug"], "group": r["group"], "endpoint": r["endpoint"], "a": r["a"],
            "expected": round(res["expected"], 3),
            "ic": round(res["ic"], 3), "ic025": round(res["ic025"], 3), "ic975": round(res["ic975"], 3),
            "ic_signal": res["signal"],
            "ror": round(r["ror"], 2) if r.get("ror") else None, "ror_lo": round(r["ror_lo"], 2) if r.get("ror_lo") else None,
            "ror_hi": round(r["ror_hi"], 2) if r.get("ror_hi") else None,
            "ror_signal": r["signal"],
        })

    out = {"date_of_source_counts": src["date"], "n_clean": n, "method": "BCPNN IC, Noren 2013 closed form", "rows": rows}
    (HERE / "faers_bayesian.json").write_text(json.dumps(out, indent=2))
    with (HERE / "faers_bayesian.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

    lines = [
        "# FAERS genital numbness: Bayesian shrinkage (information component)",
        "",
        f"Source counts: `faers_publication.json` ({src['date']}), SSRI/SNRI/5-ARI/isotretinoin-excluded universe, "
        f"N = {n:,} reports. Method: BCPNN information component with "
        "closed-form shrinkage (Noren et al. 2013); signal if IC025 > 0. Script: `faers_bayesian.py`.",
        "",
        "| Drug | Group | Endpoint | a | Expected | IC (95% CrI) | IC signal | ROR (95% CI) | ROR signal |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in rows:
        ror_ci = f"{r['ror']:.2f} ({r['ror_lo']:.2f}–{r['ror_hi']:.2f})" if r["ror_lo"] else "—"
        lines.append(
            f"| {r['drug']} | {r['group']} | {r['endpoint']} | {r['a']} | {r['expected']:.2f} | "
            f"{r['ic']:.2f} ({r['ic025']:.2f} to {r['ic975']:.2f}) | {'yes' if r['ic_signal'] else 'no'} | "
            f"{ror_ci} | {'yes' if r['ror_signal'] else 'no'} |"
        )
    agree = sum(r["ic_signal"] == r["ror_signal"] for r in rows)
    lines += [
        "",
        f"IC and ROR agree on signal status for {agree} of {len(rows)} drug-endpoint pairs. "
        "IC is a log2 ratio: IC = 3 means about 8 times more reports than expected.",
        "",
        "Limits are the same as for the ROR: spontaneous reports, no persistence information, "
        "unrecorded earlier SSRI exposure cannot be excluded.",
        "",
    ]
    (HERE / "faers_bayesian.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
