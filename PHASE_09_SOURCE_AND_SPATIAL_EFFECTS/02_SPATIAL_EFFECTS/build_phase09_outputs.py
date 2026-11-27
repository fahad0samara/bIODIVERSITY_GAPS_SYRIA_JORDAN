from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt,json,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"
ENV=ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
g=gpd.read_file(ENV)
s=pd.read_csv(PH/"01_SOURCE_COMPOSITION"/"HEX_TOP4_DATASET_COMPOSITION.csv")
g=g.merge(s[["cell_id","top4_source_share_pct"]],on="cell_id",how="left")
fig,ax=plt.subplots(figsize=(11,10))
g.plot(column="top4_source_share_pct",ax=ax,legend=True,cmap="viridis",vmin=0,vmax=100,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No data"},legend_kwds={"label":"Top-four dataset share of GBIF records (%)","shrink":.7})
ax.set_title("Syria — concentration of records in the four largest GBIF datasets\n10 km hexagons | share of records per cell")
ax.set_axis_off()
fig.text(.02,.02,"Dataset composition is a property of the observation archive, not species abundance, richness or survey completeness.",fontsize=8)
plt.tight_layout()
out=ROOT/"04_MAPS"/"SYRIA_TOP4_GBIF_DATASET_CONCENTRATION.png"
fig.savefig(out,dpi=300,bbox_inches="tight"); plt.close(fig)
print("MAP",out)
# Add dataset labels and exact spatial join totals to report.
top=pd.read_csv(ROOT/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"/"ENRICHED_DATASET_SOURCE_PROFILE.csv")
keys=pd.read_csv(ROOT/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"/"TOP_DATASET_KEYS_SYRIA.csv").head(4)
print("TOP4",keys.to_string(index=False))
