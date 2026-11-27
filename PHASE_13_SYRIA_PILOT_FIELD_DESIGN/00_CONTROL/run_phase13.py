from pathlib import Path
import json,hashlib,math
import numpy as np,pandas as pd,geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); O=R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"; N=30; SEED=13026
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def verify():
 out={}
 for ph in ["09_SOURCE_AND_SPATIAL_EFFECTS","10_ENVIRONMENTAL_REPRESENTATION_GAPS","11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"]:
  folder=next(R.glob("PHASE_"+ph))
  m=json.loads((folder/"00_CONTROL"/("PHASE_"+ph[:2]+"_SHA256_MANIFEST.json")).read_text(encoding="utf-8-sig"))
  rows=[]
  for x in m["files"]:
   f=R/Path(x["path"]); ok=f.exists() and sha(f)==x["sha256"]
   rows.append(ok)
  out[ph]={"files":len(rows),"verified":sum(rows),"all_match":all(rows)}
 return out
before=verify()
if not all(x["all_match"] for x in before.values()):raise RuntimeError("Upstream SHA verification failed.")
grid=gpd.read_file(R/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION/01_HEX_COVERAGE/SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg")
d=pd.read_csv(R/"PHASE_12_MONITORING_DESIGN_FRAMEWORK/01_DIMENSIONAL_METRICS/SYRIA_HEX_MONITORING_DIMENSIONS.csv")
g=grid[["cell_id","geometry"]].merge(d,on="cell_id",how="left")
if len(g)!=2289 or g.environment_stratum.isna().any():raise RuntimeError("Grid join incomplete.")
g=g.to_crs(6933); c=g.geometry.centroid; g["cx"]=c.x;g["cy"]=c.y
ll=c.to_crs(4326);g["lon"]=ll.x;g["lat"]=ll.y
g["stratum"]=g.environment_stratum.fillna("Unclassified")
cols=["cell_id","cell_area_km2","record_count","stratum","landcover_stratum","elevation_band","environmental_no_record_cell","environmental_gap_flag_pct","source_dataset_count","source_dominance_pct","temporal_year_missing_pct","temporal_recent_2021_2026_share_pct","coordinate_uncertainty_missing_pct","coordinate_known_le_1km_share_pct","taxonomic_documented_species_count","access_road_density_km_per_100km2","access_population_density_people_km2","lon","lat"]
g[cols].to_csv(O/"01_SAMPLING_FRAME/SYRIA_ALL_HEXAGON_SAMPLING_FRAME.csv",index=False)
groups={k:v.sort_values("cell_id").reset_index(drop=True) for k,v in g.groupby("stratum")}
if len(groups)>N:raise RuntimeError("More strata than primary sites; revise pilot sample size.")
alloc={k:1 for k in groups}; left=N-len(groups)
while left:
 cap={k:len(v)-alloc[k] for k,v in groups.items() if len(v)>alloc[k]}
 if not cap:break
 total=sum(len(groups[k]) for k in cap); raw={k:left*len(groups[k])/total for k in cap}
 floors={k:min(cap[k],math.floor(raw[k])) for k in cap}; used=sum(floors.values())
 for k,v in floors.items():alloc[k]+=v
 left-=used
 if left:
  for k in sorted(cap,key=lambda z:(raw[z]-math.floor(raw[z]),len(groups[z]),z),reverse=True):
   if not left:break
   if alloc[k]<len(groups[k]):alloc[k]+=1;left-=1
rng=np.random.default_rng(SEED); rows=[]
for st,sub in groups.items():
 xy=sub[["cx","cy"]].to_numpy(float); order=[int(rng.integers(len(sub)))]
 while len(order)<len(sub):
  dist=np.sqrt(((xy[:,None,:]-xy[np.array(order)][None,:,:])**2).sum(2)).min(1);dist[order]=-1;order.append(int(np.argmax(dist)))
 n=alloc[st]
 for j,idx in enumerate(order[:min(len(sub),n+min(2,n))]):
  x=sub.iloc[idx].drop(labels="geometry").to_dict()
  x.update(candidate_role="PRIMARY" if j<n else "RESERVE",within_stratum_sequence=j+1,stratum_primary_allocation=n)
  rows.append(x)
s=pd.DataFrame(rows);s.insert(0,"candidate_id",[f"SY-P13-{i:03d}" for i in range(1,len(s)+1)])
p=s[s.candidate_role=="PRIMARY"].copy();r=s[s.candidate_role=="RESERVE"].copy()
if len(p)!=N or not p.cell_id.is_unique:raise RuntimeError("Primary candidate validation failed.")
s.to_csv(O/"02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv",index=False)
g[g.cell_id.isin(s.cell_id)].merge(s[["cell_id","candidate_id","candidate_role","within_stratum_sequence"]],on="cell_id").to_file(O/"02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg",layer="pilot_candidates",driver="GPKG")
pd.DataFrame([["visit_date_local","Field visit date"],["observer_ids","Survey team"],["taxonomic_group","Target group"],["survey_method","Standardised method"],["effort_minutes","Search effort"],["weather_conditions","Weather"],["habitat_verified","Verify mapped habitat"],["access_route_verified","Confirm safe/legal access and permissions"],["gps_latitude","Actual field GPS latitude"],["gps_longitude","Actual field GPS longitude"],["gps_accuracy_m","GPS horizontal accuracy"],["zero_detection","Record zero detections only after completed protocol"],["deviations","Protocol deviations"]],columns=["field","definition"]).to_csv(O/"02_CANDIDATE_SITES/FIELD_VISIT_DATA_DICTIONARY.csv",index=False)
fig,ax=plt.subplots(figsize=(10,10));g.boundary.plot(ax=ax,color="#b9c0c8",linewidth=.12);g[g.cell_id.isin(p.cell_id)].plot(ax=ax,color="#1769aa",edgecolor="white",linewidth=.3,label="Primary");g[g.cell_id.isin(r.cell_id)].plot(ax=ax,color="#e39b35",edgecolor="white",linewidth=.3,label="Reserve")
ax.set_title("Syria pilot field sampling candidates",fontsize=15);ax.text(.01,.01,"30 primary candidates; reserves shown. Verify habitat, access, permissions and safety.",transform=ax.transAxes,fontsize=8);ax.set_axis_off();ax.legend(handles=[Patch(facecolor="#1769aa",label="Primary candidates"),Patch(facecolor="#e39b35",label="Reserve candidates")],loc="lower right");fig.tight_layout();fig.savefig(O/"03_MAPS/SYRIA_PILOT_STRATIFIED_CANDIDATES.png",dpi=300,bbox_inches="tight");plt.close(fig)
s.groupby(["stratum","candidate_role"]).size().unstack(fill_value=0).reset_index().to_csv(O/"01_SAMPLING_FRAME/ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv",index=False)
after=verify()
if not all(x["all_match"] for x in after.values()):raise RuntimeError("Upstream files changed during phase.")
summary={"phase":13,"status":"PILOT_DESIGN_CANDIDATES_NOT_FIELD_APPROVED","hexagons":len(g),"analytical_subset_records":int(g.record_count.sum()),"environmental_strata":len(groups),"primary_candidates":len(p),"reserve_candidates":len(r),"method":"One candidate per environmental stratum, remaining allocation proportional to stratum cell counts; deterministic maximin spacing within strata.","seed":SEED,"primary_allocation_by_stratum":alloc,"upstream_integrity_before":before,"upstream_integrity_after":after,"caveats":["Candidates are not ecological priorities or approved field sites.","Centroids are planning coordinates only; verify exact points, access, permissions and safety.","No GBIF records do not prove species absence.","Documented species counts are not unbiased richness or abundance.","Syria-only; Jordan pending.","Target taxa, methods, effort, seasons, replication and budget remain to be agreed."]}
(O/"04_REPORTS/PHASE13_SUMMARY.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
report=f"""# Phase 13 â€” Syria Pilot Field Sampling Design

**Status: PILOT DESIGN CANDIDATES â€” NOT FIELD APPROVED.**

## Basis
- {len(g):,} analytical hexagons and {int(g.record_count.sum()):,} records in the established Syria subset.
- {len(groups)} observed environmental strata.
- {len(p)} primary candidates and {len(r)} reserve candidates.

## Selection method
One candidate is allocated initially to each observed land-cover Ã— elevation stratum. Remaining primary allocations are distributed approximately in proportion to the number of hexagons in each stratum. Within each stratum, cells are selected using deterministic maximin spacing between projected centroids (seed {SEED}). Reserve candidates are subsequent spatially spread alternatives. Road density and population are context only and do not determine ecological value or site selection.

## Outputs
- 01_SAMPLING_FRAME/SYRIA_ALL_HEXAGON_SAMPLING_FRAME.csv
- 01_SAMPLING_FRAME/ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv
- 02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv
- 02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg
- 02_CANDIDATE_SITES/FIELD_VISIT_DATA_DICTIONARY.csv
- 03_MAPS/SYRIA_PILOT_STRATIFIED_CANDIDATES.png

## Mandatory pre-field review
Confirm target taxa, methods, effort, seasons and replication; verify actual habitat and exact field points; confirm safe/legal access and permissions; define non-detection and effort recording; revise sample size against budget and field-team capacity.

## Limitations
GBIF occurrence density is not abundance or true richness. No-record cells do not prove species absence. A zero field detection is interpretable only after a defined completed protocol. This design is Syria-only; Jordan is pending harmonised acquisition and processing. No field deployment is authorised by this analytical output.

## Integrity
Phase 09, 10 and 11 manifests were checked before and after processing. No upstream files were edited.
"""
(O/"PHASE_13_REPORT.md").write_text(report,encoding="utf-8")
qa={"status":"PASS","hexagons":len(g),"primary_candidates":len(p),"reserve_candidates":len(r),"strata":len(groups),"unique_primary_cells":int(p.cell_id.nunique()),"upstream_integrity_before":before,"upstream_integrity_after":after,"checks":{"exactly_30_primary":len(p)==30,"all_strata_represented":p.stratum.nunique()==len(groups),"upstream_manifests_intact":all(x["all_match"] for x in after.values())}}
(O/"00_CONTROL/PHASE_13_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_13_SHA256_MANIFEST.json":files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"00_CONTROL/PHASE_13_SHA256_MANIFEST.json").write_text(json.dumps({"created_utc":datetime.now(timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"QA":qa,"primary_preview":p[["candidate_id","cell_id","stratum"]].head(8).to_dict("records"),"manifest_files":len(files),"map":str(O/"03_MAPS/SYRIA_PILOT_STRATIFIED_CANDIDATES.png")},indent=2))






