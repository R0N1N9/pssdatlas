"""The sentence reader: turn abstract sentences into (drug, relation, thing) statements.

This is a deliberately small rule-based reader, not a language model. It only
accepts a sentence when a recognised drug, a recognised effect word and a
recognised outcome or molecule appear close together in that order (or in the
matching passive form). It prefers missing a statement to inventing one. Every
statement keeps the exact sentence, so a reader can always check the label.
"""

from __future__ import annotations

import hashlib
import re

from .vocab import Vocabulary

SUBJECT_TYPES = {"drug", "class"}
OBJECT_TYPES = {"outcome", "molecule", "target"}

CONTEXT = {"core": "persistent", "related": "related", "adjacent": "on_treatment"}
TIER = {
    "rct": "rct", "clinical_trial": "trial", "observational": "observational",
    "case_report": "case", "animal": "animal", "systematic_review": "review",
    "review": "review", "commentary": "opinion", "other": "other",
}

UP = r"increas\w*|elevat\w*|rais(?:e|es|ed|ing)|enhanc\w*|up-?regulat\w*|stimulat\w*|boost\w*|restor\w*|normali[sz]\w*"
DOWN = (r"decreas\w*|reduc(?:e|es|ed|ing|tions?)|lower(?:s|ed|ing)|diminish\w*|suppress\w*|down-?regulat\w*|deplet\w*|"
        r"inhibit(?:s|ed|ing)?|block(?:s|ed|ing)?|attenuat\w*|impair\w*|blunt\w*")
GOOD = r"improv\w*|ameliorat\w*|alleviat\w*|reliev\w*|revers\w*|resolv\w*"
BAD = (r"worsen\w*|exacerbat\w*|caus(?:e|es|ed|ing)|induc(?:e|es|ed|ing)|produc(?:e|es|ed|ing)|"
       r"le(?:d|ads?|ading) to|result(?:s|ed|ing)? in|trigger\w*")
ASSOC = r"associated with|linked (?:to|with)|correlated with"
CUE = re.compile(rf"(?<![-\w])(?:(?P<up>{UP})|(?P<down>{DOWN})|(?P<good>{GOOD})|(?P<bad>{BAD})|(?P<assoc>{ASSOC}))\b", re.I)
PARTICIPLE = re.compile(rf"\b(?:(?P<up>{UP})|(?P<down>{DOWN})|(?P<good>{GOOD})|(?P<bad>{BAD}))\b", re.I)

