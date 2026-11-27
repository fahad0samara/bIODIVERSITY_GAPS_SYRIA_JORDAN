from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime
from scipy.stats import spearmanr
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"
g=gpd.read_file(PH/"03_HEX_COVARIATES"/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg")
g["unclassified_occurrence_records"]=g["record_count"]-g["observation_records"]-g["specimen_material_records"]
pairs=[]
for outcome in ["record_count","observation_records","specimen_material_records","unclassified_occurrence_records"]:
 for cov in ["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2"]:
  d=g[[outcome,cov]].replace([np.inf,-np.inf],np.nan).dropna()
  rho,p=spearmanr(d[outcome],d[cov])
  pairs.append({"outcome":outcome,"covariate":cov,"n_cells":len(d),"spearman_rho":float(rho),"nominal_p":float(p)})
out={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"results":pairs,"warning":"Nominal p-values are descriptive only and likely anti-conservative because hexagons are spatially autocorrelated. These are unadjusted bivariate rank correlations, not causal effects or a bias-correction model."}
(PH/"03_HEX_COVARIATES"/"SOURCE_STRATIFIED_COVARIATE_TESTS.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
pd.DataFrame(pairs).to_csv(PH/"03_HEX_COVARIATES"/"SOURCE_STRATIFIED_COVARIATE_TESTS.csv",index=False)
print(json.dumps(out,indent=2,ensure_ascii=False))
