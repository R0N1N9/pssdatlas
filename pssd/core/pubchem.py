"""PubChem PUG REST: look up a compound's CID and SMILES by name."""

from __future__ import annotations

import urllib.parse

from .http import Client, HttpError

BASE = "https://pubchem.ncbi.nlm.nih.gov/rest/pug"


def smiles(client: Client, name: str) -> tuple[int, str] | None:
    """(CID, SMILES) for a compound name, or None if PubChem does not know it."""
    url = f"{BASE}/compound/name/{urllib.parse.quote(name)}/property/CanonicalSMILES,ConnectivitySMILES/JSON"
    try:
        props = client.get_json(url)["PropertyTable"]["Properties"][0]
    except (HttpError, KeyError, IndexError):
        return None
    smi = props.get("CanonicalSMILES") or props.get("ConnectivitySMILES") or props.get("SMILES")
    return (int(props["CID"]), str(smi)) if smi else None
