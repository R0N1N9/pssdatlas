"""Read-only questions over the built graph, shared by the CLI and the MCP server."""

from __future__ import annotations

TIER_RANK = {"rct": 0, "trial": 1, "observational": 2, "case": 3, "animal": 4, "review": 5, "opinion": 6, "other": 7}
DISCLAIMER = ("Sentences are exact quotes; the relation label is a program's reading and can be wrong. "
              "Not medical advice.")


def search(graph: dict, text: str) -> list[dict]:
    q = text.strip().lower()
    hits = [n for n in graph["nodes"] if q in f"{n['label']} {n.get('name', '')} {n['id']}".lower()]
    return sorted(hits, key=lambda n: (not n["label"].lower().startswith(q), len(n["label"])))


def statements_for(graph: dict, node_id: str, other_id: str | None = None) -> list[dict]:
    papers = {p["id"]: p for p in graph["papers"]}
    rows = [
        s for s in graph["statements"]
        if node_id in (s["subject"], s["object"]) and (other_id is None or other_id in (s["subject"], s["object"]))
    ]
    rows.sort(key=lambda s: (s["hedged"], TIER_RANK[s["tier"]], s["id"]))
    return [{**s, "paper_title": papers[s["paper"]]["title"], "year": papers[s["paper"]]["year"],
             "url": papers[s["paper"]]["url"]} for s in rows]


def describe(graph: dict, node_id: str, limit: int = 8) -> str:
    label = {n["id"]: n["label"] for n in graph["nodes"]}
    rel = graph["relations"]
    node = next(n for n in graph["nodes"] if n["id"] == node_id)
    lines = [node["label"], node.get("plain") or node.get("group") or "", ""]
    rows = statements_for(graph, node_id)
    lines.append(f"{len(rows)} quoted sentence(s):")
    for s in rows[:limit]:
        hedge = " (worded as a possibility)" if s["hedged"] else ""
        lines += [f"- {label[s['subject']]} {rel[s['relation']]} {label[s['object']]}{hedge} "
                  f"[{s['tier']}, {s['context']}, {s['paper']}, {s['year']}]",
                  f"  \"{s['quote']}\"", f"  {s['url']}"]
    for e in graph["edges"]:
        if node_id not in (e["s"], e["o"]):
            continue
        if e["kind"] == "binding":
            lines.append(f"- binding: {label[e['s']]} to {label[e['o']]}, pKi {e['pki']} (ChEMBL)")
        elif e["kind"] == "reports":
            lines.append(f"- FDA reports: {label[e['s']]} ROR {e['ror']} (95% CI {e['lo']} to {e['hi']})")
    lines += ["", DISCLAIMER]
    return "\n".join(lines)
