"""Step 4b: delivery-route disruption. Road segments on flood-prone terrain (HAND < 2 m) are removed;
travel time from the nearest depot to each fuel station is compared before and after."""
import json, numpy as np, pandas as pd, rasterio
from pathlib import Path
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

root = Path(__file__).resolve().parent.parent
import sys
HAND_LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
ELEV_LIMIT = float(sys.argv[2]) if len(sys.argv) > 2 else 999
SPEED = {'motorway': 60, 'trunk': 50, 'primary': 40, 'secondary': 30, 'tertiary': 25}

roads = json.load(open(root/'data/osm/roads_main.json', encoding='utf8'))
nodes, idx = [], {}
def nid(c):
    k = (round(c[0], 6), round(c[1], 6))
    if k not in idx: idx[k] = len(nodes); nodes.append(k)
    return idx[k]

a, b, t, mids, cls = [], [], [], [], []
for r in roads:
    spd = SPEED[r['highway'].replace('_link', '')]
    for p, q in zip(r['coords'][:-1], r['coords'][1:]):
        dx = (q[0]-p[0]) * 111.32 * np.cos(np.radians(6.5)); dy = (q[1]-p[1]) * 110.57
        km = float(np.hypot(dx, dy))
        if km == 0: continue
        a.append(nid(p)); b.append(nid(q)); t.append(km / spd * 60); mids.append(((p[0]+q[0])/2, (p[1]+q[1])/2)); cls.append(km)
a, b, t, km = map(np.array, (a, b, t, cls))

with rasterio.open(root/'data/gee/lagos_energy_terrain.tif') as src:
    hv = np.array([v for v in src.sample(mids, indexes=[1, 2])])
hand, elev = hv[:, 0], hv[:, 1]
exposed = (hand < HAND_LIMIT) & (elev < ELEV_LIMIT)
n = len(nodes)

def graph(keep):
    return coo_matrix((np.r_[t[keep], t[keep]], (np.r_[a[keep], b[keep]], np.r_[b[keep], a[keep]])), shape=(n, n)).tocsr()

g_all, g_cut = graph(np.ones_like(exposed)), graph(~exposed)
tree = cKDTree(np.array(nodes) * [111.32*np.cos(np.radians(6.5)), 110.57])
sites = pd.read_csv(root/'results/site_scorecard.csv')
def snap(df):
    d, i = tree.query(np.c_[df.lon*111.32*np.cos(np.radians(6.5)), df.lat*110.57]); return d, i

dep = sites[sites.type == 'depot_storage']; sta = sites[sites.type == 'fuel_station'].copy()
_, dep_i = snap(dep); sta['snap_km'], sta_i = snap(sta)
before = dijkstra(g_all, indices=np.unique(dep_i), min_only=True)[sta_i]
after = dijkstra(g_cut, indices=np.unique(dep_i), min_only=True)[sta_i]
sta['min_before'], sta['min_after'] = before, after
ok = np.isfinite(before)
sta['status'] = np.where(~ok, 'not linked', np.where(~np.isfinite(after), 'cut off', np.where(after - before > 5, 'delayed >5 min', 'unaffected')))
sta['extra_min'] = np.where(ok & np.isfinite(after), after - before, np.nan)
sta.to_csv(root/f'results/station_route_disruption_hand{HAND_LIMIT:g}_elev{ELEV_LIMIT:g}.csv', index=False)

print(f'Road network: {km.sum():.0f} km; exposed (HAND<{HAND_LIMIT} m, elev<{ELEV_LIMIT} m): {km[exposed].sum():.0f} km ({km[exposed].sum()/km.sum():.0%})')
print(sta.status.value_counts().to_string())
s = sta[sta.status == 'delayed >5 min'].extra_min
print(f'Delayed stations: median extra {s.median():.0f} min, max {s.max():.0f} min' if len(s) else 'No delays')
print(f'Median normal trip (linked): {np.nanmedian(np.where(ok, before, np.nan)):.0f} min; stations >1 km from main road: {(sta.snap_km>1).sum()}')
