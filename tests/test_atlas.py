import math
import unittest

from pssd_atlas import classify, community, config, faers, forumpage, geo, pubmed, reddit, targets, trials

CFG = config.load()


def rec(title="", abstract="", pub_types=(), mesh=()):
    return {"title": title, "abstract": abstract, "pub_types": list(pub_types), "mesh": list(mesh)}


class StudyType(unittest.TestCase):
    def test_publication_types_win(self):
        self.assertEqual(classify.study_type(rec("x", pub_types=["Randomized Controlled Trial"])), "rct")
        self.assertEqual(classify.study_type(rec("x", pub_types=["Case Reports", "Review"])), "case_report")
        self.assertEqual(classify.study_type(rec("x", pub_types=["Journal Article", "Review"])), "review")
        self.assertEqual(classify.study_type(rec("x", pub_types=["Systematic Review"])), "systematic_review")

    def test_animal_by_mesh_or_title(self):
        self.assertEqual(classify.study_type(rec("Paroxetine effects", mesh=["Animals", "Rats"])), "animal")
        self.assertEqual(classify.study_type(rec("Paroxetine effects", mesh=["Animals", "Humans"],
                                                 abstract="A survey of 100 patients.")), "observational")
        self.assertEqual(classify.study_type(rec("Persistent effects of paroxetine in male rats")), "animal")

    def test_text_fallbacks(self):
        self.assertEqual(classify.study_type(rec("Post-SSRI sexual dysfunction: a case report")), "case_report")
        self.assertEqual(classify.study_type(rec("PSSD", "An online survey of 300 respondents.")), "observational")
        self.assertEqual(classify.study_type(rec("Something else entirely", "Text.")), "other")


class Tagging(unittest.TestCase):
    def test_hypotheses_interventions_drugs(self):
        r = classify.classify_paper(rec(
            "Allopregnanolone and 5-HT1A receptors after paroxetine",
            "Bupropion and sildenafil were tried. Olanzapine was also taken."), CFG)
        self.assertIn("neurosteroid", r["hypotheses"])
        self.assertIn("serotonin", r["hypotheses"])
        self.assertEqual(set(r["interventions"]), {"bupropion", "pde5"})
        self.assertEqual(set(r["drugs"]), {"paroxetine", "bupropion", "olanzapine"})

    def test_trial_relevance(self):
        t = {"title": "Study of Guselkumab in PSSD", "conditions": ["Psoriasis"], "summary": ""}
        self.assertIsNone(classify.trial_scope(t, CFG))
        t = {"title": "Treatment of Post-SSRI Sexual Dysfunction", "conditions": [], "summary": ""}
        self.assertEqual(classify.trial_scope(t, CFG), "core")
        t = {"title": "Bupropion for SSRI-induced sexual dysfunction", "conditions": [], "summary": ""}
        self.assertEqual(classify.trial_scope(t, CFG), "adjacent")


class Partitions(unittest.TestCase):
    def parts(self, title, abstract=""):
        return classify.classify_paper(rec(title, abstract), CFG)["partitions"]

    def test_papers(self):
        self.assertEqual(self.parts("Post-SSRI sexual dysfunction after sertraline"), ["all", "ssri_snri"])
        self.assertEqual(self.parts("Persistent sexual dysfunction after olanzapine"), ["all", "ap_mirt"])
        self.assertEqual(self.parts("Sexual effects of Remeron and venlafaxine"), ["all", "ssri_snri", "ap_mirt"])
        self.assertEqual(self.parts("Post-finasteride syndrome"), ["all"])
        self.assertEqual(self.parts("Antipsychotic-induced sexual dysfunction"), ["all", "ap_mirt"])

    def test_posts_do_not_treat_pssd_as_ssri(self):
        post = {"id": "reddit:1", "source": "reddit", "url": "u", "title": "PSSD from Zyprexa", "text": "Only ever took that."}
        self.assertEqual(community.extract(post, CFG)["partitions"], ["all", "ap_mirt"])


