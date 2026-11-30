"""Step 3: score each energy site 0-2 per hazard, sum (0-10), class A (low) to E (very high)."""
import json, pandas as pd
from pathlib import Path
root = Path(__file__).resolve().parent.parent
d = pd.read_csv(root/'data/gee/lagos_energy_hazards.csv')
d['dist_water_km'] = d['dist_water_km'].clip(upper=7.7)  # GEE search radius ~7.7 km
g = json.load(open(root/'data/osm/energy_sites.geojson', encoding='utf8'))['features']
meta = pd.DataFrame([{**x['properties'], 'lon': x['geometry']['coordinates'][0], 'lat': x['geometry']['coordinates'][1]} for x in g])
d = d.merge(meta[['osm_id', 'name', 'operator', 'lon', 'lat']], on='osm_id')

def band(v, hi, mid, higher_is_worse=True):
    if pd.isna(v): return 0
    if higher_is_worse: return 2 if v >= hi else 1 if v >= mid else 0
    return 2 if v < hi else 1 if v < mid else 0

d['s_heat'] = d.lst_c.apply(band, args=(34, 33))
d['s_rain'] = d.heavy_rain_days.apply(band, args=(2.5, 2.0))
d['s_low'] = d.elev_m.apply(band, args=(5, 10, False))
d['s_water'] = d.dist_water_km.apply(band, args=(1, 3, False))
d['s_flood'] = d.hand_m.apply(band, args=(2, 5, False))
d['score'] = d[['s_heat', 's_rain', 's_low', 's_water', 's_flood']].sum(axis=1)
d['risk_class'] = pd.cut(d.score, [-1, 1, 3, 5, 7, 10], labels=list('ABCDE'))
d.sort_values('score', ascending=False).to_csv(root/'results/site_scorecard.csv', index=False)

print(pd.crosstab(d.type, d.risk_class, margins=True).to_string())
print('\nHazard share of sites scoring 2 (high):')
for c in ['s_heat', 's_rain', 's_low', 's_water', 's_flood']: print(f'  {c}: {(d[c]==2).mean():.0%}')
print('\nNamed sites:')
print(d[d.name != ''][['name', 'type', 'score', 'risk_class', 'lst_c', 'elev_m', 'dist_water_km', 'hand_m']].sort_values('score', ascending=False).round(1).to_string(index=False))
