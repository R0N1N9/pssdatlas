"""Do the auto-screen 'erectile dysfunction' signals stand out from comparison drugs?

The auto screen (research/auto/faers_term_erectile_dysfunction.json) flags any drug
whose information component has IC025 > 0. Several non-psychiatric comparators pass
that bar too, so zero is not a useful threshold for this term. This compares each
psychiatric drug with the comparators instead: it stands out only if its IC025 is
above the highest comparator IC975. Offline; reads committed counts only.

Usage:
    python research/faers_ed_calibration.py
"""

from __future__ import annotations

import json
from pathlib import Path

RESEARCH = Path(__file__).resolve().parent
SOURCE = RESEARCH / "auto" / "faers_term_erectile_dysfunction.json"

# The non-psychiatric comparators of faers_publication.py.
COMPARATORS = ("metformin", "atorvastatin", "omeprazole", "amoxicillin")
# Prescribed for diabetes and cardiovascular disease, which are themselves linked to
# erectile dysfunction, so the second floor leaves them out.
INDICATION_CONFOUNDED = ("metformin", "atorvastatin")

VERDICTS = {
    "above": "above both floors",
    "depends": "depends on the comparators",
    "within": "within the comparator range",
}


def floor(rows: list[dict], names: tuple[str, ...]) -> tuple[str, float]:
    """The comparator with the highest upper bound, and that bound."""
    found = [r for r in rows if r["drug"] in names and r["ic975"] is not None]
    if not found:
        raise ValueError(f"no comparator results among {names}")
    top = max(found, key=lambda r: r["ic975"])
    return top["drug"], top["ic975"]


def calibrate(rows: list[dict]) -> dict:
    strict = floor(rows, COMPARATORS)
    lenient = floor(rows, tuple(c for c in COMPARATORS if c not in INDICATION_CONFOUNDED))
    out = []
    for r in rows:
        if r["drug"] in COMPARATORS:
            continue
        low = r["ic025"]
        if low is not None and low > strict[1]:
            verdict = "above"
        elif low is not None and low > lenient[1]:
            verdict = "depends"
        else:
            verdict = "within"
        out.append({"drug": r["drug"], "a": r["a"], "ic": r["ic"], "ic025": low, "verdict": verdict})
    return {
        "floor_all": {"drug": strict[0], "ic975": strict[1]},
        "floor_without_confounded": {"drug": lenient[0], "ic975": lenient[1]},
        "rows": out,
    }


def render(result: dict, date: str) -> str:
    a, b = result["floor_all"], result["floor_without_confounded"]
    md = [
        "# Erectile dysfunction in FAERS against comparison drugs",
        "",
        f"Counts from the auto screen of {date}. Not medical advice.",
        "",
        "Comparators that should not be special also pass IC025 > 0 for this term, so that bar alone "
        "says little. A drug stands out here only if its IC025 is above the highest comparator IC975.",
        "",
        f"- Floor with all four comparators: {a['ic975']:.2f} ({a['drug']})",
        f"- Floor without metformin and atorvastatin: {b['ic975']:.2f} ({b['drug']})",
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
        "- The case reports were not read. Indication, age, sex and co-medication are not adjusted for.",
        "- FAERS does not record whether a symptom lasted after the drug was stopped, so none of this is evidence about PSSD persistence.",
        "- Within the comparator range does not mean the drug has no effect on erections.",
    ]
    return "\n".join(md) + "\n"


def main() -> None:
    screen = json.loads(SOURCE.read_text(encoding="utf-8"))
    result = calibrate(screen["rows"])
    (RESEARCH / "faers_ed_calibration.json").write_text(
        json.dumps({"date": screen["date"], **result}, indent=1) + "\n", encoding="utf-8")
    (RESEARCH / "faers_ed_calibration.md").write_text(render(result, screen["date"]), encoding="utf-8")
    print("Wrote research/faers_ed_calibration.json and .md")


if __name__ == "__main__":
    main()
