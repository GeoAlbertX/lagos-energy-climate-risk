"""Streamlit dashboard: climate-risk screening of 509 energy sites in Lagos.

Run locally:   streamlit run dashboard/app.py
Data:          dashboard/sites.csv (made by scripts/06_dashboard_data.py)
"""
from pathlib import Path

import altair as alt
import pandas as pd
import pydeck as pdk
import streamlit as st

st.set_page_config(page_title="Lagos energy sites: climate risk", page_icon="⚡", layout="wide")

CLASSES = ["A", "B", "C", "D", "E"]
LABELS = {"A": "A – low", "B": "B – moderate", "C": "C – elevated", "D": "D – high", "E": "E – very high"}
# Green → red, readable on a light basemap
COLORS = {"A": "#1a9850", "B": "#91cf60", "C": "#fee08b", "D": "#fc8d59", "E": "#d73027"}
HAZARDS = {"s_heat": "Heat", "s_rain": "Heavy rain", "s_low": "Low elevation",
           "s_water": "Near water", "s_flood": "Flood-prone terrain (HAND)"}


@st.cache_data
def load() -> pd.DataFrame:
    d = pd.read_csv(Path(__file__).parent / "sites.csv")
    d["name"] = d["name"].fillna("").replace("", "(unnamed)")
    d["operator"] = d["operator"].fillna("")
    d["risk_class"] = pd.Categorical(d["risk_class"], CLASSES, ordered=True)
    rgb = {k: [int(v[i:i + 2], 16) for i in (1, 3, 5)] for k, v in COLORS.items()}
    d["hand_txt"] = d["hand_m"].map(lambda v: "n/a" if pd.isna(v) else f"{v:g}")
    d["color"] = d["risk_class"].astype(str).map(rgb)
    return d


d = load()

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
risk = st.sidebar.multiselect("Risk class", CLASSES, default=CLASSES, format_func=LABELS.get)
types = sorted(d.site_type.unique())
site_type = st.sidebar.multiselect("Site type", types, default=types)
areas = sorted(d.lga.unique())
area = st.sidebar.multiselect("Area (LGA)", areas, placeholder="All areas")
min_score = st.sidebar.slider("Minimum score (0–10)", 0, 10, 0)

f = d[d.risk_class.isin(risk) & d.site_type.isin(site_type) & (d.score >= min_score)]
if area:
    f = f[f.lga.isin(area)]

# ---------- Header and counts ----------
st.title("Climate-risk screening of Lagos energy sites")
st.caption("509 OpenStreetMap energy sites scored 0–2 on five hazards (heat, heavy rain, low elevation, "
           "distance to water, flood-prone terrain). Sum 0–10 → class A (low) to E (very high). "
           "By Asikpo A. Albert · [Code & method](https://github.com/GeoAlbertX/lagos-energy-climate-risk) · "
           "[DOI 10.5281/zenodo.24686938](https://doi.org/10.5281/zenodo.24686938)")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Sites shown", f"{len(f)} of {len(d)}")
c2.metric("Class D or E", int(f.risk_class.isin(["D", "E"]).sum()))
c3.metric("Depots class C or worse", int(((f.site_type == "Depot / storage") & f.risk_class.isin(["C", "D", "E"])).sum()))
c4.metric("Mean score", f"{f.score.mean():.1f}" if len(f) else "–")

if f.empty:
    st.warning("No sites match these filters. Widen the filters in the sidebar.")
    st.stop()

# ---------- Map ----------
left, right = st.columns([3, 2])
with left:
    st.subheader("Map")
    layer = pdk.Layer(
        "ScatterplotLayer", data=f, get_position="[lon, lat]", get_fill_color="color",
        get_line_color=[40, 40, 40], line_width_min_pixels=0.5, stroked=True,
        get_radius=250, radius_min_pixels=3, radius_max_pixels=14, pickable=True,
    )
    view = pdk.ViewState(latitude=float(f.lat.mean()), longitude=float(f.lon.mean()), zoom=9.3)
    tooltip = {"html": "<b>{name}</b><br/>{site_type} · {lga}<br/>Class <b>{risk_class}</b> (score {score}/10)"
                       "<br/>Elevation {elev_m} m · HAND {hand_txt} m · {dist_water_km} km to water",
               "style": {"fontSize": "12px"}}
    st.pydeck_chart(pdk.Deck(layers=[layer], initial_view_state=view, tooltip=tooltip,
                             map_style="light"), width="stretch")
    st.markdown(" ".join(f"<span style='color:{COLORS[k]};font-size:18px'>●</span> {LABELS[k]}&nbsp;&nbsp;"
                         for k in CLASSES), unsafe_allow_html=True)

# ---------- Bar charts ----------
with right:
    st.subheader("Sites by risk class and type")
    bar = (alt.Chart(f).mark_bar()
           .encode(x=alt.X("risk_class:N", title="Risk class", sort=CLASSES),
                   y=alt.Y("count():Q", title="Sites"),
                   color=alt.Color("risk_class:N", scale=alt.Scale(domain=CLASSES, range=list(COLORS.values())),
                                   legend=None),
                   column=alt.Column("site_type:N", title=None),
                   tooltip=["site_type", "risk_class", "count()"])
           .properties(width=70, height=200))
    st.altair_chart(bar, width="content")

    st.subheader("Share of sites scoring high (2) per hazard")
    h = pd.DataFrame({"hazard": list(HAZARDS.values()),
                      "share": [(f[c] == 2).mean() for c in HAZARDS]})
    st.altair_chart(alt.Chart(h).mark_bar(color="#4575b4")
                    .encode(x=alt.X("share:Q", axis=alt.Axis(format="%"), title="Share of shown sites"),
                            y=alt.Y("hazard:N", sort="-x", title=None),
                            tooltip=[alt.Tooltip("share:Q", format=".0%")])
                    .properties(height=180), width="stretch")

# ---------- Table by area and download ----------
st.subheader("Counts by area (LGA)")
tab = pd.crosstab(f.lga, f.risk_class.astype(str)).reindex(columns=CLASSES, fill_value=0)
tab["Total"] = tab.sum(axis=1)
st.dataframe(tab.sort_values("Total", ascending=False), width="stretch")

with st.expander("Site table"):
    cols = ["name", "operator", "site_type", "lga", "risk_class", "score", "elev_m", "hand_m",
            "dist_water_km", "lst_c", "heavy_rain_days"]
    st.dataframe(f[cols].sort_values("score", ascending=False), width="stretch", hide_index=True)
    st.download_button("Download filtered sites (CSV)", f[cols + ["lon", "lat"]].to_csv(index=False),
                       "lagos_energy_sites_filtered.csv", "text/csv")

st.caption("Limits: OSM coverage is incomplete (few large private depots). Thresholds are expert-set, not "
           "calibrated. Heat and rain come from coarse data (1 km and 5 km). 52 sites in the study box lie in "
           "Ogun State LGAs (marked '(Ogun)'). LGA boundaries: geoBoundaries (CC BY 4.0).")
