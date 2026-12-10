"""Peer-review FAERS sensitivity suite: active psychiatric comparators, pre/post-2019 notoriety split, and SVG forest plot.

Tests whether non-SSRI psychotropic genital-numbness signals (mirtazapine, olanzapine,
quetiapine, aripiprazole, risperidone) persist against:
  1. Active psychiatric comparators (lamotrigine, lithium, bupropion, buspirone) — controls for psychiatric indication confounding.
  2. Non-psychiatric negative controls (metformin, atorvastatin, omeprazole, amoxicillin).
  3. Temporal stratification before vs. after the EMA's June 2019 PSSD label warning
     (2004-01-01 to 2019-05-31 vs. 2019-06-01 to 2026-12-31) — tests notoriety/publicity bias.

All analyses exclude FAERS reports co-listing any SSRI, SNRI, 5-ARI, or isotretinoin from
both drug counts and the background population.

Outputs:
  - research/faers_publication.csv
  - research/faers_publication.json
  - research/faers_publication.md
  - research/faers_forest_plot.svg

Usage:
    python research/faers_publication.py
"""

from __future__ import annotations

import csv
import datetime as dt
import html
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://api.fda.gov/drug/event.json"
DRUG_FIELD = "patient.drug.openfda.generic_name"
REACTION_FIELD = "patient.reaction.reactionmeddrapt.exact"
BACKGROUND = f"_exists_:{DRUG_FIELD}"
OUT_DIR = Path(__file__).resolve().parent

EXCLUDED_CLASS_DRUGS = [
    "sertraline", "fluoxetine", "paroxetine", "citalopram", "escitalopram",
    "fluvoxamine", "vilazodone", "vortioxetine", "venlafaxine", "desvenlafaxine",
    "duloxetine", "levomilnacipran", "milnacipran", "finasteride", "dutasteride",
    "isotretinoin",
]

DRUGS = [
    ("mirtazapine", "Focus (NaSSA)"),
    ("aripiprazole", "Focus (Antipsychotic)"),
    ("olanzapine", "Focus (Antipsychotic)"),
    ("quetiapine", "Focus (Antipsychotic)"),
    ("risperidone", "Focus (Antipsychotic)"),
    ("bupropion", "Active psych comparator"),
    ("lamotrigine", "Active psych comparator"),
    ("lithium", "Active psych comparator"),
    ("buspirone", "Active psych comparator"),
    ("metformin", "Non-psych comparator"),
    ("atorvastatin", "Non-psych comparator"),
    ("omeprazole", "Non-psych comparator"),
    ("amoxicillin", "Non-psych comparator"),
]

ENDPOINTS = [
    ("GENITAL NUMBNESS (composite)", ["GENITAL HYPOAESTHESIA", "GENITAL ANAESTHESIA"]),
    ("GENITAL HYPOAESTHESIA", ["GENITAL HYPOAESTHESIA"]),
    ("GENITAL ANAESTHESIA", ["GENITAL ANAESTHESIA"]),
    ("EMOTIONAL POVERTY", ["EMOTIONAL POVERTY"]),
    ("SEXUAL DYSFUNCTION", ["SEXUAL DYSFUNCTION"]),
]

PRE_2019 = "receivedate:[20040101 TO 20190531]"
POST_2019 = "receivedate:[20190601 TO 20261231]"


def http_get_json(params: dict) -> dict | None:
    url = f"{BASE}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": "pssd-atlas-research/0.1"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
        except Exception:
            if attempt < 3:
                time.sleep(2.0 * (attempt + 1))
                continue
            raise
    return None


def count(search: str) -> int:
    data = http_get_json({"search": search, "limit": 1})
    time.sleep(0.25)
    if not data or "error" in data:
        return 0
    return int(data["meta"]["results"]["total"])


def disproportionality(a: int, drug_total: int, reaction_total: int, n: int) -> dict:
    b = drug_total - a
    c = reaction_total - a
    d = n - a - b - c
    out = {"a": a, "b": b, "c": c, "d": d, "ror": None, "ror_lo": None, "ror_hi": None, "signal": False}
    if min(a, b, c, d) <= 0:
        return out
    ror = (a / b) / (c / d)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    out.update(
        ror=ror,
        ror_lo=math.exp(math.log(ror) - 1.96 * se),
        ror_hi=math.exp(math.log(ror) + 1.96 * se),
    )
    out["signal"] = a >= 3 and out["ror_lo"] > 1.0
    return out


