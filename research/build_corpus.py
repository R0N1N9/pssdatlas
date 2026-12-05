"""Build a local corpus of PubMed records on persistent post-treatment sexual dysfunction.

Usage: python3 build_corpus.py corpus.json
"""
import json, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
QUERIES = {
    "pssd": '"post-SSRI sexual dysfunction" OR "post SSRI sexual dysfunction" OR "post-SSRI syndrome" '
            'OR ("PSSD"[tiab] AND (sexual OR antidepressant OR SSRI))',
    "enduring": '("enduring sexual dysfunction" OR "persistent sexual dysfunction" OR "persistent sexual side effects" '
                'OR "post-treatment sexual dysfunction") AND (antidepressant OR SSRI OR antipsychotic OR finasteride OR isotretinoin OR mirtazapine)',
    "genital_numbness": '("genital anesthesia" OR "genital anaesthesia" OR "genital numbness" OR "penile anesthesia" OR "genital hypoesthesia")',
    "pfs": '"post-finasteride syndrome"',
    "other_drugs": '(mirtazapine OR antipsychotic OR risperidone OR olanzapine OR quetiapine OR aripiprazole) AND sexual '
                   'AND ("after discontinuation" OR "after stopping" OR "after withdrawal" OR persist*[tiab]) AND (case reports[pt] OR "case report"[tiab])',
}

def get(endpoint, **params):
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except Exception as e:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError("PubMed request failed: " + endpoint)

records, found = {}, {}
for name, q in QUERIES.items():
    ids = json.loads(get("esearch.fcgi", db="pubmed", retmode="json", retmax=1000, term=q))["esearchresult"]["idlist"]
    found[name] = len(ids)
    for pmid in ids:
        records.setdefault(pmid, {"queries": []})["queries"].append(name)
    time.sleep(0.4)

pmids = list(records)
for i in range(0, len(pmids), 150):
    root = ET.fromstring(get("efetch.fcgi", db="pubmed", retmode="xml", id=",".join(pmids[i:i + 150])))
    for art in root.iter("PubmedArticle"):
        pmid = art.findtext(".//PMID")
        r = records[pmid]
        r["title"] = "".join(art.find(".//ArticleTitle").itertext()) if art.find(".//ArticleTitle") is not None else ""
        r["abstract"] = " ".join("".join(a.itertext()) for a in art.iter("AbstractText"))
        r["journal"] = art.findtext(".//Journal/Title") or ""
        r["year"] = art.findtext(".//JournalIssue/PubDate/Year") or (art.findtext(".//JournalIssue/PubDate/MedlineDate") or "")[:4]
        r["types"] = [t.text for t in art.iter("PublicationType")]
        r["authors"] = [(a.findtext("LastName") or "") for a in art.iter("Author")][:3]
    time.sleep(0.4)

json.dump({"queries": QUERIES, "found": found, "records": records}, open(sys.argv[1], "w"), indent=1)
print("per query:", found, "| unique records:", len(records))