NULL = re.compile(
    r"\b(?:no (?:significant |statistical(?:ly)? significant |clear |measurable )?(?:effects?|differences?|changes?|improvements?|benefits?|impact|association)"
    r"|(?:did|does|do|was|were) not (?:significantly )?(?:alter|affect|change|improve|differ|reduce|increase|decrease|associated|superior|better)\w*"
    r"|fail(?:s|ed)? to|not (?:significantly )?(?:associated|different|superior)|no better than|without (?:significant )?(?:effect|change|improvement))\b",
    re.I,
)
NEGATION = re.compile(r"\b(?:not(?! only)|no|never|neither|nor|without|lack of|absence of)\b", re.I)
# "SSRI-induced sexual dysfunction" names a condition; it is not a finding.
COMPOUND = re.compile(r"^(?:\)|\s*\([A-Z]+\))?[-\s/,]+(?:(?:and|or|/)\s*\w+[-\s]+)?(?:induced|associated|related|emergent|treatment[- ]emergent)\b(?:[\s,]+\S+){0,7}\s+$", re.I)
# "antidepressant response": the class word describes the next noun.
MODIFIER = re.compile(r"\s+(?:response|efficacy|effects?|action|activity|prescri\w+|class|era|trials?|stud(?:y|ies)|literature|users?|dose)\b", re.I)
# The effect word belongs to some other agent mentioned between the drug and it.
OTHER_ACTOR = re.compile(r"\b(?:an?|the|other|another|novel|new)\s+(?:\w+\s+)?(?:agents?|drugs?|compounds?|medications?|strateg\w+|approach\w*|interventions?|oil|extract)\b|\b(?:agents?|compounds?|drugs?) (?:that|which|known)\b", re.I)
DISPUTED = re.compile(r"\b(?:no (?:published |known |prior )?(?:reports?|evidence|cases|data)|contested|controvers\w+|debated|poorly (?:quantified|understood))\b", re.I)
# After "associated with", these words mean the drug did comparatively well, which is not an effect.
FAVOURABLE = re.compile(r"\b(?:low(?:er|est)?|less|fewer|few|similar|comparable|minimal|reduced|decreased|placebo-level|no)\b", re.I)
COMPARED = re.compile(r"^.{0,60}?\b(?:than|compared (?:to|with)|relative to|versus|vs\.?)\s+(?!placebo|baseline|control|vehicle|sham)", re.I)
PROCESS = re.compile(r"\b(?:conversion|metabolism|reuptake|uptake|binding|transport) of\s+(?:\w+\s+){0,2}$", re.I)
BREAK = re.compile(r";|\b(?:but|whereas|while|although|however|though|unlike|except|rather than)\b", re.I)
HEDGE = re.compile(r"\b(?:may|might|could|can|hypothes\w+|suggest\w*|propos\w+|possibl\w+|putative|potential\w*|appears?|seems?|speculat\w+|theor\w+|thought to|believed to|unclear|unknown|would|should)\b", re.I)
AIM = re.compile(r"\b(?:to (?:investigate|evaluate|examine|assess|determine|explore|test|compare|study|review|describe)|aim(?:s|ed)?\b|whether|objective|purpose of)\b", re.I)
# A drug named just after one of these is a comparator or was being stopped, not the actor.
NOT_ACTOR = re.compile(
    r"(?:compared (?:with|to)|versus|vs\.?|than|unlike|switch\w* from|discontinu\w+(?: of)?|cessation of|"
    r"withdraw\w+ (?:of|from)|stopp\w+|taper\w+(?: of)?|induced by|caused by|due to|secondary to|treated with|taking|receiving|"
    r"on|to|with|dose of|doses of|who use|using|after|following|during|from|plus|and not|but not|not)\s+(?:an?\s+|the\s+|their\s+)?$",
    re.I,
)
COORD = re.compile(r"^\s*(?:,|/|\band\b|\bor\b|\bnor\b|\bas well as\b|\s|\(|\)|\d+(?:\.\d+)?\s*mg(?:/day)?)*$", re.I)
PERSIST = re.compile(
    r"\b(?:persist\w*|endur\w*|continu\w*|remain\w*|last(?:s|ed|ing)?|unresolved|did not (?:resolve|remit))\b"
    r".{0,60}?\b(?:after|following|despite|beyond)\b.{0,40}?\b(?:discontinu\w+|stopp\w+|cessation|withdraw\w+|treatment (?:had )?ended)",
    re.I,
)
PASSIVE = re.compile(
    rf"^\s*(?:was|were|is|are|has been|have been)\s+(?:(?:significantly|markedly|substantially|not)\s+)*"
    rf"(?P<verb>\w+(?:ed|en))\s+(?:by|with|after|following|during)\s+(?:(?:treatment|administration|use|exposure)\s+(?:with|of|to)\s+)?(?:\w+\s+){{0,2}}$",
    re.I,
)
SECTION = re.compile(r"^(?P<label>[A-Z][A-Z /&-]{3,40}):\s*")
FINDING_SECTIONS = ("RESULT", "FINDING", "CONCLUSION", "INTERPRETATION", "OUTCOME", "DISCUSSION", "CASE", "SUMMARY")
ABBREV = re.compile(r"\b(?:vs|e\.g|i\.e|et al|approx|Fig|Dr|no|resp)\.$", re.I)

STUDY_VERB = re.compile(r"\b(?:we|study|trial|was|were) (?:\w+ )?(?:investigated|examined|evaluated|assessed|explored|tested)\b", re.I)

MAX_CUE_TO_OBJECT = 48
MAX_SUBJECT_TO_CUE = 90


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def split_sentences(abstract: str) -> list[tuple[str, str]]:
    """Return (section label, sentence) pairs; the label is '' for unstructured abstracts."""
    text = normalize(abstract)
    pieces, start = [], 0
    for m in re.finditer(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])", text):
        chunk = text[start:m.start()]
        if ABBREV.search(chunk) or re.search(r"\b[A-Z]\.$", chunk):
            continue
        pieces.append(chunk)
        start = m.end()
    pieces.append(text[start:])
    out, section = [], ""
    for piece in pieces:
        label = SECTION.match(piece)
        if label:
            section = label.group("label")
            piece = piece[label.end():]
        if len(piece) >= 30:
            out.append((section, piece))
    return out


def _cue_kind(m: re.Match) -> str:
    return next(k for k, v in m.groupdict().items() if v)


