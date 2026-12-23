"""Step 6: add the LGA (area) to each scored site and write files for the
Streamlit dashboard (dashboard/sites.csv) and ArcGIS Online (results/arcgis/).

LGA boundaries: geoBoundaries Nigeria ADM2 (CC BY 4.0). Pass its path as the
first argument, e.g.  python scripts/06_dashboard_data.py path/to/nga_adm2.geojson
"""
import sys
from pathlib import Path
import pandas as pd
import geopandas as gpd

OGUN = {'Ado Odo/Ota', 'Shagamu', 'Ifo', 'Yewa South', 'Obafemi Owode', 'Ikenne', 'Remo North'}
root = Path(__file__).resolve().parent.parent
lga_path = sys.argv[1] if len(sys.argv) > 1 else root / 'data/admin/nga_adm2.geojson'

d = pd.read_csv(root / 'results/site_scorecard.csv')
sites = gpd.GeoDataFrame(d, geometry=gpd.points_from_xy(d.lon, d.lat), crs=4326)
lga = gpd.read_file(lga_path)[['shapeName', 'geometry']].rename(columns={'shapeName': 'lga'}).to_crs(4326)

# Sites inside an LGA get its name; sites just outside (e.g. on the coast line) take the nearest LGA.
j = gpd.sjoin_nearest(sites.to_crs(32631), lga.to_crs(32631), how='left', distance_col='lga_dist_m')
j = j[~j.index.duplicated()].to_crs(4326)

nice = {'fuel_station': 'Fuel station', 'depot_storage': 'Depot / storage', 'power_plant': 'Power plant',
        'substation': 'Substation'}
out = pd.DataFrame({
    'osm_id': j.osm_id,
    'name': j['name'].fillna(''),
    'operator': j['operator'].fillna(''),
    'site_type': j['type'].map(nice).fillna(j['type']),
    'lga': j.lga.where(~j.lga.isin(OGUN), j.lga + ' (Ogun)'),
    'risk_class': j.risk_class,
    'score': j.score,
    's_heat': j.s_heat, 's_rain': j.s_rain, 's_low': j.s_low, 's_water': j.s_water, 's_flood': j.s_flood,
    'lst_c': j.lst_c.round(1), 'heavy_rain_days': j.heavy_rain_days.round(2), 'elev_m': j.elev_m.round(1),
    'dist_water_km': j.dist_water_km.round(2), 'hand_m': j.hand_m.round(1),
    'lon': j.lon, 'lat': j.lat,
})

(root / 'dashboard').mkdir(exist_ok=True)
out.to_csv(root / 'dashboard/sites.csv', index=False)

arc = root / 'results/arcgis'
arc.mkdir(parents=True, exist_ok=True)
out.to_csv(arc / 'lagos_energy_sites_risk.csv', index=False)
gpd.GeoDataFrame(out, geometry=gpd.points_from_xy(out.lon, out.lat), crs=4326).to_file(
    arc / 'lagos_energy_sites_risk.geojson', driver='GeoJSON')

print(len(out), 'sites;', out.lga.nunique(), 'LGAs;', int((j.lga_dist_m > 0).sum()), 'snapped to nearest LGA')
print(pd.crosstab(out.site_type, out.risk_class, margins=True).to_string())
print(out.lga.value_counts().to_string())
