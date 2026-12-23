# Dashboard

Interactive Streamlit dashboard of the climate-risk screening of 509 Lagos energy sites:
filters (risk class, site type, area/LGA, minimum score), a map, counts, bar charts and a
downloadable site table.

Run locally:

```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

`sites.csv` is made by `python scripts/06_dashboard_data.py <path to geoBoundaries NGA ADM2 GeoJSON>`
from `results/site_scorecard.csv`. The same data for ArcGIS Online is in `results/arcgis/`.

LGA boundaries: geoBoundaries (CC BY 4.0). 52 sites in the study box lie in Ogun State LGAs.
