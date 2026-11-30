"""Countries: recognising them in free text, and counting adverse-event reports by country.

The world map draws three layers, each with a different meaning:

- adverse-event reports: FAERS reports of sexual dysfunction by the country where the
  event occurred (openFDA ``occurcountry``), for the drugs in a view;
- research: papers with at least one author affiliated in the country (PubMed);
- trials: registered studies with a site in the country (ClinicalTrials.gov).

None of them measures where PSSD occurs. They show where it is reported, studied and trialled.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache

from .http import Client

# ISO 3166-1 alpha-2 code, then the names and spellings used in affiliations and registries.
# The first name is the display name. Matching is case-insensitive except for all-caps entries.
_TABLE = """
AF Afghanistan
AL Albania
DZ Algeria
AD Andorra
AO Angola
AG Antigua and Barbuda
AR Argentina
AM Armenia
AU Australia|New South Wales
AT Austria
AZ Azerbaijan
BS Bahamas
BH Bahrain
BD Bangladesh
BB Barbados
BY Belarus
BE Belgium
BZ Belize
BJ Benin
BT Bhutan
BO Bolivia
BA Bosnia and Herzegovina|Bosnia
BW Botswana
BR Brazil|Brasil
BN Brunei
BG Bulgaria
BF Burkina Faso
BI Burundi
KH Cambodia
CM Cameroon
CA Canada
CV Cape Verde|Cabo Verde
CF Central African Republic
TD Chad
CL Chile
CN China|P.R. China|PR China|People's Republic of China
CO Colombia
KM Comoros
CG Republic of the Congo|Congo
CD Democratic Republic of the Congo|DR Congo|Congo, The Democratic Republic of the
CR Costa Rica
CI Côte d'Ivoire|Cote d'Ivoire|Ivory Coast
HR Croatia
CU Cuba
CY Cyprus
CZ Czechia|Czech Republic
DK Denmark
DJ Djibouti
DM Dominica
DO Dominican Republic
EC Ecuador
EG Egypt
SV El Salvador
GQ Equatorial Guinea
ER Eritrea
FK Falkland Islands
EE Estonia
SZ Eswatini|Swaziland
ET Ethiopia
FJ Fiji
FI Finland
FR France
TF French Southern Territories
GA Gabon
GM Gambia
GE Georgia
DE Germany|Deutschland
GH Ghana
GR Greece
GL Greenland
GD Grenada
GT Guatemala
GN Guinea
GW Guinea-Bissau
GY Guyana
HT Haiti
HN Honduras
HK Hong Kong
HU Hungary
IS Iceland
IN India
ID Indonesia
IR Iran|Iran, Islamic Republic of
IQ Iraq
IE Ireland|Republic of Ireland
IL Israel
IT Italy|Italia
JM Jamaica
JP Japan
JO Jordan
KZ Kazakhstan
KE Kenya
KI Kiribati
KP North Korea|Democratic People's Republic of Korea|Korea, Democratic People's Republic of
KR South Korea|Republic of Korea|Korea, Republic of|Korea
XK Kosovo
KW Kuwait
KG Kyrgyzstan
LA Laos|Lao People's Democratic Republic
LV Latvia
LB Lebanon
LS Lesotho
LR Liberia
LY Libya
LI Liechtenstein
LT Lithuania
LU Luxembourg
MO Macau|Macao
MG Madagascar
MW Malawi
MY Malaysia
MV Maldives
ML Mali
MT Malta
MR Mauritania
MU Mauritius
MX Mexico|México
MD Moldova|Moldova, Republic of
MC Monaco
MN Mongolia
ME Montenegro
MA Morocco
MZ Mozambique
MM Myanmar|Burma
NA Namibia
NP Nepal
NL Netherlands|The Netherlands|Holland
NC New Caledonia
NZ New Zealand
NI Nicaragua
NE Niger
NG Nigeria
MK North Macedonia|Macedonia
NO Norway
OM Oman
PK Pakistan
PS Palestine|Palestinian Territory|State of Palestine
PA Panama
PG Papua New Guinea
PY Paraguay
PE Peru
PH Philippines
PL Poland
PT Portugal
PR Puerto Rico
QA Qatar
RO Romania
RU Russia|Russian Federation
RW Rwanda
SA Saudi Arabia
SN Senegal
RS Serbia
SC Seychelles
SL Sierra Leone
SG Singapore
SK Slovakia|Slovak Republic
SI Slovenia
SB Solomon Islands
SO Somalia
ZA South Africa
SS South Sudan
ES Spain|España
LK Sri Lanka
SD Sudan
SR Suriname
SE Sweden
CH Switzerland
SY Syria|Syrian Arab Republic
TW Taiwan
TJ Tajikistan
TZ Tanzania|Tanzania, United Republic of
TH Thailand
TL Timor-Leste|East Timor
TG Togo
TT Trinidad and Tobago
TN Tunisia
TR Türkiye|Turkey|Turkiye
TM Turkmenistan
UG Uganda
UA Ukraine
AE United Arab Emirates|UAE
GB United Kingdom|UK|U.K.|England|Scotland|Wales|Northern Ireland|Great Britain
US United States|USA|U.S.A.|United States of America|US
UY Uruguay
UZ Uzbekistan
VU Vanuatu
VE Venezuela
VN Vietnam|Viet Nam
EH Western Sahara
YE Yemen
ZM Zambia
ZW Zimbabwe
"""

# US affiliations that omit the country: "Boston, MA 02115" or a spelled-out state.
_US_STATES = ("Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Hawaii|Idaho|"
              "Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|"
              "Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|"
              "North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|"
              "South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming")
_US_FALLBACK = re.compile(rf"\b(?:{_US_STATES})\b|,\s*[A-Z]{{2}}\s+\d{{5}}(?:-\d{{4}})?\b")

NAMES: dict[str, str] = {}
_ALIASES: dict[str, str] = {}
for _line in _TABLE.strip().splitlines():
    _iso, _names = _line.split(" ", 1)
    _all = _names.split("|")
    NAMES[_iso] = _all[0]
    for _n in _all:
        _ALIASES[_n] = _iso


@lru_cache(maxsize=1)
def _pattern() -> re.Pattern:
    # Longest names first, so "Papua New Guinea" wins over "Guinea" and "Northern Ireland" over "Ireland".
    parts = []
    for name in sorted(_ALIASES, key=len, reverse=True):
        esc = re.escape(name)
        # All-caps short forms (US, UK, UAE) must match case; full names match any case.
        parts.append(esc if name.isupper() or "." in name else f"(?i:{esc})")
    # Not part of a longer word, and not "New Mexico" / "New South Wales" / "Georgia, USA" style US places.
    return re.compile(r"(?<![\w.])(?<!New )(" + "|".join(parts) + r")(?![\w])")


_REGIONS = {
    "CA": "Ontario|Quebec|Québec|Alberta|British Columbia|Manitoba|Saskatchewan|Nova Scotia|New Brunswick|Newfoundland",
    "AU": "Queensland|Tasmania|Western Australia|South Australia|Australian Capital Territory",
}
_REGION = re.compile("|".join(rf"(?P<{iso}>\b(?:{names})\b)" for iso, names in _REGIONS.items()))
_EMAIL_TLD = re.compile(r"@[\w.-]+\.([a-z]{2,3})\b", re.IGNORECASE)
_GEORGIA_COUNTRY = re.compile(r"\b(?:Tbilisi|Batumi|Kutaisi)\b", re.IGNORECASE)


def find_countries(text: str) -> list[str]:
    """ISO codes of countries named in an affiliation, last mention first (affiliations end with the country)."""
    if not text:
        return []
    found = [_ALIASES.get(m.group(1)) or _lookup_ci(m.group(1)) for m in _pattern().finditer(text)]
    # "Medical College of Georgia", "Atlanta, Georgia": the US state, unless a Georgian city is named.
    found = [("GE" if _GEORGIA_COUNTRY.search(text) else "US") if c == "GE" else c for c in found if c]
    if not found:
        found = _fallback(text)
    return list(dict.fromkeys(reversed(found)))


def _fallback(text: str) -> list[str]:
    """Affiliations that name no country: a province or state, a US zip code, or the e-mail domain."""
    m = _REGION.search(text)
    if m:
        return [m.lastgroup]
    if _US_FALLBACK.search(text):
        return ["US"]
    m = _EMAIL_TLD.search(text)
    if m:
        tld = m.group(1).upper()
        tld = {"UK": "GB", "EDU": "US"}.get(tld, tld)
        if tld in NAMES:
            return [tld]
    return []


def affiliation_country(text: str) -> str | None:
    """The country an affiliation string is in: the last country it names."""
    found = find_countries(text)
    return found[0] if found else None


@lru_cache(maxsize=None)
def _lookup_ci(name: str) -> str | None:
    low = name.lower()
    for k, v in _ALIASES.items():
        if k.lower() == low:
            return v
    return None


def country_code(name: str) -> str | None:
    """ISO code for a whole country name as registries and databases write it ('Korea, Republic of', 'GB')."""
    name = " ".join((name or "").split())
    if not name:
        return None
    if len(name) == 2 and name.upper() in NAMES:
        return name.upper()
    return _ALIASES.get(name) or _lookup_ci(name) or affiliation_country(name)


# ---- FAERS reports by country ------------------------------------------------------

BASE = "https://api.fda.gov/drug/event.json"
COUNTRY_FIELDS = ("occurcountry.exact", "occurcountry")


def _count_by(client: Client, search: str) -> dict[str, int]:
    """Report counts per country of occurrence for an openFDA search."""
    last = None
    for field in COUNTRY_FIELDS:
        body = client.get(BASE, {"search": search, "count": field, "limit": 1000}, ok_statuses=(400, 404))
        data = json.loads(body)
        if "error" not in data:
            out: dict[str, int] = {}
            for row in data.get("results", []):
                iso = country_code(str(row.get("term", "")))
                if iso:
                    out[iso] = out.get(iso, 0) + row["count"]
            return out
        if data["error"].get("code") == "NOT_FOUND":
            return {}
        last = data["error"]
    raise RuntimeError(f"openFDA country count failed for {search[:80]!r}: {last}")


def _total(client: Client, search: str) -> int:
    body = client.get(BASE, {"search": search, "limit": 1}, ok_statuses=(404,))
    data = json.loads(body)
    return 0 if "error" in data else data["meta"]["results"]["total"]


def reports_by_country(client: Client, groups: dict[str, list[str]], composite: list[str],
                       field: str = "patient.drug.openfda.generic_name",
                       reaction_field: str = "patient.reaction.reactionmeddrapt.exact") -> dict:
    """For each group of drugs: sexual-dysfunction reports and all reports, per country of occurrence."""
    reaction = "(" + " OR ".join(f'{reaction_field}:"{t}"' for t in composite) + ")"
    out = {}
    for gid, drugs in groups.items():
        drug = "(" + " OR ".join(f'{field}:"{d}"' for d in sorted(drugs)) + ")"
        sexual, every = f"{drug} AND {reaction}", drug
        cases, totals = _count_by(client, sexual), _count_by(client, every)
        out[gid] = {
            "countries": {iso: {"reports": cases.get(iso, 0), "all_reports": totals[iso]} for iso in sorted(totals)},
            "reports": _total(client, sexual),          # including reports with no country
            "all_reports": _total(client, every),
        }
    return out
