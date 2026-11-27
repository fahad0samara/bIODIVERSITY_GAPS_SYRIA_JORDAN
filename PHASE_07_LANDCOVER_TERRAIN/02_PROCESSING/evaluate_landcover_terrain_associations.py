from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime
from scipy.stats import spearmanr
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"
g=gpd.read_file(PH/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg")
tests=[]
covs=["wc_10_pct","wc_20_pct","wc_30_pct","wc_40_pct","wc_50_pct","wc_60_pct","wc_80_pct","elevation_mean_m","elevation_std_m","slope_mean_deg"]
outs=["record_count","observation_records","specimen_material_records"]
for y in outs:
 for x in covs:
  d=g[[y,x]].replace([np.inf,-np.inf],np.nan).dropna()
  if len(d)>10:
   rho,p=spearmanr(d[y],d[x])
   tests.append({"outcome":y,"covariate":x,"n_cells":len(d),"spearman_rho":float(rho),"nominal_p":float(p)})
pd.DataFrame(tests).to_csv(PH/"03_HEX_ENVIRONMENT"/"LANDCOVER_TERRAIN_ASSOCIATIONS.csv",index=False)
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"tests":tests,"warning":"Exploratory bivariate associations only. Spatial autocorrelation, source-specific sampling design, taxonomic composition, temporal mismatch and confounding remain unadjusted. Nominal p-values are not confirmatory."}
(PH/"03_HEX_ENVIRONMENT"/"LANDCOVER_TERRAIN_ASSOCIATIONS.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
