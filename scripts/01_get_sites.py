"""Step 1: download energy-sector sites in Lagos State from OpenStreetMap (Overpass API)."""
import json, urllib.request, urllib.parse
from pathlib import Path

BBOX = "6.36,2.70,6.72,4.36"  # south, west, north, east (Lagos State)
QUERY = f"""
[out:json][timeout:120];
(
  nwr["power"~"^(plant|substation)$"]({BBOX});
  nwr["amenity"="fuel"]({BBOX});
  nwr["industrial"~"^(oil|fuel|depot|gas|tank_farm)$"]({BBOX});
  nwr["man_made"="storage_tank"]["content"~"oil|fuel|gas|petroleum|diesel"]({BBOX});
);
out center tags;
"""

def site_type(t):
    if t.get("power") == "plant": return "power_plant"
    if t.get("power") == "substation": return "substation"
    if t.get("amenity") == "fuel": return "fuel_station"
    return "depot_storage"

req = urllib.request.Request("https://overpass-api.de/api/interpreter",
                             data=urllib.parse.urlencode({"data": QUERY}).encode(),
                             headers={"User-Agent": "energy-climate-risk-research/1.0"})
els = json.load(urllib.request.urlopen(req, timeout=180))["elements"]

feats = []
for e in els:
    lat = e.get("lat", e.get("center", {}).get("lat"))
    lon = e.get("lon", e.get("center", {}).get("lon"))
    if lat is None: continue
    t = e.get("tags", {})
    feats.append({"type": "Feature",
                  "geometry": {"type": "Point", "coordinates": [lon, lat]},
                  "properties": {"osm_id": f"{e['type']}/{e['id']}", "type": site_type(t),
                                 "name": t.get("name", ""), "operator": t.get("operator", "")}})

out = Path(__file__).resolve().parent.parent / "data" / "osm" / "energy_sites.geojson"
out.write_text(json.dumps({"type": "FeatureCollection", "features": feats}, indent=1), encoding="utf-8")
from collections import Counter
print(len(feats), "sites:", dict(Counter(f["properties"]["type"] for f in feats)))
