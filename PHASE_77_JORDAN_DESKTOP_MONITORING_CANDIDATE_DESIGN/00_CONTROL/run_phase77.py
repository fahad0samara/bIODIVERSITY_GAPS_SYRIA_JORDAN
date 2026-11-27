from pathlib import Path
import json,hashlib,datetime,math
import numpy as np,pandas as pd,geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN"
GRID=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg"
ENV=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"/"03_HEX_ENVIRONMENT"/"JORDAN_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv"
SRC=R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS"/"03_HEX_DIAGNOSTICS"/"JORDAN_HEX_SOURCE_BIAS.csv"
SEED=77026; TARGET_PRIMARY=30
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
grid=gpd.read_file(GRID,layer="jordan_gbif_10km_hex_coverage")
env=pd.read_csv(ENV,low_memory=False)
src=pd.read_csv(SRC,low_memory=False)
if not grid.cell_id.is_unique or not env.cell_id.is_unique: raise RuntimeError("Duplicate cell IDs in grid/environment input")
g=grid.merge(env,on="cell_id",how="left",suffixes=("","_env"))
g=g.merge(src,on="cell_id",how="left")
if len(g)!=len(grid): raise RuntimeError("Candidate frame row count changed during joins")
g=g.to_crs("EPSG:6933")
cent=g.geometry.centroid
g["centroid_x_m"]=cent.x;g["centroid_y_m"]=cent.y
ll=cent.to_crs("EPSG:4326");g["planning_lon"]=ll.x;g["planning_lat"]=ll.y
g["observation_coverage_gap"]=(pd.to_numeric(g.record_count,errors="coerce").fillna(0)==0)
g["stratum"]=g["environment_stratum"].fillna("Unclassified")
valid=(pd.to_numeric(g.get("worldcover_valid_100m_pixels"),errors="coerce").fillna(0)>0)&(pd.to_numeric(g.get("dem_valid_100m_pixels"),errors="coerce").fillna(0)>0)&(~g["stratum"].str.contains("No elevation data|NO_DATA|Unclassified",case=False,regex=True))
eligible=g.loc[valid].copy()
if eligible.empty: raise RuntimeError("No cells have complete WorldCover and DEM covariates")
groups={k:v.sort_values("cell_id").reset_index(drop=True) for k,v in eligible.groupby("stratum")}
N=max(TARGET_PRIMARY,len(groups))
alloc={k:1 for k in groups}; left=N-len(groups)
while left>0:
 cap={k:len(v)-alloc[k] for k,v in groups.items() if len(v)>alloc[k]}
 if not cap: break
 total=sum(len(groups[k]) for k in cap)
 raw={k:left*len(groups[k])/total for k in cap}
 floors={k:min(cap[k],math.floor(raw[k])) for k in cap}
 used=sum(floors.values())
 for k,v in floors.items(): alloc[k]+=v
 left-=used
 if left:
  for k in sorted(cap,key=lambda z:(raw[z]-math.floor(raw[z]),len(groups[z]),z),reverse=True):
   if not left: break
   if alloc[k]<len(groups[k]): alloc[k]+=1;left-=1
rng=np.random.default_rng(SEED); rows=[]
for st,sub in groups.items():
 xy=sub[["centroid_x_m","centroid_y_m"]].to_numpy(float)
 order=[int(rng.integers(len(sub)))]
 while len(order)<len(sub):
  dist=np.sqrt(((xy[:,None,:]-xy[np.array(order)][None,:,:])**2).sum(2)).min(1)
  dist[order]=-1
  order.append(int(np.argmax(dist)))
 n=alloc[st]
 take=min(len(sub),n+min(2,n))
 for j,idx in enumerate(order[:take]):
  x=sub.iloc[idx].drop(labels="geometry").to_dict()
  x.update(candidate_role="PRIMARY" if j<n else "RESERVE",within_stratum_sequence=j+1,stratum_primary_allocation=n)
  rows.append(x)
