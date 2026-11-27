from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime
from scipy.stats import spearmanr,mannwhitneyu
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"
p=PH/"03_HEX_COVARIATES"/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg"
g=gpd.read_file(p)
metrics=["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2","dominant_dataset_share_pct","unique_dataset_keys"]
out=[]
for x in metrics:
 d=g[["record_count",x]].replace([np.inf,-np.inf],np.nan).dropna()
 if len(d)>5:
  rho,pv=spearmanr(d.record_count,d[x])
  rho_log,pv_log=spearmanr(np.log1p(d.record_count),np.log1p(d[x]))
  out.append({"covariate":x,"n_cells":len(d),"spearman_record_count_rho":float(rho),"spearman_record_count_p":float(pv),"spearman_log1p_rho":float(rho_log),"spearman_log1p_p":float(pv_log)})
presence=g.record_count>0
for x in ["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2"]:
 a=g.loc[presence,x].dropna(); b=g.loc[~presence,x].dropna()
 if len(a)>0 and len(b)>0:
  u,pv=mannwhitneyu(a,b,alternative="two-sided")
  out.append({"covariate":x,"comparison":"record_present_vs_zero_record_cells","n_present":len(a),"n_zero":len(b),"median_present":float(a.median()),"median_zero":float(b.median()),"mann_whitney_u":float(u),"mann_whitney_p":float(pv)})
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(g),"record_present_cells":int(presence.sum()),"zero_record_cells":int((~presence).sum()),"analysis":"Exploratory bivariate associations only; no causal inference, no correction for spatial autocorrelation, dataset source or confounding.","results":out}
dest=PH/"03_HEX_COVARIATES"/"SPATIAL_ACCESSIBILITY_ASSOCIATION_SUMMARY.json"
dest.write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
pd.DataFrame(out).to_csv(PH/"03_HEX_COVARIATES"/"SPATIAL_ACCESSIBILITY_ASSOCIATIONS.csv",index=False)
print(json.dumps(summary,indent=2,ensure_ascii=False))