def rx_clause(terms: list[str]) -> str:
    return "(" + " OR ".join(f'{REACTION_FIELD}:"{t}"' for t in terms) + ")"


def exclude_clause() -> str:
    return "NOT (" + " OR ".join(f'{DRUG_FIELD}:"{d}"' for d in EXCLUDED_CLASS_DRUGS) + ")"


def render_forest_svg(rows: list[dict], out_path: Path) -> None:
    """Render a clean, zero-dependency publication SVG forest plot on a log10 ROR scale."""
    comp = [r for r in rows if r["endpoint"] == "GENITAL NUMBNESS (composite)"]
    width, row_h = 860, 32
    top_pad, bot_pad = 78, 56
    left_label = 250
    plot_left, plot_right = 265, 650
    height = top_pad + len(comp) * row_h + bot_pad

    min_log, max_log = math.log10(0.1), math.log10(100.0)

    def x_pos(val: float) -> float:
        clamped = max(0.1, min(100.0, val))
        frac = (math.log10(clamped) - min_log) / (max_log - min_log)
        return plot_left + frac * (plot_right - plot_left)

    colors = {
        "Focus (NaSSA)": "#b91c1c",
        "Focus (Antipsychotic)": "#c2410c",
        "Active psych comparator": "#1d4ed8",
        "Non-psych comparator": "#475569",
    }

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<style>',
        '  text { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; fill: #0f172a; }',
        '  .title { font-size: 15px; font-weight: 700; }',
        '  .sub { font-size: 11px; fill: #475569; }',
        '  .hdr { font-size: 11px; font-weight: 700; fill: #334155; }',
        '  .lbl { font-size: 12px; }',
        '  .val { font-size: 11px; font-family: ui-monospace, SFMono-Regular, Menlo, monospace; }',
        '  .tick { font-size: 10px; fill: #64748b; }',
        '</style>',
        f'<rect width="{width}" height="{height}" fill="#ffffff"/>',
        '<text x="20" y="26" class="title">FAERS Genital Numbness (Hypoaesthesia / Anaesthesia) — SSRI/SNRI/5-ARI-Excluded Universe</text>',
        '<text x="20" y="44" class="sub">Reporting Odds Ratios (95% CI, log scale) after removing all reports co-listing SSRIs, SNRIs, finasteride, dutasteride, or isotretinoin</text>',
        f'<text x="20" y="66" class="hdr">Drug (group)</text>',
        f'<text x="{plot_left}" y="66" class="hdr">ROR (95% CI, log scale)</text>',
        f'<text x="665" y="66" class="hdr">Cases (a)   ROR (95% CI)</text>',
        f'<line x1="20" y1="72" x2="{width - 20}" y2="72" stroke="#cbd5e1" stroke-width="1"/>',
    ]

    # Gridlines at 0.1, 0.5, 1, 2, 5, 10, 50, 100
    for tick in (0.1, 0.5, 1, 2, 5, 10, 50, 100):
        tx = x_pos(tick)
        stroke = "#0f172a" if tick == 1 else "#e2e8f0"
        dash = "" if tick == 1 else ' stroke-dasharray="3,3"'
        sw = "1.4" if tick == 1 else "1"
        svg.append(f'<line x1="{tx:.1f}" y1="{top_pad - 4}" x2="{tx:.1f}" y2="{height - bot_pad + 4}" stroke="{stroke}" stroke-width="{sw}"{dash}/>')
        svg.append(f'<text x="{tx:.1f}" y="{height - bot_pad + 18}" text-anchor="middle" class="tick">{tick}</text>')

    for idx, r in enumerate(comp):
        y = top_pad + idx * row_h + row_h / 2
        if idx % 2 == 1:
            svg.append(f'<rect x="16" y="{y - row_h/2:.1f}" width="{width - 32}" height="{row_h}" fill="#f8fafc"/>')
        col = colors.get(r["group"], "#334155")
        lbl = f"{r['drug']}  ({r['group']})"
        svg.append(f'<text x="20" y="{y + 4:.1f}" class="lbl">{html.escape(lbl)}</text>')

        if r["ror"] is not None:
            x0, x1, xm = x_pos(r["ror_lo"]), x_pos(r["ror_hi"]), x_pos(r["ror"])
            svg.append(f'<line x1="{x0:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{col}" stroke-width="2"/>')
            rad = "4.8" if r["signal"] else "3.8"
            fill = col if r["signal"] else "#ffffff"
            svg.append(f'<circle cx="{xm:.1f}" cy="{y:.1f}" r="{rad}" fill="{fill}" stroke="{col}" stroke-width="2"/>')
            val_txt = f"{r['a']:>3}   {r['ror']:6.2f} ({r['ror_lo']:.2f}-{r['ror_hi']:.2f})" + (" *" if r["signal"] else "")
        else:
            val_txt = f"{r['a']:>3}   —"
        svg.append(f'<text x="665" y="{y + 4:.1f}" class="val">{html.escape(val_txt)}</text>')

    svg.append(f'<text x="20" y="{height - 14}" class="sub">Filled dot + * = screening signal (a >= 3 and lower 95% CI > 1.0). Red/orange = focus non-SSRI psychotropics; blue = active psychiatric comparators; gray = non-psych comparators.</text>')
    svg.append("</svg>")
    out_path.write_text("\n".join(svg) + "\n", encoding="utf-8")


