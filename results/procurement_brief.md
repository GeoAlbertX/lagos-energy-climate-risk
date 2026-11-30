# Procurement brief: adding climate-risk evidence to energy-sector sourcing in Lagos

*Albert Atta Asikpo · 30 November 2026 · prototype based on public data*

## 1. Why this matters to procurement
Fuel and power supply in Lagos depends on a small number of depots and grid sites in low, water-side areas. Supplier pre-qualification and contracts usually weigh price, capacity, compliance and track record. Where a supplier's site sits, and which roads its deliveries use, is rarely assessed, even though floods, heavy rain and heat regularly stop deliveries. This brief shows how open satellite and map data can close that gap.

## 2. What the screening found
**Sites.** 509 energy-sector sites from OpenStreetMap were scored on five hazards: heat, heavy rain, low elevation, closeness to water and flood-prone terrain.
- **68 sites (13 %) are high or very high risk (class D–E).**
- **20 of the 22 depots and storage sites are class C or worse.** The supply hubs are the most exposed part of the chain.
- Very high risk sites include Egbin Thermal Power Station, the AES Barge and Ikoyi Substation. All three are below 3.5 m elevation and within 1 km of water.

**Delivery routes.** Low-lying main roads were closed in two scenarios, and deliveries from the depots to 388 fuel stations were re-routed.

| Scenario | Roads closed | Stations cut off from every depot | Stations delayed | Median delay |
|---|---|---|---|---|
| Moderate | 9 % | 84 (22 %) | 54 | +23 min |
| Severe | 15 % | 151 (39 %) | 105 | +18 min |

Most cut-offs happen in the first few kilometres out of the depots, not near the stations.

## 3. Recommendations for procurement teams

**A. Supplier pre-qualification**
1. Ask each bidder for the **coordinates of its supply depot and its main delivery routes**, and screen them with the A–E scorecard.
2. Add a **climate-risk criterion (for example 10 % of the technical score)**. Class D–E suppliers must submit a **continuity plan**: backup depot, alternative routes, raised storage, flood barriers.

**B. Sourcing strategy**
3. **Don't source critical supply from depots in a single low-lying cluster.** Keep at least one supplier whose depot and route are class A–C.
4. For sites that must stay running (hospitals, data centres, generators), **keep buffer stock on site** to cover the typical disruption (1–2 days in the rainy season).

**C. Contract terms**
5. **Delivery-time clauses (SLAs) by season:** agree realistic delivery windows for June–October and a documented alternative route.
6. **Force majeure:** define flood disruption with an objective trigger, such as a rainfall threshold or a LASEMA or NiMet alert. This prevents disputes and stops suppliers using "flooding" as a blanket excuse.
7. **Reporting:** suppliers report delays during heavy rain, and the data is used to update the risk scores each year.

**D. Monitoring**
8. Re-run the screening every year, and after major floods, with free data (Sentinel-1 radar, CHIRPS rainfall, OpenStreetMap). The cost is analyst time only.

## 4. Limits
- OpenStreetMap is missing many private depots, so the depot results are indicative.
- The hazard thresholds are set by judgement, not calibrated against delivery records.
- The route closures are "what if" scenarios based on terrain, not observed floods. Minor roads are left out, so real detours may be shorter.
- This is a screening tool. It flags where to look closer and does not replace site inspections.

## 5. Next steps
- Calibrate the scores with real delivery-delay records from a fuel distributor or utility.
- Add Sentinel-1 flood maps of observed events, and the large private depots in Apapa and Ijora.
- Turn the scorecard into a simple dashboard that procurement staff can query by supplier.

*Data and code: github.com/GeoAlbertX/lagos-energy-climate-risk (to be published).*
