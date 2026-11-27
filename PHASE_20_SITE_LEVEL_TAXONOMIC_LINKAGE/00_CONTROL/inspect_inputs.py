from pathlib import Path
import geopandas as gpd
import pandas as pd
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
gp=ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"02_CANDIDATE_SITES"/"SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
print("LAYERS",gpd.list_layers(gp).to_dict("records"))
g=gpd.read_file(gp)
print("GPKG_CRS",g.crs,"ROWS",len(g),"COLS",list(g.columns))
print(g.head(2).drop(columns="geometry").to_string())
