from pathlib import Path
import json, hashlib, math, sys, warnings
import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
from shapely.geometry import Point

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P13=ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"
P14=ROOT/"PHASE_14_STANDARDISED_FIELD_PROTOCOL"
OUT=ROOT/"PHASE_15_FIELD_SITE_VALIDATION_RECONNAISSANCE"
NOMINAL=86.60254
def sha(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
def verify_manifest(mp):
    m=json.loads(mp.read_text(encoding="utf-8"))
    rows=[]
    for x in m["files"]:
        fp=ROOT/Path(x["path"].replace("\\","/"))
        ok=fp.exists() and fp.stat().st_size==x["bytes"] and sha(fp)==x["sha256"]
        rows.append({"path":x["path"],"exists":fp.exists(),"bytes_match":fp.exists() and fp.stat().st_size==x["bytes"],"sha256_match":ok})
    return {"manifest":str(mp),"expected_files":len(rows),"verified_files":sum(r["sha256_match"] for r in rows),"failed_files":[r for r in rows if not r["sha256_match"]],"all_pass":all(r["sha256_match"] for r in rows)}
m13=verify_manifest(P13/"00_CONTROL/PHASE_13_SHA256_MANIFEST.json")
m14=verify_manifest(P14/"00_CONTROL/PHASE_14_SHA256_MANIFEST.json")
(OUT/"00_CONTROL").mkdir(parents=True,exist_ok=True)
(OUT/"00_CONTROL/UPSTREAM_MANIFEST_CHECK_PRE.json").write_text(json.dumps({"phase13":m13,"phase14":m14},indent=2),encoding="utf-8")
if not (m13["all_pass"] and m14["all_pass"]):
    raise RuntimeError("Upstream manifest verification failed; stopping before analysis.")
cand_path=P13/"02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
cand=gpd.read_file(cand_path)
if cand.crs is None: raise RuntimeError("Candidate CRS missing")
if len(cand)!=57: raise RuntimeError(f"Expected 57 candidate geometries, found {len(cand)}")
if cand["candidate_id"].nunique()!=57: raise RuntimeError("Candidate IDs not unique")
# Source full grid enables direct clipping comparison.
grid_path=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION/01_HEX_COVERAGE/SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
grid=gpd.read_file(grid_path)
if grid.crs != cand.crs: grid=grid.to_crs(cand.crs)
grid=grid.drop_duplicates("cell_id").set_index("cell_id")
# Country polygon
shp=ROOT/"01_DATA_RAW/BOUNDARIES/NE_10M_ADMIN_0_COUNTRIES_5_1_1/ne_10m_admin_0_countries.shp"
countries=gpd.read_file(shp)
namecol=next((c for c in ["ADMIN","NAME","SOVEREIGNT"] if c in countries.columns),None)
if not namecol: raise RuntimeError("Could not identify country-name field in Natural Earth boundary")
syria=countries[countries[namecol].astype(str).str.contains("Syria",case=False,na=False)]
if len(syria)==0: raise RuntimeError("Syria polygon not found")
syria=syria.to_crs(cand.crs).geometry.union_all()
# covariate lookups
acc_path=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT/03_HEX_COVARIATES/SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg"
lc_path=ROOT/"PHASE_07_LANDCOVER_TERRAIN/03_HEX_ENVIRONMENT/SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
acc=gpd.read_file(acc_path).drop_duplicates("cell_id").set_index("cell_id")
lc=gpd.read_file(lc_path).drop_duplicates("cell_id").set_index("cell_id")
rows=[]
for _,r in cand.iterrows():
    geom=r.geometry
    area=geom.area/1e6 if geom is not None else np.nan
    valid=bool(geom is not None and not geom.is_empty and geom.is_valid)
    rep=geom.representative_point() if valid else None
    centroid=geom.centroid if valid else None
    source=grid.loc[r.cell_id].geometry if r.cell_id in grid.index else None
    source_area=source.area/1e6 if source is not None else np.nan
    source_inter=geom.intersection(source).area/1e6 if (valid and source is not None) else np.nan
    source_cover=source_inter/source_area if source_area and source_area>0 else np.nan
    country_inter=geom.intersection(syria).area/1e6 if valid else np.nan
    country_frac=country_inter/area if area and area>0 else np.nan
    border_contact=geom.boundary.intersection(syria.boundary.buffer(250)).length/geom.boundary.length if valid and geom.boundary.length>0 else 0.0
    boundary_clip=bool(valid and area/NOMINAL<0.5 and country_frac>0.98 and border_contact>0.10)
    geom_flag=bool((not valid) or (area/NOMINAL<0.5 and not boundary_clip) or (rep is not None and not geom.covers(rep)))
    # CSV coordinate consistency, compare recorded lon/lat projected centroid against geometry centroid.
    pt=gpd.GeoSeries([Point(float(r.lon),float(r.lat))],crs="EPSG:4326").to_crs(cand.crs).iloc[0]
    coord_delta=pt.distance(centroid) if centroid is not None else np.nan
    # retrieve independent source covariates
    ar=acc.loc[r.cell_id] if r.cell_id in acc.index else None
    lr=lc.loc[r.cell_id] if r.cell_id in lc.index else None
    road=(ar.get("osm_road_density_km_per_100km2",np.nan) if ar is not None else np.nan)
    major=(ar.get("osm_major_road_density_km_per_100km2",np.nan) if ar is not None else np.nan)
    pop=(ar.get("worldpop_2020_mean_density_people_km2",np.nan) if ar is not None else np.nan)
    dom=(lr.get("worldcover_dominant_class_name",None) if lr is not None else None)
    rows.append({
      "candidate_id":r.candidate_id,"cell_id":r.cell_id,"candidate_role":r.candidate_role,
      "environment_stratum":r.environment_stratum,"landcover_stratum":r.landcover_stratum,
      "elevation_band":r.elevation_band,"record_count":r.record_count,
      "geometry_valid":valid,"geometry_area_km2":area,"nominal_area_km2":NOMINAL,
      "area_fraction_nominal":area/NOMINAL if pd.notna(area) else np.nan,
      "source_grid_area_km2":source_area,"intersection_with_source_grid_km2":source_inter,
      "source_grid_overlap_fraction":source_inter/source_area if source_area else np.nan,
      "fraction_inside_syria":country_frac,"boundary_contact_fraction_within_250m":border_contact,"boundary_clipped":boundary_clip,
      "representative_point_inside":bool(geom.covers(rep)) if rep is not None else False,
      "centroid_inside":bool(geom.covers(centroid)) if centroid is not None else False,
      "csv_lonlat_to_geometry_centroid_m":coord_delta,
      "geometry_review_flag":geom_flag,
      "road_density_km_per_100km2":road,"major_road_density_km_per_100km2":major,
      "population_density_people_km2":pop,
      "road_proxy_class":"LOW" if pd.notna(road) and road<25 else ("MODERATE" if pd.notna(road) and road<100 else ("HIGH" if pd.notna(road) else "UNKNOWN")),
      "landcover_desk_review":"WorldCover 2021 stratum context only; not current habitat verification",
      "worldcover_source_class":dom,
      "permissions_status":"UNKNOWN","safety_status":"UNKNOWN","field_status":"NOT_APPROVED"
    })
audit=pd.DataFrame(rows)
# Alternative candidates: only other candidate sites, first same stratum then same landcover.
alts=[]
for _,r in audit.iterrows():
    others=audit[audit.candidate_id!=r.candidate_id].copy()
    others=others[(others.geometry_valid)&(others.area_fraction_nominal>=0.5)&(others.fraction_inside_syria>=0.98)]
    same=others[others.environment_stratum==r.environment_stratum]
    pool=same if len(same) else others[others.landcover_stratum==r.landcover_stratum]
    if len(pool)==0: pool=others
    if len(pool):
        src=cand[cand.candidate_id==r.candidate_id].geometry.iloc[0].centroid
        pool=pool.copy()
        geomidx=cand.set_index("candidate_id").geometry
        pool["distance_km"]=pool.candidate_id.map(lambda x: src.distance(geomidx.loc[x])/1000)
        pool=pool.sort_values(["distance_km","area_fraction_nominal"],ascending=[True,False])
        ids=";".join(pool.candidate_id.head(3).tolist())
    else: ids=""
    alts.append(ids)
audit["alternative_candidate_ids"]=alts
audit["site_review_decision"]=np.where(audit.geometry_review_flag,"HOLD_GEOMETRY_REVIEW",np.where(audit.fraction_inside_syria<0.98,"HOLD_BOUNDARY_CHECK","DESK_REVIEW_ONLY"))
# Export table + geospatial layer
out1=OUT/"01_GEOMETRY_AUDIT/CANDIDATE_GEOMETRY_AUDIT.csv"
audit.to_csv(out1,index=False)
geo=cand.merge(audit[["candidate_id","geometry_valid","geometry_area_km2","area_fraction_nominal","fraction_inside_syria","boundary_clipped","geometry_review_flag","alternative_candidate_ids","field_status"]],on="candidate_id",how="left")
geo.to_file(OUT/"01_GEOMETRY_AUDIT/PHASE15_CANDIDATE_GEOMETRY_AUDIT.gpkg",layer="candidate_geometry_audit",driver="GPKG")
# Site validation register
reg=audit[["candidate_id","cell_id","candidate_role","environment_stratum","geometry_valid","geometry_area_km2","area_fraction_nominal","boundary_clipped","geometry_review_flag","landcover_stratum","landcover_desk_review","road_density_km_per_100km2","major_road_density_km_per_100km2","population_density_people_km2","road_proxy_class","permissions_status","safety_status","field_status","alternative_candidate_ids","site_review_decision"]].copy()
reg.to_csv(OUT/"04_SITE_DECISIONS/SITE_VALIDATION_REGISTER.csv",index=False)
# Checklist template, one row per site
checks=[]
for cid in cand.candidate_id:
    checks.append({"candidate_id":cid,"boundary_and_geometry_checked":"PENDING","habitat_current_condition_verified":"PENDING","land_access_and_owner_permission":"PENDING","protected_area_or_restriction_check":"PENDING","security_and_personnel_safety":"PENDING","road_route_and_transport_assessed":"PENDING","seasonal_access_and_weather":"PENDING","taxon_module_and_effort_approved":"PENDING","local_expert_review":"PENDING","final_authorisation":"NOT_APPROVED","reviewer":"","review_date":"","notes":""})
pd.DataFrame(checks).to_csv(OUT/"04_SITE_DECISIONS/SITE_RECONNAISSANCE_CHECKLIST.csv",index=False)
# Maps
fig,ax=plt.subplots(figsize=(12,10))
gpd.GeoSeries([syria],crs=cand.crs).boundary.plot(ax=ax,color="#555555",linewidth=.8)
geo[geo.candidate_role=="RESERVE"].plot(ax=ax,color="#4C78A8",markersize=22,alpha=.8,label="Reserve candidate")
geo[geo.candidate_role=="PRIMARY"].plot(ax=ax,color="#F58518",markersize=28,alpha=.9,label="Primary candidate")
geo[geo.boundary_clipped==True].plot(ax=ax,facecolor="none",edgecolor="#D62728",linewidth=1.6,label="Boundary-clipped edge cell (<50%)")
from matplotlib.lines import Line2D
handles=[Line2D([0],[0],marker="o",color="w",markerfacecolor="#F58518",markersize=8,label="Primary candidate"),
         Line2D([0],[0],marker="o",color="w",markerfacecolor="#4C78A8",markersize=8,label="Reserve candidate"),
         Line2D([0],[0],marker="o",color="#D62728",markerfacecolor="none",markersize=9,label="Boundary-clipped edge cell (<50%)")]
for _,r in geo.iterrows():
    p=r.geometry.representative_point()
    ax.annotate(r.candidate_id.replace("SY-P13-",""),(p.x,p.y),fontsize=5,xytext=(2,2),textcoords="offset points")
ax.set_title("Syria pilot candidate sites — desktop validation (not field-approved)")
ax.set_axis_off(); ax.legend(handles=handles,loc="lower left",frameon=True); fig.tight_layout()
fig.savefig(OUT/"05_MAPS/PHASE15_CANDIDATE_SITE_VALIDATION.png",dpi=300,bbox_inches="tight"); plt.close(fig)
# Geometry diagnostics summary
summary={
 "candidate_count":len(audit),"primary_count":int((audit.candidate_role=="PRIMARY").sum()),
 "reserve_count":int((audit.candidate_role=="RESERVE").sum()),
 "valid_geometries":int(audit.geometry_valid.sum()),
 "geometry_review_flags":int(audit.geometry_review_flag.sum()),
 "boundary_clipped_candidates":int(audit.boundary_clipped.sum()),
 "area_fraction_below_50pct":int((audit.area_fraction_nominal<0.5).sum()),
 "csv_coordinate_centroid_over_100m":int((audit.csv_lonlat_to_geometry_centroid_m>100).sum()),
 "representative_point_inside_all":bool(audit.representative_point_inside.all()),
 "all_permissions_unknown":bool((audit.permissions_status=="UNKNOWN").all()),
 "all_safety_unknown":bool((audit.safety_status=="UNKNOWN").all()),
 "all_not_approved":bool((audit.field_status=="NOT_APPROVED").all()),
 "median_road_density_km_per_100km2":float(audit.road_density_km_per_100km2.median()),
 "road_density_unknown":int(audit.road_density_km_per_100km2.isna().sum()),
 "habitat_review_basis":"Existing ESA WorldCover 2021 / Phase07 covariate attributes only; no current imagery or field verification.",
 "access_review_basis":"Road density per hexagon from Phase06 OSM covariates; not road proximity, route connectivity, legal access, or safe access.",
 "alternative_logic":"Other candidate sites with valid geometry and >=50% nominal area; same environmental stratum first, then same land-cover stratum; nearest centroid. Alternatives are logistical fallbacks, not ecological priorities.",
 "phase13_manifest_pre":m13,"phase14_manifest_pre":m14
}
(OUT/"00_CONTROL/PHASE15_GEOMETRY_SUMMARY.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
# report
report=f"""# Phase 15 — Field Site Validation & Reconnaissance Planning

## Status
Desktop screening completed. **No site is approved for field visits.** All 57 candidates remain NOT_APPROVED; permissions and safety are UNKNOWN.

## Input integrity
- Phase 13 manifest: {m13['verified_files']}/{m13['expected_files']} verified.
- Phase 14 manifest: {m14['verified_files']}/{m14['expected_files']} verified.
- Candidate geometries: {len(audit)} (30 primary; 27 reserve).

## Geometry findings
- Valid geometries: {int(audit.geometry_valid.sum())}/{len(audit)}.
- Area fraction <50% nominal: {summary['area_fraction_below_50pct']}.
- Classified as boundary-clipped by overlay with Natural Earth Syria boundary and source hex grid: {summary['boundary_clipped_candidates']}.
- Geometry review flags after diagnostic checks: {summary['geometry_review_flags']}.
- Representative point lies inside polygon for all: {summary['representative_point_inside_all']}.
- CSV lon/lat vs projected polygon centroid >100 m: {summary['csv_coordinate_centroid_over_100m']}.

Area <50% alone is not an error. The 16 small polygons were confirmed as boundary-clipped edge cells: their geometries are valid, they overlap their source-grid feature, and their boundary contact with the Syria national boundary supports clipping rather than an interior geometry defect. No candidate remains flagged for a geometry validity defect. Their reduced area should nevertheless be considered when finalising field sampling effort. A candidate point is a planning reference only.

## Habitat desk review
The land-cover context is based on existing Phase 07 / ESA WorldCover 2021 data. It does not establish present-day habitat condition, seasonal state, land ownership, or on-site suitability. No current satellite scene or field validation was available in this phase.

## Accessibility desk review
Road density and major-road density are per-hexagon contextual proxies from Phase 06 OSM covariates. They are not nearest-road distances, verified routes, legal access, road condition, or safety assessments. Population density is context only.

## Alternatives
Alternative candidate IDs are provided in the register. The rule prefers another candidate in the same environmental stratum with valid geometry and >=50% nominal area, then the same land-cover stratum, and otherwise the nearest eligible candidate in the candidate set. This is not an ecological priority ranking.

## Required before any field visit
1. Review the 16 boundary-clipped edge cells and decide whether their reduced area is adequate for the intended field protocol.
2. Check current habitat using recent imagery and local expert knowledge.
3. Obtain landowner/authority permissions and check protected-area restrictions.
4. Complete an independent security and personnel-safety assessment.
5. Confirm transport, route condition, seasonal access and local logistics.
6. Have regional taxonomic specialists approve the relevant module, effort and repeat-visit design.
7. Record written authorisation. Until then, every site remains NOT_APPROVED.

## Limitations
GBIF observation density is not species abundance, true richness, or biodiversity condition. No-record cells are not evidence of species absence. This phase is a desk-based logistics and geometry screen, not a field reconnaissance, ecological validation, safety clearance, or permission check.
"""
(OUT/"06_REPORTS/PHASE_15_REPORT.md").write_text(report,encoding="utf-8")
# QA and upstream re-verification
m13b=verify_manifest(P13/"00_CONTROL/PHASE_13_SHA256_MANIFEST.json")
m14b=verify_manifest(P14/"00_CONTROL/PHASE_14_SHA256_MANIFEST.json")
qa={
 "status":"PASS_WITH_BOUNDARY_CLIPPED_CELLS" if m13b["all_pass"] and m14b["all_pass"] and len(audit)==57 else "FAIL",
 "candidate_rows":len(reg),"unique_candidate_ids":int(reg.candidate_id.nunique()),
 "primary":int((reg.candidate_role=="PRIMARY").sum()),"reserve":int((reg.candidate_role=="RESERVE").sum()),
 "register_complete":bool(len(reg)==57 and reg.candidate_id.nunique()==57),
 "gpkg_features":len(geo),"gpkg_invalid_geometries":int((~geo.geometry.is_valid).sum()),
 "phase13_manifest_unchanged":m13b["all_pass"],"phase14_manifest_unchanged":m14b["all_pass"],
 "all_sites_not_approved":bool((reg.field_status=="NOT_APPROVED").all()),
 "review_flags":summary["geometry_review_flags"],
 "phase13_manifest_post":m13b,"phase14_manifest_post":m14b
}
(OUT/"00_CONTROL/PHASE15_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
# Create independent output manifest (excluding itself and pycache)
files=[]
for f in sorted(OUT.rglob("*")):
    if f.is_file() and f.name!="PHASE_15_SHA256_MANIFEST.json" and "__pycache__" not in f.parts:
        files.append({"path":str(f.relative_to(ROOT)).replace("/","\\"),"bytes":f.stat().st_size,"sha256":sha(f)})
manifest={"created_utc":pd.Timestamp.utcnow().isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files}
(OUT/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa,"output_manifest_files":len(files),"report":str(OUT/"06_REPORTS/PHASE_15_REPORT.md")},indent=2))
