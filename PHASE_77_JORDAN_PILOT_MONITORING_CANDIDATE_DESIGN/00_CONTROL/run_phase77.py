from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,math,hashlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_77_JORDAN_PILOT_MONITORING_CANDIDATE_DESIGN"
GRID=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg"
ENV=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"/"03_HEX_ENVIRONMENT"/"JORDAN_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv"
SEED=73026;TARGET_PRIMARY=30
grid=gpd.read_file(GRID,layer="jordan_gbif_10km_hex_coverage")
env=pd.read_csv(ENV)
g=grid.merge(env,on="cell_id",how="left",suffixes=("","_env"))
if len(g)!=len(grid) or g.worldcover_dominant_class_name.isna().any() or g.elevation_band.isna().any():raise RuntimeError("Environmental join incomplete.")
g=g.to_crs(6933);c=g.geometry.centroid;g["cx"]=c.x;g["cy"]=c.y
ll=c.to_crs(4326);g["lon"]=ll.x;g["lat"]=ll.y
g["environment_stratum"]=g["environment_stratum"].fillna("Unclassified")
g["environmental_no_record_cell"]=(g["record_count"]==0).astype(int)
N=max(TARGET_PRIMARY,g.environment_stratum.nunique())
groups={k:v.sort_values("cell_id").reset_index(drop=True) for k,v in g.groupby("environment_stratum")}
if any(len(v)==0 for v in groups.values()):raise RuntimeError("Empty environmental stratum")
alloc={k:1 for k in groups};left=N-len(groups)
while left:
 cap={k:len(v)-alloc[k] for k,v in groups.items() if len(v)>alloc[k]}
 if not cap:break
 total=sum(len(groups[k]) for k in cap);raw={k:left*len(groups[k])/total for k in cap}
 floors={k:min(cap[k],math.floor(raw[k])) for k in cap};used=sum(floors.values())
 for k,v in floors.items():alloc[k]+=v
 left-=used
 if left:
  for k in sorted(cap,key=lambda z:(raw[z]-math.floor(raw[z]),len(groups[z]),z),reverse=True):
   if not left:break
   if alloc[k]<len(groups[k]):alloc[k]+=1;left-=1
rng=np.random.default_rng(SEED);rows=[]
for st,sub in groups.items():
 xy=sub[["cx","cy"]].to_numpy(float);order=[int(rng.integers(len(sub)))]
 while len(order)<len(sub):
  dist=np.sqrt(((xy[:,None,:]-xy[np.array(order)][None,:,:])**2).sum(2)).min(1);dist[order]=-1;order.append(int(np.argmax(dist)))
 n=alloc[st];max_extra=min(2,n)
 for j,idx in enumerate(order[:min(len(sub),n+max_extra)]):
  x=sub.iloc[idx].drop(labels="geometry").to_dict()
  x.update(candidate_role="PRIMARY" if j<n else "RESERVE",within_stratum_sequence=j+1,stratum_primary_allocation=n,field_status="NOT_APPROVED",permission_status="UNKNOWN",safety_status="UNKNOWN")
  rows.append(x)