class PatientPosts(unittest.TestCase):
    def test_extract(self):
        post = {"id": "reddit:1", "source": "reddit", "community": "r/PSSD", "url": "u", "date": "2025-01-02",
                "title": "Mirtazipine gave me genital numbness and zero libido",
                "text": "Wellbutrin didn't help at all. Cialis helped a bit with erections. "
                        "Keto made everything worse. I also take magnesium."}
        r = community.extract(post, CFG)
        self.assertEqual(r["drugs"], ["mirtazapine", "bupropion"])
        self.assertEqual(set(r["symptoms"]), {"genital_numbness", "libido", "erectile"})
        got = {t["id"]: t["outcome"] for t in r["treatments"]}
        self.assertEqual(got, {"bupropion": "none", "pde5": "better", "keto_fasting": "worse", "supplements": "mentioned"})
        self.assertFalse(r["recovery"])
        self.assertNotIn("text", r)
        self.assertNotIn("title", r)

    def test_reddit_parse_drops_author(self):
        p = reddit._post({"id": "abc", "subreddit": "PSSD", "permalink": "/r/PSSD/comments/abc/x/", "created_utc": 1700000000,
                          "title": "T", "selftext": "S", "num_comments": 3, "author": "someone"})
        self.assertEqual((p["id"], p["community"], p["date"], p["replies"]), ("reddit:abc", "r/PSSD", "2023-11-14", 3))
        self.assertNotIn("someone", str(p))


class RedditCollect(unittest.TestCase):
    def test_token_paging_and_dedup(self):
        import json, os
        calls = []

        class Fake:
            def get(self, url, params=None, post=False, headers=None, **kw):
                calls.append((url, dict(params or {}), headers))
                if url == reddit.TOKEN_URL:
                    return json.dumps({"access_token": "tok"})
                child = lambda i: {"kind": "t3", "data": {"id": i, "subreddit": "PSSD", "permalink": f"/r/PSSD/{i}/",
                                                           "created_utc": 1700000000, "title": i, "selftext": ""}}
                if "search" in url:
                    return json.dumps({"data": {"children": [child("b")], "after": None}})
                if params.get("after") == "t3_a":
                    return json.dumps({"data": {"children": [child("b")], "after": None}})
                return json.dumps({"data": {"children": [child("a")], "after": "t3_a"}})

        os.environ.update(REDDIT_CLIENT_ID="id", REDDIT_CLIENT_SECRET="secret")
        try:
            posts = reddit.collect(Fake(), {"subreddits": ["PSSD"], "search": [{"subreddit": "PSSD", "q": "x"}]})
        finally:
            del os.environ["REDDIT_CLIENT_ID"], os.environ["REDDIT_CLIENT_SECRET"]
        self.assertEqual(sorted(p["id"] for p in posts), ["reddit:a", "reddit:b"])
        self.assertTrue(calls[0][2]["Authorization"].startswith("Basic "))
        self.assertEqual(calls[1][2]["Authorization"], "Bearer tok")
        self.assertEqual(len(calls), 4)  # token, two listing pages, one search

    def test_missing_credentials(self):
        with self.assertRaises(reddit.MissingCredentials):
            reddit.token(None)


class ForumPages(unittest.TestCase):
    def test_phpbb(self):
        page = """<html><head><title>Zyprexa PSSD - Forum</title><link rel="canonical" href="https://f.example/t/1"></head><body>
        <div class="post"><div class="postbody"><p class="author">by <a>someuser</a> <time datetime="2024-03-05T10:00:00+00:00">x</time></p>
        <div class="content">I took olanzapine for three months and my libido never came back after stopping.<br>Still numb.</div>
        <div class="signature">my sig text here that is long enough to count as a post if wrong</div></div></div>
        <div class="post"><div class="postbody"><p class="author"><time datetime="2024-03-06T10:00:00+00:00">y</time></p>
        <div class="content"><blockquote><div>someuser wrote: I took olanzapine</div></blockquote>Same here with Remeron, bupropion did not help me at all sadly.</div></div></div>
        </body></html>"""
        p = forumpage.parse(page)
        self.assertEqual((p["url"], p["title"], len(p["posts"])), ("https://f.example/t/1", "Zyprexa PSSD - Forum", 2))
        self.assertEqual(p["posts"][0]["date"], "2024-03-05")
        self.assertIn("Still numb", p["posts"][0]["text"])
        self.assertEqual(p["posts"][1]["text"], "Same here with Remeron, bupropion did not help me at all sadly.")
        self.assertNotIn("someuser", " ".join(x["text"] for x in p["posts"]))

    def test_invision_and_fallback(self):
        page = """<!-- saved from url=(0026)https://s.example/topic/9 --><html><body><article><time datetime='2023-01-02T00:00:00Z'>d</time>
        <div data-role='commentContent' class='ipsType_richText'><p>Quetiapine for sleep, then genital numbness that has lasted two years now.</p></div></article></body></html>"""
        p = forumpage.parse(page)
        self.assertEqual((p["url"], len(p["posts"]), p["posts"][0]["date"]), ("https://s.example/topic/9", 1, "2023-01-02"))
        q = forumpage.parse("<html><body><p>Just some saved notes about mirtazapine and what happened afterwards.</p></body></html>")
        self.assertFalse(q["split"])
        self.assertIn("mirtazapine", q["posts"][0]["text"])


