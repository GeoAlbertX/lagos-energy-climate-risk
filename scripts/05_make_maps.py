"""Step 6: two result maps."""
import json, numpy as np, pandas as pd, rasterio, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
from rasterio.enums import Resampling
from pathlib import Path
root = Path(__file__).resolve().parent.parent; fig = root/'results/figures'
with rasterio.open(root/'data/gee/lagos_energy_terrain.tif') as s:
    f = 6; hand = s.read(1, out_shape=(s.height//f, s.width//f), resampling=Resampling.average); ext = [s.bounds.left, s.bounds.right, s.bounds.bottom, s.bounds.top]
    roads = json.load(open(root/'data/osm/roads_main.json', encoding='utf8'))
    segs, mids = [], []
    for r in roads:
        for p, q in zip(r['coords'][:-1], r['coords'][1:]): segs.append([p, q]); mids.append(((p[0]+q[0])/2, (p[1]+q[1])/2))
    hv = np.array([v for v in s.sample(mids, indexes=[1, 2])])
exp = (hv[:, 0] < 0.5) & (hv[:, 1] < 3)
segs = np.array(segs)
sites = pd.read_csv(root/'results/site_scorecard.csv')
col = {'A': '#1a9850', 'B': '#91cf60', 'C': '#fee08b', 'D': '#fc8d59', 'E': '#d73027'}
mk = {'fuel_station': 'o', 'depot_storage': 's', 'power_plant': '^', 'substation': 'D'}

def base(title):
    fg, ax = plt.subplots(figsize=(13, 4.6), dpi=150)
    ax.imshow(np.clip(hand, 0, 15), extent=ext, cmap='Greys', vmin=-5, vmax=15, alpha=0.6)
    ax.set_xlim(2.70, 4.36); ax.set_ylim(6.36, 6.72); ax.set_title(title, fontsize=12); ax.set_xlabel('Longitude'); ax.set_ylabel('Latitude')
    return fg, ax

fg, ax = base('Climate-risk class of 509 energy-sector sites, Lagos State (A low – E very high)')
ax.add_collection(LineCollection(segs, colors='#999999', linewidths=0.3))
for t, m in mk.items():
    d = sites[sites.type == t]
    ax.scatter(d.lon, d.lat, c=d.risk_class.map(col), marker=m, s=40 if t != 'fuel_station' else 14, edgecolor='k', linewidth=0.3, zorder=3)
h = [plt.Line2D([], [], marker='o', ls='', color=c, mec='k', label=f'Class {k}') for k, c in col.items()]
h += [plt.Line2D([], [], marker=m, ls='', color='w', mec='k', label=t.replace('_', ' ')) for t, m in mk.items()]
ax.legend(handles=h, loc='lower right', fontsize=7, ncol=2)
fg.text(0.01, 0.01, 'Background: height above nearest drainage (darker = lower). Data: OSM, MODIS, CHIRPS, Copernicus DEM, MERIT Hydro. A. A. Asikpo 2026', fontsize=6)
fg.tight_layout(); fg.savefig(fig/'fig1_site_risk.png'); plt.close(fg)

st = pd.read_csv(root/'results/station_route_disruption_hand0.5_elev3.csv')
fg, ax = base('Delivery disruption, moderate scenario: 329 km of low-lying main road closed')
ax.add_collection(LineCollection(segs[~exp], colors='#999999', linewidths=0.35))
ax.add_collection(LineCollection(segs[exp], colors='#2166ac', linewidths=1.0))
sc = {'unaffected': '#1a9850', 'delayed >5 min': '#fdae61', 'cut off': '#d73027'}
for k, c in sc.items():
    d = st[st.status == k]; ax.scatter(d.lon, d.lat, c=c, s=14, edgecolor='k', linewidth=0.3, zorder=3, label=f'Fuel station: {k} ({len(d)})')
d = sites[sites.type == 'depot_storage']; ax.scatter(d.lon, d.lat, marker='s', c='k', s=30, zorder=4, label='Depot / storage (22)')
ax.plot([], [], color='#2166ac', lw=1.5, label='Closed road (HAND < 0.5 m, elev < 3 m)')
ax.legend(loc='lower right', fontsize=7)
fg.tight_layout(); fg.savefig(fig/'fig2_route_disruption.png'); plt.close(fg)
print('maps saved')