s=pd.DataFrame(rows);s.insert(0,"candidate_id",[f"JO-P77-{i:03d}" for i in range(1,len(s)+1)])
primary=s[s.candidate_role=="PRIMARY"].copy();reserve=s[s.candidate_role=="RESERVE"].copy()
if len(primary)!=N or not primary.cell_id.is_unique:raise RuntimeError("Primary candidate validation failed")
frame_cols=["cell_id","cell_area_km2","record_count","coverage_class","worldcover_dominant_class_name","elevation_mean_m","elevation_band","environment_stratum","environmental_no_record_cell","unique_dataset_keys","unique_species_keys","dominant_dataset_key","dominant_dataset_share_pct","lon","lat"]
g[frame_cols].to_csv(P/"01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv",index=False)
s.to_csv(P/"02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv",index=False)
cand=g[g.cell_id.isin(s.cell_id)].merge(s[["cell_id","candidate_id","candidate_role","within_stratum_sequence","field_status","permission_status","safety_status"]],on="cell_id",how="left")
cand.to_file(P/"02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg",layer="jordan_pilot_candidates",driver="GPKG")
pd.DataFrame([["visit_date_local","Field visit date"],["observer_ids","Survey team"],["taxonomic_group","Target group"],["survey_method","Standardised method"],["effort_minutes","Search effort"],["weather_conditions","Weather"],["habitat_verified","Verify mapped habitat"],["access_route_verified","Confirm safe/legal access and permissions"],["gps_latitude","Actual field GPS latitude"],["gps_longitude","Actual field GPS longitude"],["gps_accuracy_m","GPS horizontal accuracy"],["zero_detection","Record zero detections only after completed protocol"],["deviations","Protocol deviations"]],columns=["field","definition"]).to_csv(P/"02_CANDIDATE_SITES/FIELD_VISIT_DATA_DICTIONARY.csv",index=False)
fig,ax=plt.subplots(figsize=(10,10));g.boundary.plot(ax=ax,color="#b9c0c8",linewidth=.12);g[g.cell_id.isin(primary.cell_id)].plot(ax=ax,color="#1769aa",edgecolor="white",linewidth=.3,label="Primary");g[g.cell_id.isin(reserve.cell_id)].plot(ax=ax,color="#e39b35",edgecolor="white",linewidth=.3,label="Reserve")
ax.set_title("Jordan pilot field sampling candidates",fontsize=15);ax.text(.01,.01,f"{len(primary)} primary; {len(reserve)} reserve. All sites remain NOT_APPROVED.",transform=ax.transAxes,fontsize=8);ax.set_axis_off();ax.legend(handles=[Patch(facecolor="#1769aa",label="Primary candidates"),Patch(facecolor="#e39b35",label="Reserve candidates")],loc="lower right");fig.tight_layout();fig.savefig(P/"03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png",dpi=300,bbox_inches="tight");plt.close(fig)
alloc_df=s.groupby(["environment_stratum","candidate_role"]).size().unstack(fill_value=0).reset_index()
alloc_df.to_csv(P/"01_SAMPLING_FRAME/ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv",index=False)
summary={"phase":77,"status":"PILOT_DESIGN_CANDIDATES_NOT_FIELD_APPROVED","grid_cells":len(g),"analytical_records":int(g.record_count.sum()),"environmental_strata":len(groups),"primary_candidates":len(primary),"reserve_candidates":len(reserve),"selection_method":"One candidate per environmental stratum, remaining primary allocation proportional to stratum cell counts; deterministic maximin spacing within strata, following the Syria Phase 13 method.","seed":SEED,"target_primary_minimum":TARGET_PRIMARY,"primary_allocation_by_stratum":alloc,"no_record_primary_candidates":int(primary.environmental_no_record_cell.sum()),"no_record_reserve_candidates":int(reserve.environmental_no_record_cell.sum()),"field_approved_count":0,"permission_status":"UNKNOWN","safety_status":"UNKNOWN","caveats":["Candidates are a desktop sampling frame, not ecological priorities or approved field sites.","Centroids are planning coordinates only; verify exact points, access, permissions and safety.","No GBIF records do not prove species absence.","Documented taxa and record counts are not unbiased richness or abundance.","Target taxa, methods, effort, seasons, replication and budget remain to be agreed.","Jordan data source is a time-bounded public GBIF API snapshot, not a registered bulk download."]}
(P/"04_REPORTS/PHASE_77_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"PHASE_77_REPORT.md").write_text(f"""# Phase 77 — Jordan Pilot Field Sampling Design

**Status:** {summary['status']}

- Grid cells: {len(g)}
- Environmental strata: {len(groups)}
- Primary candidates: {len(primary)}
- Reserve candidates: {len(reserve)}
- Primary candidates in no-record cells: {summary['no_record_primary_candidates']}
- Reserve candidates in no-record cells: {summary['no_record_reserve_candidates']}

## Method
The Syria Phase 13 approach was transferred: one primary candidate per environmental stratum, remaining primary allocation approximately proportional to stratum cell counts, and deterministic maximin spacing between cell centroids within strata (seed {SEED}). The primary sample size is at least {TARGET_PRIMARY}; it is increased if required to represent every observed stratum.

## Outputs
- 01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv
- 01_SAMPLING_FRAME/ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg
- 02_CANDIDATE_SITES/FIELD_VISIT_DATA_DICTIONARY.csv
- 03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png

## Mandatory pre-field review
Confirm target taxa, methods, effort, seasons and replication; verify actual habitat and exact field points; confirm safe/legal access and permissions; define non-detection and effort recording; revise sample size against budget and field-team capacity.

## Limitations
No candidate is field-approved. Permission and safety are UNKNOWN. Satellite imagery is not yet integrated for Jordan. GBIF record gaps do not prove species absence. The underlying Jordan records are a public API snapshot, not a registered GBIF bulk download.
""",encoding="utf-8")
qa={"phase":77,"status":"PASS_WITH_FIELD_LIMITATIONS","grid_cells":len(g),"primary_candidates":len(primary),"reserve_candidates":len(reserve),"strata":len(groups),"unique_primary_cells":int(primary.cell_id.nunique()),"all_strata_have_primary":primary.environment_stratum.nunique()==len(groups),"all_field_not_approved":bool((s.field_status=="NOT_APPROVED").all()),"all_permissions_unknown":bool((s.permission_status=="UNKNOWN").all()),"all_safety_unknown":bool((s.safety_status=="UNKNOWN").all()),"gpkg_exists":(P/"02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg").exists(),"map_exists":(P/"03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png").exists()}
qa["pass"]=all(qa[k] for k in ["unique_primary_cells","all_strata_have_primary","all_field_not_approved","all_permissions_unknown","all_safety_unknown","gpkg_exists","map_exists"])
(P/"04_REPORTS/PHASE_77_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa},ensure_ascii=False))
