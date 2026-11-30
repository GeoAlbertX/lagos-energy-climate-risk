"""Builds gee/02_hazards.js with the OSM sites embedded."""
import json
from pathlib import Path
root = Path(__file__).resolve().parent.parent
f = json.load(open(root/'data/osm/energy_sites.geojson', encoding='utf8'))['features']
pts = ','.join(f"[{x['geometry']['coordinates'][0]:.5f},{x['geometry']['coordinates'][1]:.5f},'{x['properties']['osm_id']}','{x['properties']['type']}']" for x in f)
js = f"""// LAGOS ENERGY CLIMATE RISK - STEP 2: hazard values at each energy site
// Paste into the Earth Engine Code Editor and click Run. Then click RUN on the task in the Tasks tab.

var RAW = [{pts}];
var sites = ee.FeatureCollection(RAW.map(function(r) {{
  return ee.Feature(ee.Geometry.Point([r[0], r[1]]), {{osm_id: r[2], type: r[3]}});
}}));
var lagos = ee.Geometry.Rectangle([2.70, 6.36, 4.36, 6.72]);

// 1. HEAT: mean daytime land-surface temperature, hot season (Jan-Mar), 2019-2024, deg C (MODIS 1 km)
var lst = ee.ImageCollection('MODIS/061/MOD11A2')
  .filter(ee.Filter.date('2019-01-01', '2024-12-31'))
  .filter(ee.Filter.calendarRange(1, 3, 'month'))
  .select('LST_Day_1km').mean().multiply(0.02).subtract(273.15).rename('lst_c');

// 2. EXTREME RAIN: average days per year with >= 50 mm (CHIRPS, 1995-2024)
var heavy = ee.ImageCollection('UCSB-CHG/CHIRPS/DAILY')
  .filter(ee.Filter.date('1995-01-01', '2025-01-01'))
  .map(function(i) {{ return i.gte(50); }})
  .sum().divide(30).rename('heavy_rain_days');

// 3. LOW-LYING / COASTAL: elevation (Copernicus DEM 30 m) and distance to open water (km, capped near 7.7 km)
var dem = ee.ImageCollection('COPERNICUS/DEM/GLO30').select('DEM').mosaic().rename('elev_m');
var water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').gte(75).unmask(0);
var distWater = water
  .fastDistanceTransform(256).sqrt().multiply(ee.Image.pixelArea().sqrt()).divide(1000)
  .rename('dist_water_km');

// 4. FLOOD-PRONE TERRAIN: height above nearest drainage (MERIT Hydro, m)
var hand = ee.Image('MERIT/Hydro/v1_0_1').select('hnd').rename('hand_m');

var hazards = lst.addBands(heavy).addBands(dem).addBands(distWater).addBands(hand);

var table = hazards.reduceRegions({{collection: sites, reducer: ee.Reducer.first(), scale: 30, tileScale: 4}});
print('Sites:', sites.size());
print('First 3 rows:', table.limit(3));

Export.table.toDrive({{
  collection: table, description: 'lagos_energy_hazards', folder: 'lagos_energy',
  fileFormat: 'CSV', selectors: ['osm_id', 'type', 'lst_c', 'heavy_rain_days', 'elev_m', 'dist_water_km', 'hand_m']
}});

Map.centerObject(lagos, 10);
Map.addLayer(lst.clip(lagos), {{min: 28, max: 40, palette: ['blue', 'yellow', 'red']}}, 'Hot-season LST (C)');
Map.addLayer(hand.clip(lagos), {{min: 0, max: 15, palette: ['red', 'yellow', 'white']}}, 'HAND (m)', false);
Map.addLayer(sites, {{color: 'black'}}, 'Energy sites');
"""
(root/'gee/02_hazards.js').write_text(js, encoding='utf-8')
print(len(f), 'sites embedded;', len(js), 'chars')