def _relation(kind: str, obj_type: str, polarity: str, null: bool) -> str | None:
    """Translate an effect word into what it means for the thing it acts on."""
    if obj_type == "outcome":
        if kind == "assoc" and polarity != "bad":
            return None
        if null:
            return "no_effect"
        if kind == "good":
            return "improves"
        if kind == "up":
            return "improves" if polarity == "good" else "worsens"
        if kind == "down":
            return "worsens" if polarity == "good" else "improves"
        if kind in ("bad", "assoc"):
            return "worsens" if polarity == "bad" else None
        return None
    if kind not in ("up", "down"):
        return None
    if null:
        return "no_effect"
    return "increases" if kind == "up" else "decreases"


def _inside_closed_parens(sentence: str, mention: dict, before: int) -> bool:
    """True if the mention sits in a bracketed aside that closes before `before`."""
    head = sentence[:mention["start"]]
    return head.count("(") > head.count(")") and ")" in sentence[mention["end"]:before]


def _actors(mentions: list[dict], sentence: str, before: int) -> list[dict]:
    """The drug nearest before position `before`, plus any drugs listed alongside it."""
    subjects = [m for m in mentions if m["ent"].type in SUBJECT_TYPES and m["end"] <= before]
    if not subjects:
        return []
    nearest = subjects[-1]
    gap = sentence[nearest["end"]:before]
    if len(gap) > MAX_SUBJECT_TO_CUE or BREAK.search(gap) or OTHER_ACTOR.search(gap):
        return []
    # A different kind of entity sitting between drug and effect word usually
    # means the effect word belongs to that entity, not the drug.
    if any(m["ent"].type in OBJECT_TYPES and nearest["end"] <= m["start"] and m["end"] <= before for m in mentions):
        return []
    group = [nearest]
    for prev in reversed(subjects[:-1]):
        if COORD.match(sentence[prev["end"]:group[-1]["start"]]):
            group.append(prev)
        else:
            break
    if any(NOT_ACTOR.search(sentence[:m["start"]]) or _inside_closed_parens(sentence, m, before) for m in group):
        return []
    first = min(m["start"] for m in group)
    if re.search(r"\bcombin\w+\b", sentence[max(0, first - 60):first], re.I):
        return []  # "the combination of A and B improved ..." says nothing about B alone
    return group


def _label_only(mentions: list[dict], sentence: str) -> list[dict]:
    """Drop drug mentions that only name something ("SSRI-induced ...", "antidepressant response")."""
    for i, m in enumerate(mentions):
        if m["ent"].type not in SUBJECT_TYPES:
            continue
        tail = sentence[m["end"]:]
        nxt = mentions[i + 1] if i + 1 < len(mentions) else None
        if re.match(r"-(?!treat)", tail) or MODIFIER.match(tail):
            m["label_only"] = True
        elif m["ent"].type == "class" and nxt and nxt["ent"].type == "drug" and not sentence[m["end"]:nxt["start"]].strip():
            m["label_only"] = True  # "the antidepressant agomelatine"
        for obj in (o for o in mentions if o["ent"].type == "outcome" and o["start"] >= m["end"]):
            if COMPOUND.match(sentence[m["end"]:obj["start"]]):
                m["label_only"] = True
                obj["phrase_start"] = min(m["start"], obj.get("phrase_start", obj["start"]))
    return [m for m in mentions if not m.get("label_only")]


