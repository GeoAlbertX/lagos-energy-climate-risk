# Step 4 – Delivery-route disruption (30 Nov 2026)

**Method.** The network is 5,162 OSM main-road ways (motorway to tertiary), 3,635 km in total. Travel times use class speeds of 60/50/40/30/25 km/h. Road segments on hazard terrain (MERIT Hydro HAND and Copernicus DEM elevation, sampled at each segment midpoint) are removed. Fastest time from the nearest of the 22 depots to each of the 388 fuel stations is compared before and after (Dijkstra).

| Scenario | Roads removed | Stations cut off | Delayed > 5 min | Unaffected |
|---|---|---|---|---|
| Moderate: HAND < 0.5 m and elevation < 3 m | 329 km (9 %) | 84 (22 %) | 54 (median +23 min, max +55) | 250 |
| Severe: HAND < 1 m and elevation < 5 m | 551 km (15 %) | 151 (39 %) | 105 (median +18 min, max +46) | 132 |
| Severe, wider: HAND < 2 m and elevation < 5 m | 755 km (21 %) | 155 (40 %) | 101 | 132 |

Normal median delivery time is 26 min.

**Reading.** Even the moderate scenario cuts off about 1 in 5 stations from every depot. The cause is that depots sit in low-lying port and lagoon-edge areas, so the first kilometres out of the depot are the weak link.

**Limits.**
- HAND alone (no elevation condition) cuts off almost every station. MERIT HAND (90 m) is near zero across flat coastal Lagos and does not see raised road embankments, so it is not used on its own.
- The scenarios are terrain-based "what if" closures, not observed flood events.
- Roads are treated as two-way, and there is no traffic. Minor roads are left out, so detours are overstated where side streets exist.

Files: `results/station_route_disruption_hand0.5_elev3.csv`, `..._hand1_elev5.csv`, `..._hand2_elev5.csv`; script `scripts/04b_route_disruption.py <HAND> <ELEV>`.
