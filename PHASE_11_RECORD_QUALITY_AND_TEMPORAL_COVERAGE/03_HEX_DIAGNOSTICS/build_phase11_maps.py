from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"
HEX=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
g=gpd.read_file(HEX).to_crs(6933)
d=pd.read_csv(PH/"03_HEX_DIAGNOSTICS"/"HEX_RECORD_QUALITY_TEMPORAL_METRICS.csv").drop(columns=["record_count"])
g=g.merge(d,on="cell_id",how="left").fillna({c:0 for c in d.columns if c!="cell_id"})
g["known_uncertainty_pct"]=np.where(g.record_count>0,100*(g.record_count-g.uncertainty_missing)/g.record_count,np.nan)
g["known_year_pct"]=np.where(g.record_count>0,100*(g.record_count-g.year_missing)/g.record_count,np.nan)
g["recent_2021_2026_pct"]=np.where(g.record_count>0,100*g.year_2021_2026/g.record_count,np.nan)
g["uncertainty_le_1km_pct_of_all_records"]=np.where(g.record_count>0,100*g.uncertainty_le_1km/g.record_count,np.nan)
for col,title,name in [
("known_uncertainty_pct","Records with reported coordinate uncertainty (%)","SYRIA_COORDINATE_UNCERTAINTY_METADATA_COMPLETENESS.png"),
("known_year_pct","Records with known event year (%)","SYRIA_EVENT_YEAR_METADATA_COMPLETENESS.png"),
("recent_2021_2026_pct","Records dated 2021–2026 (% of all records in cell)","SYRIA_RECENT_GBIF_RECORD_SHARE.png")]:
 fig,ax=plt.subplots(figsize=(11,10))
 g.plot(column=col,ax=ax,legend=True,cmap="viridis",vmin=0,vmax=100,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No GBIF records"},legend_kwds={"label":title,"shrink":.7})
 ax.set_title("Syria — "+title+"\n10 km hexagons; cells without records shown as no data")
 ax.set_axis_off()
 fig.text(.02,.02,"Metadata completeness / record date composition only. Not a positional accuracy guarantee, survey-effort estimate, or biodiversity map.",fontsize=8)
 plt.tight_layout(); out=PH/"03_HEX_DIAGNOSTICS"/name; fig.savefig(out,dpi=300,bbox_inches="tight"); plt.close(fig); print(out)
