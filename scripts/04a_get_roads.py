"""Step 4a: download main roads (motorway to tertiary) in Lagos State from OSM."""
import json, urllib.request, urllib.parse
from pathlib import Path
BBOX = "6.36,2.70,6.72,4.36"
Q = f'[out:json][timeout:300];way["highway"~"^(motorway|trunk|primary|secondary|tertiary)(_link)?$"]({BBOX});out geom tags;'
req = urllib.request.Request("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": Q}).encode(),
                             headers={"User-Agent": "energy-climate-risk-research/1.0"})
els = json.load(urllib.request.urlopen(req, timeout=400))["elements"]
roads = [{"id": e["id"], "highway": e["tags"].get("highway"), "name": e["tags"].get("name", ""),
          "oneway": e["tags"].get("oneway", "no"), "coords": [[p["lon"], p["lat"]] for p in e["geometry"]]} for e in els]
out = Path(__file__).resolve().parent.parent / "data/osm/roads_main.json"
out.write_text(json.dumps(roads), encoding="utf-8")
print(len(roads), "road ways saved")