def main() -> None:
    excl = exclude_clause()
    clean_bg = f"{BACKGROUND} AND {excl}"

    print("Counting clean background universes (all years, pre-2019, post-2019)...")
    n_clean = count(clean_bg)
    n_pre = count(f"{clean_bg} AND {PRE_2019}")
    n_post = count(f"{clean_bg} AND {POST_2019}")
    print(f"  n_clean={n_clean:,} | n_pre={n_pre:,} | n_post={n_post:,}")

    ep_totals = {}
    for label, terms in ENDPOINTS:
        ep_totals[label] = count(f"{clean_bg} AND {rx_clause(terms)}")

    comp_terms = ENDPOINTS[0][1]
    comp_pre_tot = count(f"{clean_bg} AND {PRE_2019} AND {rx_clause(comp_terms)}")
    comp_post_tot = count(f"{clean_bg} AND {POST_2019} AND {rx_clause(comp_terms)}")

    main_rows = []
    temporal_rows = []

    for drug, group in DRUGS:
        print(f"Analysing {drug} ({group})...")
        d_tot = count(f'{DRUG_FIELD}:"{drug}" AND {excl}')
        for label, terms in ENDPOINTS:
            a = count(f'{DRUG_FIELD}:"{drug}" AND {excl} AND {rx_clause(terms)}')
            stats = disproportionality(a, d_tot, ep_totals[label], n_clean)
            main_rows.append({
                "drug": drug,
                "group": group,
                "endpoint": label,
                "drug_total_clean": d_tot,
                "reaction_total_clean": ep_totals[label],
                **stats,
            })

        # Temporal notoriety split (pre vs post June 2019 EMA PSSD warning) for psychotropics
        if group != "Non-psych comparator":
            d_pre = count(f'{DRUG_FIELD}:"{drug}" AND {excl} AND {PRE_2019}')
            a_pre = count(f'{DRUG_FIELD}:"{drug}" AND {excl} AND {PRE_2019} AND {rx_clause(comp_terms)}')
            s_pre = disproportionality(a_pre, d_pre, comp_pre_tot, n_pre)

            d_post = count(f'{DRUG_FIELD}:"{drug}" AND {excl} AND {POST_2019}')
            a_post = count(f'{DRUG_FIELD}:"{drug}" AND {excl} AND {POST_2019} AND {rx_clause(comp_terms)}')
            s_post = disproportionality(a_post, d_post, comp_post_tot, n_post)

            temporal_rows.append({
                "drug": drug,
                "group": group,
                "pre_drug_total": d_pre,
                "pre_a": s_pre["a"],
                "pre_ror": s_pre["ror"],
                "pre_lo": s_pre["ror_lo"],
                "pre_hi": s_pre["ror_hi"],
                "pre_signal": s_pre["signal"],
                "post_drug_total": d_post,
                "post_a": s_post["a"],
                "post_ror": s_post["ror"],
                "post_lo": s_post["ror_lo"],
                "post_hi": s_post["ror_hi"],
                "post_signal": s_post["signal"],
            })

    # Write CSV
    csv_path = OUT_DIR / "faers_publication.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(main_rows[0].keys()))
        w.writeheader()
        w.writerows(main_rows)

    # Write JSON
    today = dt.date.today().isoformat()
    json_path = OUT_DIR / "faers_publication.json"
    json_path.write_text(json.dumps({
        "date": today,
        "n_clean": n_clean,
        "n_pre_2019": n_pre,
        "n_post_2019": n_post,
        "excluded_drugs": EXCLUDED_CLASS_DRUGS,
        "main_rows": main_rows,
        "temporal_rows": temporal_rows,
    }, indent=2), encoding="utf-8")

    # Write SVG forest plot
    svg_path = OUT_DIR / "faers_forest_plot.svg"
    render_forest_svg(main_rows, svg_path)

    # Write Markdown summary
    fmt = lambda r, lo, hi: f"{r:.2f} ({lo:.2f}–{hi:.2f})" if r is not None else "—"
    md = [
        "# Peer-review FAERS sensitivity suite: active psychiatric comparators & pre/post-2019 notoriety split",
        "",
        f"Generated on **{today}** via openFDA (`{BASE}`) inside the SSRI/SNRI/5-ARI/isotretinoin-excluded universe (`n_clean = {n_clean:,}`; pre-June 2019 `n = {n_pre:,}`; post-June 2019 `n = {n_post:,}`).",
        "",
        "![FAERS Genital Numbness Forest Plot](faers_forest_plot.svg)",
        "",
        "## 1. Genital numbness composite (`GENITAL HYPOAESTHESIA` or `GENITAL ANAESTHESIA`) — active psych & non-psych comparators",
        "",
        "| Drug | Group | Clean drug reports | Cases (`a`) | ROR (95% CI) | Signal? |",
        "|---|---|---:|---:|---|---|",
    ]
    for r in main_rows:
        if r["endpoint"] == "GENITAL NUMBNESS (composite)":
            md.append(f"| **{r['drug']}** | {r['group']} | {r['drug_total_clean']:,} | {r['a']} | {fmt(r['ror'], r['ror_lo'], r['ror_hi'])} | {r['signal']} |")

    md.extend([
        "",
        "## 2. Pre-2019 vs. Post-2019 notoriety-bias split (EMA June 2019 PSSD label warning)",
        "",
        "| Drug | Group | Pre-2019 `a` | Pre-2019 ROR (95% CI) | Pre sig | Post-2019 `a` | Post-2019 ROR (95% CI) | Post sig |",
        "|---|---|---:|---|---|---:|---|---|",
    ])
    for t in temporal_rows:
        md.append(
            f"| **{t['drug']}** | {t['group']} | {t['pre_a']} | {fmt(t['pre_ror'], t['pre_lo'], t['pre_hi'])} | {t['pre_signal']} | "
            f"{t['post_a']} | {fmt(t['post_ror'], t['post_lo'], t['post_hi'])} | {t['post_signal']} |"
        )

    md.extend([
        "",
        "## 3. All five endpoints in the SSRI/SNRI/5-ARI-excluded universe",
        "",
        "| Drug | Group | Endpoint | Cases (`a`) | ROR (95% CI) | Signal? |",
        "|---|---|---|---:|---|---|",
    ])
    for r in main_rows:
        md.append(f"| {r['drug']} | {r['group']} | {r['endpoint']} | {r['a']} | {fmt(r['ror'], r['ror_lo'], r['ror_hi'])} | {r['signal']} |")

    md_path = OUT_DIR / "faers_publication.md"
    md_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Wrote {csv_path}, {json_path}, {md_path}, and {svg_path}")


if __name__ == "__main__":
    main()
