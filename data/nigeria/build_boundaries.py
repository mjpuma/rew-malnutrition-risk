"""Write lga_boundaries_north.geojson: simplified LGA polygons for northern Nigeria.

Source: GRID3 Nigeria local government area boundaries, as redistributed by geoBoundaries
(gbOpen NGA ADM1 and ADM2), licensed CC BY 4.0. Download the two simplified files:

  https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/NGA/ADM1/geoBoundaries-NGA-ADM1_simplified.geojson
  https://media.githubusercontent.com/media/wmgeolab/geoBoundaries/main/releaseData/gbOpen/NGA/ADM2/geoBoundaries-NGA-ADM2_simplified.geojson

then run from this folder:

  python build_boundaries.py ADM1.geojson ADM2.geojson

The ADM2 file carries no state, so each LGA is assigned to the state polygon that contains
an interior point of it. Every LGA in the IPC table must match exactly one polygon.
"""
import csv
import json
import re
import sys
from pathlib import Path

from shapely.geometry import mapping, shape

NORTH = {"Adamawa", "Borno", "Yobe", "Kaduna", "Katsina", "Kebbi", "Sokoto", "Zamfara", "Niger",
         "Kano", "Jigawa", "Bauchi", "Gombe", "Taraba", "Plateau", "Nasarawa", "Kwara", "Kogi",
         "Benue", "Abuja Federal Capital Territory"}
TOLERANCE = 0.01   # degrees; display only
DIGITS = 3


def _norm(s):
    return re.sub(r"[^a-z]", "", s.lower())


def _round(c):
    if isinstance(c, (list, tuple)) and c and isinstance(c[0], (int, float)):
        return [round(c[0], DIGITS), round(c[1], DIGITS)]
    return [_round(x) for x in c]


def main(adm1_path, adm2_path, table="ipc_amn_lga_nigeria_2026.csv",
         out="lga_boundaries_north.geojson"):
    here = Path(__file__).parent
    states = [(f["properties"]["shapeName"], shape(f["geometry"]).buffer(0))
              for f in json.load(open(adm1_path))["features"]]
    ipc = {(r["state"], _norm(r["grid3_name"])): r["lga_id"]
           for r in csv.DictReader(open(here / table))}

    feats, matched = [], set()
    for f in json.load(open(adm2_path))["features"]:
        g = shape(f["geometry"]).buffer(0)
        pt = g.representative_point()
        state = next((n for n, s in states if s.contains(pt)), None)
        if state not in NORTH:
            continue
        name = f["properties"]["shapeName"]
        lga_id = ipc.get((state, _norm(name)), "")
        if lga_id:
            assert lga_id not in matched, f"two polygons for {lga_id}"
            matched.add(lga_id)
        m = mapping(g.simplify(TOLERANCE, preserve_topology=True))
        feats.append({"type": "Feature",
                      "properties": {"state": state, "name": name, "lga_id": lga_id},
                      "geometry": {"type": m["type"], "coordinates": _round(m["coordinates"])}})

    missing = set(ipc.values()) - matched
    assert not missing, f"no polygon for: {sorted(missing)}"
    gj = {"type": "FeatureCollection",
          "attribution": "GRID3 Nigeria LGA boundaries via geoBoundaries, CC BY 4.0",
          "features": feats}
    s = json.dumps(gj, separators=(",", ":"))
    (here / out).write_text(s)
    print(f"wrote {out}: {len(feats)} LGAs, {len(matched)} matched to the IPC table, {len(s):,} bytes")


if __name__ == "__main__":
    main(*sys.argv[1:3])
