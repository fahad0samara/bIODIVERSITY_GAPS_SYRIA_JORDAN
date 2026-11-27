from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"
g=gpd.read_file(PH/"02_GAP_METRICS"/"SYRIA_ENVIRONMENTAL_REPRESENTATION_GAPS.gpkg")
lc=pd.read_csv(PH/"01_ENVIRONMENTAL_STRATA"/"LANDCOVER_STRATUM_COVERAGE.csv")
el=pd.read_csv(PH/"01_ENVIRONMENTAL_STRATA"/"ELEVATION_STRATUM_COVERAGE.csv")
g=g.merge(lc[["landcover_stratum","area_coverage_pct"]].rename(columns={"area_coverage_pct":"landcover_area_coverage_pct"}),on="landcover_stratum",how="left")
g=g.merge(el[["elevation_band","area_coverage_pct"]].rename(columns={"area_coverage_pct":"elevation_area_coverage_pct"}),on="elevation_band",how="left")
maps=[
("landcover_area_coverage_pct","WorldCover dominant-class area coverage (%)","SYRIA_LANDCOVER_STRATUM_AREA_COVERAGE.png","viridis",0,100),
("elevation_area_coverage_pct","Elevation-band area coverage (%)","SYRIA_ELEVATION_STRATUM_AREA_COVERAGE.png","viridis",0,100)]
for col,title,name,cmap,vmin,vmax in maps:
 fig,ax=plt.subplots(figsize=(11,10))
 g.plot(column=col,ax=ax,legend=True,cmap=cmap,vmin=vmin,vmax=vmax,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No environmental data"},legend_kwds={"label":title,"shrink":.7})
 ax.set_title("Syria — "+title+"\nStratum-level share of hexagon area with at least one GBIF record")
 ax.set_axis_off()
 fig.text(.02,.02,"This is record-presence coverage by environmental stratum, not survey completeness, species richness, abundance or habitat quality.",fontsize=8)
 plt.tight_layout(); out=PH/"03_MAPS"/name; fig.savefig(out,dpi=300,bbox_inches="tight"); plt.close(fig); print(out)
# Binary observed-record footprint.
fig,ax=plt.subplots(figsize=(11,10))
g.assign(record_status=np.where(g.has_any_gbif_record,"At least one record","No GBIF records")).plot(column="record_status",ax=ax,categorical=True,legend=True,edgecolor="black",linewidth=.08)
ax.set_title("Syria — GBIF record footprint\n10 km hexagons | any record versus no records")
ax.set_axis_off()
fig.text(.02,.02,"No-record cells indicate no records in the analysed GBIF dataset, not species absence.",fontsize=8)
plt.tight_layout(); out=PH/"03_MAPS"/"SYRIA_GBIF_RECORD_FOOTPRINT_BINARY.png"; fig.savefig(out,dpi=300,bbox_inches="tight"); plt.close(fig); print(out)