class TargetBinding(unittest.TestCase):
    def test_median_per_gene_and_filters(self):
        class Fake:
            def get_json(self, url, params=None):
                if url.endswith("/molecule.json"):
                    return {"molecules": [{"molecule_chembl_id": "C1", "first_approval": 1996,
                                           "molecule_properties": {"full_molformula": "C17H20N4S", "full_mwt": "312.44"}}]}
                if "/target/" in url:
                    single = url.endswith("T1.json")
                    return {"target_type": "SINGLE PROTEIN" if single else "PROTEIN FAMILY",
                            "target_components": [{"target_component_synonyms": [
                                {"syn_type": "GENE_SYMBOL", "component_synonym": "HTR2A"}]}]}
                acts = [("T1", "8.0", "="), ("T1", "7.0", "="), ("T1", "9.9", ">"), ("T2", "9.0", "=")]
                return {"activities": [{"target_chembl_id": t, "pchembl_value": v, "standard_relation": r}
                                       for t, v, r in acts], "page_meta": {"total_count": len(acts)}}

        cells, profiles = targets.binding(Fake(), [{"name": "olanzapine"}])
        self.assertEqual(cells, {"olanzapine": {"HTR2A": {"pki": 7.5, "n": 2}}})
        self.assertEqual((profiles["olanzapine"]["formula"], profiles["olanzapine"]["approved"]), ("C17H20N4S", 1996))


class Disproportionality(unittest.TestCase):
    def test_known_values(self):
        # a=20, b=80, c=100, d=9800 -> ROR = (20/80)/(100/9800) = 24.5; PRR = 0.2/(100/9900) = 19.8
        r = faers.disproportionality(a=20, drug_total=100, reaction_total=120, n=10000)
        self.assertEqual((r["a"], r["b"], r["c"], r["d"]), (20, 80, 100, 9800))
        self.assertAlmostEqual(r["ror"], 24.5)
        self.assertAlmostEqual(r["prr"], 19.8)
        se = math.sqrt(1 / 20 + 1 / 80 + 1 / 100 + 1 / 9800)
        self.assertAlmostEqual(r["ror_lo"], 24.5 * math.exp(-1.96 * se))
        self.assertTrue(r["signal"])

    def test_no_signal_and_undefined(self):
        r = faers.disproportionality(a=10, drug_total=1000, reaction_total=100, n=10000)
        self.assertAlmostEqual(r["ror"], 1.0, places=1)
        self.assertFalse(r["signal"])
        r = faers.disproportionality(a=0, drug_total=1000, reaction_total=100, n=10000)
        self.assertIsNone(r["ror"])
        self.assertFalse(r["signal"])


