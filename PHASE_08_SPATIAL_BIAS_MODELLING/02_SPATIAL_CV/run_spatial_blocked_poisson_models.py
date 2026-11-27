from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error,mean_poisson_deviance,r2_score
from sklearn.neighbors import kneighbors_graph
from scipy import sparse
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_08_SPATIAL_BIAS_MODELLING"
g=gpd.read_file(ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg")
features=["osm_road_density_km_per_100km2","worldpop_2020_mean_density_people_km2","wc_10_pct","wc_20_pct","wc_30_pct","wc_40_pct","wc_50_pct","wc_80_pct","elevation_mean_m","elevation_std_m","slope_mean_deg"]
X=g[features].copy()
X["osm_road_density_km_per_100km2"]=np.log1p(X["osm_road_density_km_per_100km2"].clip(lower=0))
X["worldpop_2020_mean_density_people_km2"]=np.log1p(X["worldpop_2020_mean_density_people_km2"].clip(lower=0))
X=X.replace([np.inf,-np.inf],np.nan)
cent=g.geometry.centroid
groups=(np.floor(cent.x/50000).astype(int).astype(str)+"_"+np.floor(cent.y/50000).astype(int).astype(str)).to_numpy()
print("SPATIAL_BLOCKS",len(np.unique(groups)),flush=True)
cv=GroupKFold(n_splits=5)
targets=["record_count","observation_records","specimen_material_records"]
g["unclassified_occurrence_records"]=g["record_count"]-g["observation_records"]-g["specimen_material_records"]
targets.append("unclassified_occurrence_records")
all_results=[]; pred_frames=[]
for target in targets:
 y=g[target].fillna(0).to_numpy(dtype=float)
 pred=np.full(len(g),np.nan)
 fold_ids=np.full(len(g),-1,dtype=int)
 for fold,(tr,te) in enumerate(cv.split(X,y,groups),start=1):
  imp=SimpleImputer(strategy="median")
  xtr=imp.fit_transform(X.iloc[tr]); xte=imp.transform(X.iloc[te])
  model=HistGradientBoostingRegressor(loss="poisson",learning_rate=.08,max_iter=180,max_leaf_nodes=15,l2_regularization=2.0,random_state=42)
  model.fit(xtr,y[tr])
  pred[te]=np.maximum(model.predict(xte),1e-6)
  fold_ids[te]=fold
  print("MODEL_FOLD",target,fold,"train",len(tr),"test",len(te),flush=True)
 valid=np.isfinite(pred)
 baseline=np.full(valid.sum(),float(np.mean(y[valid])))
 mae=mean_absolute_error(y[valid],pred[valid])
 base_mae=mean_absolute_error(y[valid],baseline)
 dev=mean_poisson_deviance(y[valid],pred[valid])
 base_dev=mean_poisson_deviance(y[valid],baseline)
 r2=r2_score(y[valid],pred[valid])
 residual=y-pred
 # Moran's I on out-of-fold residuals with symmetric 8-nearest-neighbour weights.
 coords=np.column_stack([cent.x.to_numpy(),cent.y.to_numpy()])
 A=kneighbors_graph(coords,n_neighbors=8,mode="connectivity",include_self=False)
 W=A.maximum(A.T).tocsr()
 e=residual-residual.mean()
 den=float(e@e); s0=float(W.sum())
 moran=float(len(e)/s0*(e@(W@e))/den) if den>0 else float("nan")
 rng=np.random.default_rng(20261126); perm=np.empty(499)
 for k in range(len(perm)):
  ep=rng.permutation(e)
  perm[k]=len(e)/s0*(ep@(W@ep))/den
 p_perm=float((1+np.sum(np.abs(perm)>=abs(moran)))/(len(perm)+1))
 row={"target":target,"n_cells":int(valid.sum()),"spatial_blocks_50km":int(len(np.unique(groups))),"cv_folds":5,"mae_model":float(mae),"mae_train_mean_baseline":float(base_mae),"poisson_deviance_model":float(dev),"poisson_deviance_baseline":float(base_dev),"r2_oof":float(r2),"moran_i_oof_residual":moran,"moran_permutation_p_499":p_perm}
 all_results.append(row)
 pred_frames.append(pd.DataFrame({"cell_id":g.cell_id,"target":target,"observed":y,"predicted_oof":pred,"residual_oof":residual,"spatial_fold":fold_ids}))
 print("MODEL_RESULT",json.dumps(row),flush=True)
pred_df=pd.concat(pred_frames,ignore_index=True)
pred_df.to_csv(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_OOF_PREDICTIONS.csv",index=False)
pd.DataFrame(all_results).to_csv(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_MODEL_METRICS.csv",index=False)
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"method":"HistGradientBoostingRegressor with Poisson loss; 5-fold GroupKFold using 50 km equal-area spatial blocks; median imputation fit within each training fold; 8-nearest-neighbour residual Moran's I with 499 permutations.","features":features,"targets":targets,"results":all_results,"interpretation":"Exploratory models of GBIF record intensity conditional on mapped accessibility and environmental covariates. OOF predictions and residuals diagnose observation-process structure only. They are not a biodiversity-richness estimator, not a corrected occurrence surface, and not a field-priority index.","limitations":["GBIF data sources and taxonomic composition remain heterogeneous.","OSM and WorldPop are proxies, not direct measures of sampling effort.","Spatial autocorrelation is diagnosed but not yet modelled in the predictor.","No independent survey-effort or true absence data are available.","Temporal mismatch across GBIF, WorldPop 2020, WorldCover 2021 and OSM 2026 remains."]}
(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_MODEL_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print("ALL_MODELS_COMPLETE",flush=True)
