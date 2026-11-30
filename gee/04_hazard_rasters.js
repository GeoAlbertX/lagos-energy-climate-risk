// LAGOS ENERGY CLIMATE RISK - STEP 4: export flood-prone terrain rasters for the road analysis
// Paste into a new script (name: lagos_energy_step4_rasters), click Run, then RUN the task in the Tasks tab.

var lagos = ee.Geometry.Rectangle([2.70, 6.36, 4.36, 6.72]);
var hand = ee.Image('MERIT/Hydro/v1_0_1').select('hnd').rename('hand_m');
var dem = ee.ImageCollection('COPERNICUS/DEM/GLO30').select('DEM').mosaic().rename('elev_m');
var img = hand.addBands(dem).toFloat().clip(lagos);

Map.centerObject(lagos, 10);
Map.addLayer(hand.clip(lagos), {min: 0, max: 15, palette: ['red', 'yellow', 'white']}, 'HAND (m)');

Export.image.toDrive({
  image: img, description: 'lagos_energy_terrain', folder: 'lagos_energy',
  region: lagos, scale: 30, crs: 'EPSG:4326', maxPixels: 1e10
});