class PubmedParse(unittest.TestCase):
    def test_parse(self):
        xml = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>123</PMID><Article>
        <Journal><JournalIssue><PubDate><MedlineDate>2019 Jan-Feb</MedlineDate></PubDate></JournalIssue>
        <ISOAbbreviation>J Test</ISOAbbreviation></Journal>
        <ArticleTitle>Post-SSRI <i>sexual</i> dysfunction.</ArticleTitle>
        <Abstract><AbstractText Label="AIM">One.</AbstractText><AbstractText>Two.</AbstractText></Abstract>
        <AuthorList><Author><LastName>Doe</LastName><Initials>J</Initials>
        <AffiliationInfo><Affiliation>University of Milan, Milan, Italy; and Karolinska, Stockholm, Sweden.</Affiliation></AffiliationInfo></Author>
        <Author><LastName>Roe</LastName><Initials>A</Initials><AffiliationInfo><Affiliation>Emory, Atlanta, Georgia, USA.</Affiliation></AffiliationInfo></Author></AuthorList>
        <PublicationTypeList><PublicationType>Case Reports</PublicationType></PublicationTypeList></Article>
        <MeshHeadingList><MeshHeading><DescriptorName>Humans</DescriptorName></MeshHeading></MeshHeadingList>
        </MedlineCitation><PubmedData><ArticleIdList><ArticleId IdType="doi">10.1/x</ArticleId></ArticleIdList>
        </PubmedData></PubmedArticle></PubmedArticleSet>"""
        (p,) = pubmed.parse(xml)
        self.assertEqual(p["id"], "PMID:123")
        self.assertEqual(p["title"], "Post-SSRI sexual dysfunction.")
        self.assertEqual(p["abstract"], "AIM: One. Two.")
        self.assertEqual((p["year"], p["doi"], p["authors"], p["mesh"]), (2019, "10.1/x", ["Doe J", "Roe A"], ["Humans"]))
        self.assertEqual(p["countries"], ["IT", "SE", "US"])
        self.assertEqual(p["date"], "2019-01")

    def test_dates(self):
        import xml.etree.ElementTree as ET
        d = lambda x: pubmed._date(ET.fromstring(x))
        self.assertEqual(d("<D><Year>2021</Year><Month>Mar</Month><Day>7</Day></D>"), "2021-03-07")
        self.assertEqual(d("<D><Year>2021</Year><Month>11</Month></D>"), "2021-11")
        self.assertEqual(d("<D><Year>2021</Year></D>"), "2021")
        self.assertEqual(d("<D><MedlineDate>2004 Winter</MedlineDate></D>"), "2004")
        self.assertEqual(d("<D></D>"), "")


class Countries(unittest.TestCase):
    def test_affiliations(self):
        cases = {
            "Dept of Psychiatry, University of Milan, Milano, Italy. x@unimi.it": "IT",
            "Seoul National University, Seoul, Republic of Korea": "KR",
            "King's College London, London, UK.": "GB",
            "School of Medicine, Sydney, New South Wales, Australia": "AU",
            "University of New Mexico, Albuquerque, NM 87131": "US",
            "Dartmouth, Lebanon, NH 03756, USA": "US",
            "Medical College of Georgia, Augusta 30912.": "US",
            "Tbilisi State Medical University, Tbilisi, Georgia": "GE",
            "Port Moresby, Papua New Guinea": "PG",
            "University of Toronto, Ontario.": "CA",
            "Klinik fuer Psychosomatik. someone@uki.at": "AT",
            "Beijing, P.R. China": "CN",
            "Ankara, Türkiye": "TR",
            "Department of Medicine": None,
        }
        for text, iso in cases.items():
            self.assertEqual(geo.affiliation_country(text), iso, text)

    def test_registry_names(self):
        for name, iso in {"Korea, Republic of": "KR", "United States": "US", "Russian Federation": "RU",
                          "Iran, Islamic Republic of": "IR", "GB": "GB", "Czechia": "CZ", "Turkey": "TR",
                          "Congo, The Democratic Republic of the": "CD", "COUNTRY NOT SPECIFIED": None, "": None}.items():
            self.assertEqual(geo.country_code(name), iso, name)

    def test_trial_sites(self):
        study = {"protocolSection": {"identificationModule": {"nctId": "NCT1"}, "contactsLocationsModule": {"locations": [
            {"country": "Italy"}, {"country": "United States"}, {"country": "Italy"}, {"country": "Atlantis"}]}}}
        self.assertEqual(trials._parse(study)["countries"], ["IT", "US"])

    def test_world_outlines(self):
        import json
        from pathlib import Path
        w = json.loads((Path(geo.__file__).with_name("world.json")).read_text(encoding="utf-8"))
        isos = {c["iso"] for c in w["countries"]}
        self.assertGreater(len(isos), 170)
        self.assertTrue(isos <= set(geo.NAMES), sorted(isos - set(geo.NAMES)))


class ReportsByCountry(unittest.TestCase):
    def test_counts(self):
        import json
        calls = []

        class Fake:
            def get(self, url, params=None, ok_statuses=(), **kw):
                calls.append(params)
                sexual = "reactionmeddrapt" in params["search"]
                if params.get("count") == "occurcountry.exact":
                    return json.dumps({"error": {"code": "BAD_REQUEST", "message": "field not found"}})
                if params.get("count") == "occurcountry":
                    rows = [{"term": "US", "count": 40 if sexual else 4000}, {"term": "GB", "count": 5 if sexual else 300},
                            {"term": "COUNTRY NOT SPECIFIED", "count": 9}]
                    return json.dumps({"results": rows})
                return json.dumps({"meta": {"results": {"total": 50 if sexual else 4500}}})

        out = geo.reports_by_country(Fake(), {"ssri": ["sertraline", "paroxetine"]}, ["ANORGASMIA", "LIBIDO DECREASED"])
        self.assertEqual(out["ssri"]["countries"], {"GB": {"reports": 5, "all_reports": 300},
                                                    "US": {"reports": 40, "all_reports": 4000}})
        self.assertEqual((out["ssri"]["reports"], out["ssri"]["all_reports"]), (50, 4500))
        self.assertIn('generic_name:"paroxetine" OR', calls[0]["search"])


if __name__ == "__main__":
    unittest.main()