cand=pd.DataFrame(rows)
cand.insert(0,"candidate_id",[f"JO-P77-{i:03d}" for i in range(1,len(cand)+1)])
primary=cand[cand.candidate_role=="PRIMARY"].copy()
reserve=cand[cand.candidate_role=="RESERVE"].copy()
if len(primary)!=N or primary.cell_id.nunique()!=N: raise RuntimeError("Primary candidate count/uniqueness check failed")
frame_cols=["cell_id","cell_area_km2","record_count","coverage_class","observation_coverage_gap","worldcover_dominant_class","worldcover_dominant_class_name","elevation_band","environment_stratum","elevation_mean_m","slope_mean_deg","source_dataset_count","source_dominance_pct","top4_dataset_concentration_pct","planning_lon","planning_lat"]
frame=eligible[[c for c in frame_cols if c in eligible.columns]].copy()
frame.to_csv(P/"01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv",index=False)
cand.drop(columns="geometry",errors="ignore").to_csv(P/"02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv",index=False)
pd.DataFrame([{"environment_stratum":k,"hex_cells":len(v),"primary_allocation":alloc[k]} for k,v in groups.items()]).to_csv(P/"01_SAMPLING_FRAME/JORDAN_ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv",index=False)
g[g.cell_id.isin(cand.cell_id)].merge(cand[["cell_id","candidate_id","candidate_role","within_stratum_sequence"]],on="cell_id").to_file(P/"02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg",layer="jordan_pilot_candidates",driver="GPKG")
fig,ax=plt.subplots(figsize=(10,10))
g.boundary.plot(ax=ax,color="#b9c0c8",linewidth=.12)
g[g.cell_id.isin(primary.cell_id)].plot(ax=ax,color="#1769aa",edgecolor="white",linewidth=.3)
if len(reserve):g[g.cell_id.isin(reserve.cell_id)].plot(ax=ax,color="#e39b35",edgecolor="white",linewidth=.3)
ax.set_title("Jordan — stratified desktop monitoring candidates",fontsize=15)
ax.text(.01,.01,f"{len(primary)} primary candidates; {len(reserve)} reserves. Desktop screening only; verify habitat, access, permissions and safety.",transform=ax.transAxes,fontsize=8)
ax.set_axis_off()
ax.legend(handles=[Patch(facecolor="#1769aa",label="Primary candidates"),Patch(facecolor="#e39b35",label="Reserve candidates")],loc="lower right")
fig.tight_layout(); fig.savefig(P/"03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png",dpi=300,bbox_inches="tight");plt.close(fig)
summary={"phase":77,"status":"DESKTOP_CANDIDATE_DESIGN_COMPLETE_NOT_FIELD_APPROVED","grid_cells_total":len(grid),"cells_with_complete_environmental_covariates":len(eligible),"excluded_cells_missing_environmental_covariates":int(len(grid)-len(eligible)),"environmental_strata":len(groups),"primary_candidates":len(primary),"reserve_candidates":len(reserve),"seed":SEED,"primary_target":TARGET_PRIMARY,"method":"One candidate per observed land-cover × elevation stratum; remaining primary allocation proportional to eligible stratum cell counts; deterministic maximin spacing between projected centroids. Up to two spatially spread reserve cells per stratum.","field_approved_candidates":0,"permissions":"UNKNOWN","safety":"UNKNOWN","outputs":["01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv","01_SAMPLING_FRAME/JORDAN_ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv","02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv","02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg","03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png"],"limitations":["Candidates are planning locations, not ecological priorities or approved field sites.","Centroids are planning coordinates only; exact field points and habitat must be verified.","No-record cells indicate observation-coverage gaps, not species absence.","No safety, access, permit or field validation is inferred.","WorldCover/DEM strata are desktop environmental context, not habitat suitability."]}
(P/"04_REPORTS/PHASE_77_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS/PHASE_77_REPORT.md").write_text(f"""# Phase 77 — Jordan Desktop Monitoring Candidate Design

**Status:** {summary['status']}

- Jordan 10-km grid cells: {len(grid):,}
- Cells with complete WorldCover and DEM covariates: {len(eligible):,}
- Environmental strata represented: {len(groups)}
- Primary desktop candidates: {len(primary)}
- Reserve candidates: {len(reserve)}
- Field-approved candidates: 0

## Method
One candidate was selected in each observed land-cover × elevation stratum. Remaining primary allocations were distributed approximately in proportion to eligible cell counts. Within each stratum, a deterministic maximin procedure spread candidate centroids spatially (seed {SEED}). Up to two reserve cells per stratum were retained.

## Interpretation and limitations
This is a desktop sampling frame, not a field deployment plan, ecological priority ranking or habitat-suitability model. Candidate centroids are planning coordinates. Habitat, target taxa, methods, seasonal effort, replication, access, permissions and safety require separate expert and field review. Zero-record cells are observation-coverage gaps, not evidence of species absence.

## Outputs
- 01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv
- 01_SAMPLING_FRAME/JORDAN_ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg
- 03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png
""",encoding="utf-8")
qa={"phase":77,"status":"PASS_WITH_SCOPE_LIMITATIONS","grid_cells_total":len(grid),"eligible_cells":len(eligible),"environmental_strata":len(groups),"primary_candidates":len(primary),"reserve_candidates":len(reserve),"all_primary_unique":primary.cell_id.is_unique,"all_candidates_have_centroid_coordinates":bool(cand.planning_lon.notna().all() and cand.planning_lat.notna().all()),"field_approved_count":0,"outputs_exist":all((P/x).exists() for x in summary["outputs"])}
qa["pass"]=qa["all_primary_unique"] and qa["all_candidates_have_centroid_coordinates"] and qa["field_approved_count"]==0 and qa["outputs_exist"]
(P/"04_REPORTS/PHASE_77_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_77_SHA256_MANIFEST.json" and "__pycache__" not in f.parts and f.suffix!=".pyc":
  files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
(P/"PHASE_77_SHA256_MANIFEST.json").write_text(json.dumps({"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"files":files},indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa},ensure_ascii=False))
