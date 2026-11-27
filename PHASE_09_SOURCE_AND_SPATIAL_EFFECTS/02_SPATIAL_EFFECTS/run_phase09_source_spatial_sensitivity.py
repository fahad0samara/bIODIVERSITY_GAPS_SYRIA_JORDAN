from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime,hashlib
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error,mean_poisson_deviance,r2_score
from scipy.spatial import cKDTree
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"
HEX=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
OCC=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
TOP=ROOT/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"/"TOP_DATASET_KEYS_SYRIA.csv"
ENV=ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
print("READING_INPUTS",flush=True)
hexg=gpd.read_file(HEX,layer="syria_gbif_10km_hex_coverage").to_crs(6933)
env=gpd.read_file(ENV).drop(columns="geometry")
# Keep the authoritative Phase 04 record_count field and append only non-overlapping Phase 07 covariates.
overlap=[c for c in env.columns if c in hexg.columns and c!="cell_id"]
env=env.drop(columns=overlap)
g=hexg.merge(env,on="cell_id",how="left")
top=pd.read_csv(TOP).head(4)
top_keys=top.datasetKey.astype(str).tolist()
print("TOP_DATASETS",top.to_dict("records"),flush=True)
# Stream the authoritative point-in-polygon CSV and spatially assign the top source records to hexagons.
parts=[]
for chunk in pd.read_csv(OCC,usecols=["datasetKey","decimalLongitude","decimalLatitude"],chunksize=25000,low_memory=False):
 chunk=chunk.dropna(subset=["datasetKey","decimalLongitude","decimalLatitude"])
 chunk["datasetKey"]=chunk.datasetKey.astype(str)
 chunk=chunk[chunk.datasetKey.isin(top_keys)]
 if len(chunk)==0: continue
 pts=gpd.GeoDataFrame(chunk,geometry=gpd.points_from_xy(chunk.decimalLongitude,chunk.decimalLatitude),crs=4326).to_crs(6933)
 joined=gpd.sjoin(pts,hexg[["cell_id","geometry"]],how="inner",predicate="within")
 if len(joined): parts.append(joined[["datasetKey","cell_id"]])
print("SPATIAL_JOIN_COMPLETE",sum(len(x) for x in parts),flush=True)
records=pd.concat(parts,ignore_index=True) if parts else pd.DataFrame(columns=["datasetKey","cell_id"])
counts=records.groupby(["cell_id","datasetKey"]).size().unstack(fill_value=0)
counts=counts.reindex(index=g.cell_id,columns=top_keys,fill_value=0)
counts.columns=[f"source_{i+1}_records" for i in range(len(top_keys))]
counts.index.name="cell_id"; counts=counts.reset_index()
g=g.merge(counts,on="cell_id",how="left")
for c in counts.columns[1:]: g[c]=g[c].fillna(0).astype(int)
g["top4_source_records"]=g[[f"source_{i+1}_records" for i in range(4)]].sum(axis=1)
g["top4_source_share_pct"]=np.where(g.record_count>0,100*g.top4_source_records/g.record_count,np.nan)
g["dominant_source_share_pct"]=g["dominant_dataset_share_pct"]
# Write source composition table.
g[["cell_id","record_count","unique_dataset_keys","dominant_dataset_key","dominant_dataset_share_pct"]+[f"source_{i+1}_records" for i in range(4)]+["top4_source_records","top4_source_share_pct"]].to_csv(PH/"01_SOURCE_COMPOSITION"/"HEX_TOP4_DATASET_COMPOSITION.csv",index=False)
# Feature variants. Source concentration covariates are used only in the adjusted variant.
base_features=["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2","wc_10_pct","wc_20_pct","wc_30_pct","wc_40_pct","wc_50_pct","wc_80_pct","elevation_mean_m","elevation_std_m","slope_mean_deg"]
X0=g[base_features].copy()
for c in ["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2"]: X0[c]=np.log1p(X0[c].clip(lower=0))
X0=X0.replace([np.inf,-np.inf],np.nan)
X1=X0.copy()
X1["log_unique_dataset_keys"]=np.log1p(g.unique_dataset_keys)
X1["dominant_dataset_share_pct"]=g.dominant_dataset_share_pct
X1["top4_source_share_pct"]=g.top4_source_share_pct
X1=X1.replace([np.inf,-np.inf],np.nan)
cent=g.geometry.centroid
coords=np.column_stack([cent.x.to_numpy(),cent.y.to_numpy()])
groups=np.floor(coords[:,0]/50000).astype(int).astype(str)+"_"+np.floor(coords[:,1]/50000).astype(int).astype(str)
cv=GroupKFold(n_splits=5)
targets={"all_records":g.record_count.to_numpy(dtype=float)}
for i in range(4):
 targets[f"excluding_top_dataset_{i+1}"]=np.maximum(0,g.record_count.to_numpy(dtype=float)-g[f"source_{i+1}_records"].to_numpy(dtype=float))
