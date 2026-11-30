"""Build pssd_atlas/world.json, the country outlines behind the report's world map.

Input: Natural Earth 1:110m admin-0 countries (public domain), e.g.
https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson

    python tools/build_world.py ne_110m_admin_0_countries.geojson

Outlines are projected once here (Equal Earth, so areas are comparable) and stored as
SVG path strings keyed by ISO 3166-1 alpha-2 code, so the report needs no map library.
Only needs re-running to change the projection or resolution.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "pssd_atlas" / "world.json"
WIDTH = 1000
# Territories Natural Earth draws separately but that have no ISO code of their own.
MERGE = {"N. Cyprus": "CY", "Somaliland": "SO"}
RECODE = {"CN-TW": "TW"}
SKIP = {"AQ"}  # Antarctica: large, empty for every layer

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796
M = math.sqrt(3) / 2


def equal_earth(lon: float, lat: float) -> tuple[float, float]:
    lam, phi = math.radians(lon), math.radians(lat)
    th = math.asin(M * math.sin(phi))
    t2 = th * th
    t6 = t2 * t2 * t2
    x = lam * math.cos(th) / (M * (A1 + 3 * A2 * t2 + t6 * (7 * A3 + 9 * A4 * t2)))
    y = th * (A1 + A2 * t2 + t6 * (A3 + A4 * t2))
    return x, y


X_MAX = equal_earth(180, 0)[0]
Y_MAX = equal_earth(0, 90)[1]
SCALE = WIDTH / (2 * X_MAX)
HEIGHT = round(2 * Y_MAX * SCALE)


def ring_path(ring: list[list[float]]) -> str:
    pts, last = [], None
    for lon, lat in ring:
        x, y = equal_earth(lon, lat)
        p = (round((x + X_MAX) * SCALE, 1), round((Y_MAX - y) * SCALE, 1))
        if p != last:
            pts.append(p)
            last = p
    if len(pts) < 3:
        return ""
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in pts) + "Z"


def main(src: str) -> None:
    features = json.loads(Path(src).read_text(encoding="utf-8"))["features"]
    countries: dict[str, dict] = {}
    for f in features:
        props = f["properties"]
        iso = MERGE.get(props["NAME"]) or (props["ISO_A2"] if props["ISO_A2"] != "-99" else props["ISO_A2_EH"])
        iso = RECODE.get(iso, iso)
        if iso in SKIP or iso == "-99":
            continue
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        d = "".join(ring_path(ring) for poly in polys for ring in poly)
        entry = countries.setdefault(iso, {"iso": iso, "name": props["NAME"], "d": ""})
        if props["NAME"] not in MERGE:
            entry["name"] = props["NAME"]
        entry["d"] += d
    out = {"source": "Natural Earth 1:110m admin-0 countries (public domain), Equal Earth projection",
           "width": WIDTH, "height": HEIGHT, "countries": sorted(countries.values(), key=lambda c: c["iso"])}
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"{len(countries)} countries, {OUT.stat().st_size // 1024} KB -> {OUT}")


if __name__ == "__main__":
    main(sys.argv[1])
