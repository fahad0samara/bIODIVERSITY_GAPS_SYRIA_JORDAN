from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_08_SPATIAL_BIAS_MODELLING"
g=gpd.read_file(ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg")
p=pd.read_csv(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_OOF_PREDICTIONS.csv")
a=p[p.target=="record_count"][["cell_id","predicted_oof","residual_oof","spatial_fold"]].rename(columns={"predicted_oof":"record_count_predicted_oof","residual_oof":"record_count_residual_oof","spatial_fold":"cv_spatial_fold"})
g=g.merge(a,on="cell_id")
g.to_file(PH/"03_RESIDUAL_DIAGNOSTICS"/"SPATIAL_BIAS_OOF_RESIDUALS.gpkg",layer="spatial_bias_oof_residuals",driver="GPKG")
lim=float(np.nanpercentile(np.abs(g.record_count_residual_oof),98))
fig,ax=plt.subplots(figsize=(11,10))
g.plot(column="record_count_residual_oof",ax=ax,legend=True,cmap="RdBu_r",norm=TwoSlopeNorm(vmin=-lim,vcenter=0,vmax=lim),edgecolor="black",linewidth=.08,legend_kwds={"label":"Observed minus out-of-fold predicted GBIF records","shrink":.7})
ax.set_title("Syria — spatially blocked model residuals\nObserved minus predicted record counts | 50 km blocks")
ax.set_axis_off()
fig.text(.02,.02,"Positive residual = more GBIF records than model predicts; negative = fewer. Residuals are unexplained observation-pattern deviations, not biodiversity richness or absence.",fontsize=8)
plt.tight_layout()
out=ROOT/"04_MAPS"/"SYRIA_SPATIAL_BLOCKED_GBIF_RECORD_RESIDUALS.png"
fig.savefig(out,dpi=300,bbox_inches="tight"); plt.close(fig)
print("MAP",out,"LIMIT",lim,"RESIDUAL_MIN",g.record_count_residual_oof.min(),"RESIDUAL_MAX",g.record_count_residual_oof.max())