rows=[]; predictions=[]
for target_name,y in targets.items():
 for variant,X in [("access_environment_only",X0),("plus_source_concentration",X1)]:
  pred=np.full(len(g),np.nan); foldid=np.full(len(g),-1,dtype=int)
  for fold,(tr,te) in enumerate(cv.split(X,y,groups),start=1):
   imp=SimpleImputer(strategy="median")
   xtr=imp.fit_transform(X.iloc[tr]); xte=imp.transform(X.iloc[te])
   model=HistGradientBoostingRegressor(loss="poisson",learning_rate=.08,max_iter=180,max_leaf_nodes=15,l2_regularization=2.0,random_state=42)
   model.fit(xtr,y[tr]); pred[te]=np.maximum(model.predict(xte),1e-6); foldid[te]=fold
  valid=np.isfinite(pred); baseline=np.full(valid.sum(),float(np.mean(y[valid])))
  rows.append({"target":target_name,"feature_variant":variant,"n_cells":int(valid.sum()),"mae":float(mean_absolute_error(y[valid],pred[valid])),"mae_mean_baseline":float(mean_absolute_error(y[valid],baseline)),"poisson_deviance":float(mean_poisson_deviance(y[valid],pred[valid])),"poisson_deviance_mean_baseline":float(mean_poisson_deviance(y[valid],baseline)),"r2_oof":float(r2_score(y[valid],pred[valid]))})
  predictions.append(pd.DataFrame({"cell_id":g.cell_id,"target":target_name,"feature_variant":variant,"observed":y,"predicted_oof":pred,"residual_oof":y-pred,"spatial_fold":foldid}))
  print("MODEL",target_name,variant,rows[-1],flush=True)
# Spatial residual correction for all-records, using inner spatial cross-fitting to avoid in-sample residual leakage.
for fold,(tr,te) in enumerate(cv.split(X0,targets["all_records"],groups),start=1):
 y=targets["all_records"]; inner_groups=groups[tr]
 inner=GroupKFold(n_splits=4)
 train_res=np.full(len(tr),np.nan)
 for itr,iva in inner.split(X0.iloc[tr],y[tr],inner_groups):
  imp=SimpleImputer(strategy="median"); xx=imp.fit_transform(X0.iloc[tr[itr]]); xv=imp.transform(X0.iloc[tr[iva]])
  m=HistGradientBoostingRegressor(loss="poisson",learning_rate=.08,max_iter=180,max_leaf_nodes=15,l2_regularization=2.0,random_state=42)
  m.fit(xx,y[tr[itr]]); train_res[iva]=y[tr[iva]]-m.predict(xv)
 # Main training-fold model
 imp=SimpleImputer(strategy="median"); xtr=imp.fit_transform(X0.iloc[tr]); xte=imp.transform(X0.iloc[te])
 m=HistGradientBoostingRegressor(loss="poisson",learning_rate=.08,max_iter=180,max_leaf_nodes=15,l2_regularization=2.0,random_state=42)
 m.fit(xtr,y[tr]); raw=np.maximum(m.predict(xte),1e-6)
 # Kernel interpolation of inner-OOF training residuals; bandwidth 30 km, up to 12 neighbours.
 tree=cKDTree(coords[tr]); dist,ix=tree.query(coords[te],k=min(12,len(tr)))
 if dist.ndim==1: dist=dist[:,None]; ix=ix[:,None]
 resid=train_res[ix]; weights=np.exp(-dist/30000.0)
 correction=np.sum(weights*resid,axis=1)/np.maximum(weights.sum(axis=1),1e-12)
 corrected=np.maximum(1e-6,raw+correction)
 rows.append({"target":"all_records","feature_variant":"access_environment_plus_spatial_residual_kernel","fold":fold,"n_cells":len(te),"mae":float(mean_absolute_error(y[te],corrected)),"mae_mean_baseline":None,"poisson_deviance":float(mean_poisson_deviance(y[te],corrected)),"poisson_deviance_mean_baseline":None,"r2_oof":float(r2_score(y[te],corrected))})
 predictions.append(pd.DataFrame({"cell_id":g.cell_id.iloc[te],"target":"all_records","feature_variant":"spatial_residual_kernel","observed":y[te],"predicted_oof":corrected,"residual_oof":y[te]-corrected,"spatial_fold":fold}))
 print("SPATIAL_KERNEL_FOLD",fold,rows[-1],flush=True)
metrics=pd.DataFrame(rows)
metrics.to_csv(PH/"03_SENSITIVITY"/"PHASE09_MODEL_SENSITIVITY_METRICS.csv",index=False)
pd.concat(predictions,ignore_index=True).to_csv(PH/"03_SENSITIVITY"/"PHASE09_OOF_PREDICTIONS.csv",index=False)
g.drop(columns="geometry").to_csv(PH/"01_SOURCE_COMPOSITION"/"PHASE09_HEX_SOURCE_EFFECTS.csv",index=False)
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(g),"source_keys":top_keys,"source_names":top.datasetName.tolist(),"top4_occurrence_records_assigned_to_hexes":int(len(records)),"top4_source_records_per_dataset":{str(top.iloc[i].datasetKey):int(records.datasetKey.eq(str(top.iloc[i].datasetKey)).sum()) for i in range(4)},"spatial_blocks_50km":int(len(np.unique(groups))),"methods":{"validation":"5-fold GroupKFold with 50 km spatial blocks","source_sensitivity":"re-fit the same count model after removing each of the four largest datasets from the hexagon response; retain all other records","source_adjustment":"add number of unique datasets, dominant dataset share and top-four dataset share as predictors","spatial_effect":"inner 4-fold spatial cross-fitting on each outer training fold; interpolate training residuals to held-out cells with a 12-neighbour exponential kernel (30 km scale)"},"metrics":rows,"caveats":["This is a model of GBIF record intensity, not species richness, abundance or occupancy.","Removing large datasets is a sensitivity analysis, not proof that remaining records are unbiased.","Spatial residual kernel is exploratory and must be compared with the uncorrected spatially blocked model.","OSM, population and land-cover layers are imperfect and temporally mismatched proxies.","No absence or independent survey-effort data are available."]}
(PH/"04_REPORTS"/"PHASE09_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print("PHASE09_ANALYSIS_COMPLETE",flush=True)