def read_sentence(sentence: str, vocab: Vocabulary) -> list[dict]:
    """Extract zero or more statements from one sentence."""
    if sentence.endswith("?") or AIM.search(sentence[:120]) or STUDY_VERB.search(sentence):
        return []
    mentions = vocab.find(sentence)
    if not any(m["ent"].type in SUBJECT_TYPES for m in mentions):
        return []
    hedged = bool(HEDGE.search(sentence))
    mentions = _label_only(mentions, sentence)
    drugs = [m for m in mentions if m["ent"].type in SUBJECT_TYPES]
    found: dict[tuple[str, str], dict] = {}

    def emit(subj: dict, obj: dict, relation: str) -> None:
        key = (subj["ent"].id, obj["ent"].id)
        found.setdefault(key, {
            "subject": subj["ent"].id, "object": obj["ent"].id, "relation": relation,
            "hedged": hedged, "spans": [[subj["start"], subj["end"]], [obj["start"], obj["end"]]],
        })

    # "<problem> persisted after stopping <drug>": the statement PSSD research cares about most.
    persists = PERSIST.search(sentence)
    persist_object = None
    if persists and drugs and not DISPUTED.search(sentence):
        problems = [m for m in mentions if m["ent"].type == "outcome" and m["polarity"] == "bad"]
        inside = [m for m in problems if persists.start() <= m["start"] <= persists.end() + 40]
        earlier = [m for m in problems if m["end"] <= persists.start()]
        persist_object = inside[0] if inside else (earlier[-1] if earlier else None)
        if persist_object:
            after = [d for d in drugs if persists.start() <= d["start"] <= persists.end() + 60]
            before = [d for d in drugs if d["end"] <= persists.start()]
            for d in after or before[-1:]:
                emit(d, persist_object, "persists_after")

    for obj in (m for m in mentions if m["ent"].type in OBJECT_TYPES and m is not persist_object):
        # Active: "<drug> ... <effect word> ... <thing>"
        anchor = obj.get("phrase_start", obj["start"])
        window = sentence[max(0, anchor - MAX_CUE_TO_OBJECT):anchor]
        offset = anchor - len(window)
        cues = [c for c in CUE.finditer(window) if not BREAK.search(window[c.end():])]
        if cues and not PROCESS.search(sentence[:obj["start"]]):
            cue = cues[-1]
            kind = _cue_kind(cue)
            cue_start = offset + cue.start()
            between = sentence[cue_start + len(cue.group()):anchor]
            lead = sentence[max(0, cue_start - 22):cue_start]
            favourable = bool(FAVOURABLE.search(between)) or (kind == "assoc" and bool(FAVOURABLE.search(lead)))
            crowded = any(
                m is not obj and m["ent"].type in OBJECT_TYPES and cue_start <= m["start"] < anchor
                for m in mentions
            )
            skip = (
                crowded
                or (kind == "assoc" and favourable)
                or re.search(r"\bthan\b", between, re.I)
                or (kind in ("up", "down", "assoc") and COMPARED.match(sentence[obj["end"]:]))
            )
            actors = [] if skip else _actors(mentions, sentence, cue_start)
            if actors:
                first = min(a["start"] for a in actors)
                span = sentence[max(0, first - 12):obj["end"]] + sentence[obj["end"]:obj["end"] + 55]
                null = bool(NULL.search(span)) or bool(NEGATION.search(
                    sentence[max(max(a["end"] for a in actors), cue_start - 30):cue_start] + " " + between
                )) or bool(re.search(r"\bneither\b", sentence[:first], re.I))
                if kind == "bad" and favourable and obj["polarity"] == "bad":
                    relation = "improves"  # "resulted in less sexual dysfunction"
                else:
                    relation = _relation(kind, obj["ent"].type, obj["polarity"], null)
                # A sentence that also reports "no difference" somewhere else is too mixed to label.
                if relation and relation != "no_effect" and NULL.search(sentence):
                    relation = None
                if relation:
                    for a in actors:
                        emit(a, obj, relation)
                    continue

        # Passive: "<thing> was <effect word>ed by <drug>"
        for subj in (d for d in drugs if d["start"] > obj["end"]):
            passive = PASSIVE.match(sentence[obj["end"]:subj["start"]])
            if not passive:
                continue
            verb = PARTICIPLE.fullmatch(passive.group("verb"))
            if not verb:
                continue
            null = bool(re.search(r"\bnot\b", passive.group(0), re.I))
            relation = _relation(_cue_kind(verb), obj["ent"].type, obj["polarity"], null)
            if relation:
                emit(subj, obj, relation)
            break
    return list(found.values())


def read_paper(paper: dict, vocab: Vocabulary) -> list[dict]:
    """All statements from one paper's abstract, each with its exact sentence."""
    sentences = split_sentences(paper.get("abstract") or "")
    structured = any(section for section, _ in sentences)
    claims = []
    for section, sentence in sentences:
        if structured and not section.upper().startswith(FINDING_SECTIONS):
            continue
        for c in read_sentence(sentence, vocab):
            digest = hashlib.sha256(f"{paper['id']}|{c['subject']}|{c['object']}|{sentence}".encode()).hexdigest()[:12]
            claims.append({
                **c,
                "id": f"s{digest}",
                "paper": paper["id"],
                "quote": sentence,
                "tier": TIER.get(paper.get("study_type") or "other", "other"),
                "context": CONTEXT.get(paper.get("scope") or "adjacent", "on_treatment"),
            })
    return claims
