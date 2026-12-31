"""What is behind each open auto-screen signal: case-level FAERS counts for the review items.

A `review:` agenda item asks someone to check the case reports before the signal
is promoted or closed. This reads every open one from data/loop/agenda.json,
fetches the matching openFDA reports (the same drug, terms and excluded-drug
universe as the screen) and writes aggregate counts only: who reported, what the
drug was given for, what else was taken and reported. No individual report is
stored. It describes the reports; it does not judge the signal or close anything.

    python research/templates/faers_case_audit.py
"""

from __future__ import annotations

import datetime as dt
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import _faers  # noqa: E402
from pssd.core import Client  # noqa: E402

fp = _faers.fp
AGENDA = _faers.REPO_ROOT / "data" / "loop" / "agenda.json"
OUT_DIR = _faers.RESEARCH / "audits"
PAGE = 100           # openFDA refuses a page of 1,000 without an API key (403 API_KEY_MISSING)
MAX_REPORTS = 2000   # per signal (keeps under the keyless daily limit); larger sets use the first returned
REPORTER = {"1": "physician", "2": "pharmacist", "3": "other health professional",
            "4": "lawyer", "5": "consumer"}
NOTE = ("Counts from spontaneous reports, which cannot show causation, incidence or persistence. "
        "Not reviewed by a person. Not medical advice.")


def open_signals(agenda: dict) -> list[tuple[str, str, str]]:
    """(agenda id, drug, endpoint) for every open review item."""
    out = []
    for iid, item in sorted(agenda.items()):
        if iid.startswith("review:") and item.get("status") == "open":
            drug, endpoint = iid.split(":", 2)[2].split("|", 1)
            out.append((iid, drug, endpoint))
    return out


def terms_for(endpoint: str) -> list[str]:
    return dict(fp.ENDPOINTS).get(endpoint, [endpoint])


def fetch_reports(client: Client, search: str, cap: int = MAX_REPORTS) -> tuple[int, list[dict]]:
    """(number of matching reports, up to `cap` of them)."""
    total, reports = 0, []
    while len(reports) < cap:
        body = client.get(fp.BASE, {"search": search, "limit": min(PAGE, cap - len(reports)),
                                    "skip": len(reports)}, ok_statuses=(404,))
        data = json.loads(body)
        if "error" in data:
            if data["error"].get("code") == "NOT_FOUND":
                break
            raise RuntimeError(f"openFDA error: {data['error']}")
        total = data["meta"]["results"]["total"]
        reports += data["results"]
        if not data["results"] or len(reports) >= total:
            break
    return total, reports


def _generics(d: dict) -> list[str]:
    names = [g.lower() for g in (d.get("openfda") or {}).get("generic_name", [])]
    return names or [(d.get("medicinalproduct") or "").lower()]


def summarise(drug: str, terms: list[str], reports: list[dict]) -> dict:
    """Aggregate counts over reports. Each report counts at most once per value."""
    reporter, sex, years = Counter(), Counter(), Counter()
    indications, co_drugs, co_reactions = Counter(), Counter(), Counter()
    primary = only = 0
    for rec in reports:
        p = rec.get("patient") or {}
        qual = str((rec.get("primarysource") or {}).get("qualification", ""))
        reporter[REPORTER.get(qual, "not stated")] += 1
        sex[{"1": "male", "2": "female"}.get(str(p.get("patientsex", "")), "unknown")] += 1
        years[(rec.get("receivedate") or "")[:4] or "unknown"] += 1
        role_primary, ind, others = False, set(), set()
        for d in p.get("drug") or []:
            names = _generics(d)
            if any(drug in n for n in names) or drug in (d.get("medicinalproduct") or "").lower():
                role_primary |= str(d.get("drugcharacterization", "")) == "1"
                if d.get("drugindication"):
                    ind.add(d["drugindication"].upper())
            else:
                others.update(n for n in names if n)
        primary += role_primary
        only += not others
        indications.update(ind)
        co_drugs.update(others)
        co_reactions.update({(r.get("reactionmeddrapt") or "").upper() for r in p.get("reaction") or []}
                            - set(terms) - {""})

    def top(c: Counter, n: int) -> list[list]:
        return [[k, v] for k, v in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]

    return {"reports_read": len(reports), "primary_suspect": primary, "only_drug": only,
            "reporter": top(reporter, 6), "sex": top(sex, 3), "years": sorted(years.items()),
            "indications": top(indications, 8), "co_drugs": top(co_drugs, 8),
            "co_reactions": top(co_reactions, 10)}


def markdown(entries: dict) -> str:
    def lst(pairs):
        return ", ".join(f"{k.lower()} ({v})" for k, v in pairs) or "none"

    def pct(k, n):
        return f"{k} ({round(100 * k / n)}%)" if n else "0"

    lines = ["# Case-report counts behind open auto-screen signals", "", f"_{NOTE}_", ""]
    for key, e in sorted(entries.items()):
        drug, endpoint = key.split("|", 1)
        n = e["reports_read"]
        partial = f", summarising the first {n} returned" if n < e["reports_total"] else ""
        lines += [f"## {drug} / {endpoint.lower()}", "",
                  f"{e['reports_total']} reports (fetched {e['date']}{partial}).", "",
                  f"- Drug listed as primary suspect: {pct(e['primary_suspect'], n)}",
                  f"- No other drug listed: {pct(e['only_drug'], n)}",
                  f"- Reporter: {lst(e['reporter'])}",
                  f"- Sex: {lst(e['sex'])}",
                  f"- Given for: {lst(e['indications'])}",
                  f"- Other drugs: {lst(e['co_drugs'])}",
                  f"- Other reactions: {lst(e['co_reactions'])}",
                  f"- Year received: {lst(e['years'])}", ""]
    return "\n".join(lines)


def run(client: Client, agenda: dict, out_dir: Path = OUT_DIR, today: str | None = None) -> tuple[int, int]:
    """Audit every open review item. Returns (audited, failed). Earlier entries are kept."""
    today = today or dt.date.today().isoformat()
    path = out_dir / "case_audit.json"
    entries = json.loads(path.read_text(encoding="utf-8"))["signals"] if path.exists() else {}
    done = failed = 0
    excl = fp.exclude_clause()
    for _, drug, endpoint in open_signals(agenda):
        terms = terms_for(endpoint)
        try:
            total, reports = fetch_reports(client, f'{fp.DRUG_FIELD}:"{drug}" AND {excl} AND {fp.rx_clause(terms)}')
        except Exception as e:  # noqa: BLE001 - one failed query must not lose the others
            print(f"  FAILED {drug} / {endpoint}: {e}")
            failed += 1
            continue
        entries[f"{drug}|{endpoint}"] = {"date": today, "terms": terms, "reports_total": total,
                                         **summarise(drug, terms, reports)}
        print(f"  {drug} / {endpoint}: {total} reports")
        done += 1
    if done:
        out_dir.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"note": NOTE, "signals": entries}, indent=1, sort_keys=True) + "\n",
                        encoding="utf-8")
        (out_dir / "case_audit.md").write_text(markdown(entries), encoding="utf-8")
    return done, failed


def main() -> int:
    agenda = json.loads(AGENDA.read_text(encoding="utf-8"))
    done, failed = run(Client(min_interval=0.5), agenda)
    print(f"Audited {done} signal(s), {failed} failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
