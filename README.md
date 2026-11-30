# Climate-Risk Screening of Energy Supply Sites and Delivery Routes in Lagos: A Geospatial Prototype for Procurement Decisions

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24686938.svg)](https://doi.org/10.5281/zenodo.24686938)

Which energy-sector sites and supply routes in Lagos are exposed to climate hazards, and what should procurement teams ask of suppliers as a result? This prototype screens 509 energy sites and the main-road delivery network of Lagos State with open satellite and map data. It then turns the results into supplier pre-qualification and contract recommendations.

## Key findings
- **68 of 509 sites (13 %) are high or very high climate risk** (class D–E of A–E). **20 of 22 fuel depots and storage sites score C or worse**, so the supply hubs are the most exposed part of the chain.
- Very high risk: **Egbin Thermal Power Station, the AES Barge and Ikoyi Substation**. All three are below 3.5 m elevation and within 1 km of water.
- With 9 % of main roads (329 km of the lowest-lying road) closed, **84 of 388 fuel stations (22 %) are cut off from every depot** and 54 are delayed (median +23 min). In a severe scenario (15 % closed), 151 stations (39 %) are cut off.
- The cut-offs cluster on **Lagos Island, Victoria Island and Lekki**. The weak link is the low-lying first kilometres out of the depots.

![Site risk](results/figures/fig1_site_risk.png)
![Route disruption](results/figures/fig2_route_disruption.png)

**Procurement brief:** [`results/procurement_brief.md`](results/procurement_brief.md). It recommends climate-risk criteria in supplier pre-qualification, depot diversification, buffer stock, seasonal delivery-time clauses, objective flood force-majeure triggers and yearly re-screening.

## Method
| Step | What | Files |
|---|---|---|
| 1 | Energy sites from OpenStreetMap: 388 fuel stations, 54 substations, 45 power plants, 22 depots / storage | `scripts/01_get_sites.py` |
| 2 | Hazards at each site in Google Earth Engine: hot-season land-surface temperature (MODIS, 2019–2024), days ≥ 50 mm rain (CHIRPS, 1995–2024), elevation (Copernicus DEM), distance to permanent water (JRC GSW), height above nearest drainage (MERIT Hydro) | `gee/02_hazards.js` |
| 3 | Each hazard scored 0–2, summed (0–10) and classed A–E | `scripts/03_score_sites.py`, `results/site_scorecard.csv`, `results/step3_site_screening.md` |
| 4 | 3,635 km of main roads as a network. Low-lying segments closed by scenario; depot-to-station travel times compared (Dijkstra) | `scripts/04a_get_roads.py`, `gee/04_hazard_rasters.js`, `scripts/04b_route_disruption.py`, `results/step4_route_disruption.md` |
| 5 | Procurement brief and maps | `results/procurement_brief.md`, `scripts/05_make_maps.py` |

## Limits
- This is a screening prototype, not a site assessment.
- OpenStreetMap is missing many large private depots.
- Hazard thresholds are set by judgement and not calibrated against delivery records.
- Road closures are terrain-based "what if" scenarios, not observed floods. Minor roads are left out, so real detours may be shorter.
- MERIT HAND (90 m) cannot see road embankments, so roads are closed only where low HAND and low elevation coincide.

## Reproduce
Python 3 with pandas, numpy, scipy, rasterio and matplotlib. Run `scripts/01` → `gee/02` (Earth Engine) → `scripts/03` → `scripts/04a` → `gee/04` → `scripts/04b 0.5 3` → `scripts/05`.

## Data and licence
Public data only: OpenStreetMap (© OpenStreetMap contributors, ODbL), MODIS, CHIRPS, Copernicus DEM, JRC Global Surface Water and MERIT Hydro. No employer or supplier data is used. Code: MIT.

## Author
Albert Atta Asikpo · ORCID [0009-0004-0541-1076](https://orcid.org/0009-0004-0541-1076)
