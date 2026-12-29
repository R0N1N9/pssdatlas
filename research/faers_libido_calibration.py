"""Do the auto-screen 'loss of libido' signals stand out from comparison drugs?

Loss of libido is also a symptom of the conditions these drugs treat, so this uses two
floors: the highest IC975 among the non-psychiatric comparators, and the highest among
the active psychiatric comparators. A focus drug is above a floor only if its IC025 is
higher than that IC975. Offline; reads committed counts only.

Usage:
    python research/faers_libido_calibration.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent
sys.path.insert(0, str(RESEARCH))

from faers_ed_calibration import floor  # noqa: E402

SOURCE = RESEARCH / "auto" / "faers_term_loss_of_libido.json"

# The groups of faers_publication.py.
FOCUS = ("mirtazapine", "aripiprazole", "olanzapine", "quetiapine", "risperidone")
NON_PSYCH = ("metformin", "atorvastatin", "omeprazole", "amoxicillin")
PSYCH = ("bupropion", "lamotrigine", "lithium", "buspirone")

VERDICTS = {
    "both": "above both floors",
    "non_psych": "above non-psychiatric only",
    "within": "within the comparator range",
}


def calibrate(rows: list[dict]) -> dict:
    non_psych, psych = floor(rows, NON_PSYCH), floor(rows, PSYCH)
    out = []
    for r in rows:
        if r["drug"] not in FOCUS:
            continue
        low = r["ic025"]
        if low is None or low <= non_psych[1]:
            verdict = "within"
        elif low <= psych[1]:
            verdict = "non_psych"
        else:
            verdict = "both"
        out.append({"drug": r["drug"], "a": r["a"], "ic": r["ic"], "ic025": low, "verdict": verdict})
    return {
        "floor_non_psych": {"drug": non_psych[0], "ic975": non_psych[1]},
        "floor_psych": {"drug": psych[0], "ic975": psych[1]},
        "rows": out,
    }


def render(result: dict, date: str) -> str:
    a, b = result["floor_non_psych"], result["floor_psych"]
    md = [
        "# Loss of libido in FAERS against comparison drugs",
        "",
        f"Counts from the auto screen of {date}. Not medical advice.",
        "",
        "Low libido is also a symptom of the conditions these drugs treat, so each focus drug is compared "
        "with two groups. It is above a floor only if its IC025 is higher than the highest IC975 in that group.",
        "",
        f"- Non-psychiatric comparators, highest IC975: {a['ic975']:.2f} ({a['drug']})",
        f"- Psychiatric comparators, highest IC975: {b['ic975']:.2f} ({b['drug']})",
        "",
        "| Drug | Reports | IC | IC025 | Result |",
        "|---|---:|---:|---:|---|",
    ]
    for r in result["rows"]:
        ic, low = ("-" if r[k] is None else f"{r[k]:.2f}" for k in ("ic", "ic025"))
        md.append(f"| {r['drug']} | {r['a']} | {ic} | {low} | {VERDICTS[r['verdict']]} |")
    md += [
        "",
        "## Limits",
        "",
        "- Comparing interval bounds is a screening rule, not a statistical test of the difference.",
        "- The psychiatric comparators treat different conditions, so they only partly control for the illness.",
        "- Aripiprazole is studied as a switch for antipsychotic sexual dysfunction (PMID:22407277), so some "
        "of its reports may describe a problem that began on an earlier drug. This was not checked.",
        "- The case reports were not read. Indication, age, sex and co-medication are not adjusted for.",
        "- FAERS does not record whether a symptom lasted after the drug was stopped, so none of this is evidence about PSSD persistence.",
        "- Within the comparator range does not mean the drug has no effect on libido.",
    ]
    return "\n".join(md) + "\n"


def main() -> None:
    screen = json.loads(SOURCE.read_text(encoding="utf-8"))
    result = calibrate(screen["rows"])
    (RESEARCH / "faers_libido_calibration.json").write_text(
        json.dumps({"date": screen["date"], **result}, indent=1) + "\n", encoding="utf-8")
    (RESEARCH / "faers_libido_calibration.md").write_text(render(result, screen["date"]), encoding="utf-8")
    print("Wrote research/faers_libido_calibration.json and .md")


if __name__ == "__main__":
    main()
