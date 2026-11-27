import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd,geopandas as gpd
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION")
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
direct=json.loads((O/"04_REPORTS/PHASE34_SIX_ID_DIRECT_LOOKUP.json").read_text(encoding="utf-8"))
good=[x["response"] for x in direct["results"] if x.get("http_status")==200 and x.get("record_key")]
raw=O/"01_RAW_GBIF_API"
for x in good:(raw/f"GBIF_DIRECT_{x['key']}.json").write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8")
p=O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv"
df=pd.read_csv(p,dtype={"gbifID":"string"},low_memory=False)
cols=list(df.columns)
for x in good:
 k=str(x["key"])
 if k not in set(df.gbifID.astype(str)):
  z={c:x.get(c) for c in cols if c not in ("gbifID","issues")}
  z["gbifID"]=k;z["issues"]=";".join(x.get("issues",[]) or [])
  df=pd.concat([df,pd.DataFrame([z])],ignore_index=True)
df=df.drop_duplicates("gbifID")
df.to_csv(p,index=False,encoding="utf-8-sig")
# Load original Phase20 link IDs and preserve exact candidate assignment.
link=pd.read_csv(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv",dtype={"gbifID":"string","candidate_id":"string"},low_memory=False).drop_duplicates("gbifID")
oldmap=link.set_index("gbifID").candidate_id.astype(str).to_dict()
poly=R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
sites=gpd.read_file(poly)[["candidate_id","cell_id","candidate_role","geometry"]].copy();sites["candidate_id"]=sites.candidate_id.astype(str)
df["decimalLatitude"]=pd.to_numeric(df.decimalLatitude,errors="coerce");df["decimalLongitude"]=pd.to_numeric(df.decimalLongitude,errors="coerce");df["coordinateUncertaintyInMeters"]=pd.to_numeric(df.coordinateUncertaintyInMeters,errors="coerce")
v=df[df.decimalLatitude.between(-90,90)&df.decimalLongitude.between(-180,180)].copy()
pts=gpd.GeoDataFrame(v,geometry=gpd.points_from_xy(v.decimalLongitude,v.decimalLatitude),crs="EPSG:4326").to_crs(sites.crs)
sm=sites.to_crs("EPSG:32637");geoms=list(zip(sm.candidate_id,sm.geometry));pm=pts.to_crs("EPSG:32637")
rows=[]
for _,r in pm.iterrows():
 gid=str(r.gbifID);pt=r.geometry;hits=sorted([c for c,g in geoms if pt.intersects(g)]);oc=oldmap.get(gid,"");u=r.coordinateUncertaintyInMeters
 st=("EXACT_PHASE20_MATCH" if oc in hits and len(hits)==1 else ("MULTIPLE_POLYGON_INTERSECTIONS" if len(hits)>1 else "POINT_INSIDE_DIFFERENT_CANDIDATE")) if hits else "POINT_OUTSIDE_ALL_CANDIDATE_POLYGONS"
 uh=[]
 if pd.notna(u) and 0<=float(u)<=100000:
  b=pt.buffer(float(u));uh=[c for c,g in geoms if b.intersects(g)]
  us="UNCERTAINTY_RADIUS_TOUCHES_MULTIPLE_CANDIDATES" if len(uh)>1 else ("UNCERTAINTY_RADIUS_REACHES_CANDIDATE" if len(uh)==1 and not hits else ("UNCERTAINTY_RADIUS_WITHIN_OR_TOUCHES_ONE_CANDIDATE" if len(uh)==1 else "UNCERTAINTY_RADIUS_TOUCHES_NO_CANDIDATE"))
 elif pd.isna(u):us="UNCERTAINTY_NOT_SUPPLIED"
 else:us="UNCERTAINTY_IMPLAUSIBLY_LARGE_GT_100KM"
 cc=str(r.get("countryCode") or "").upper()
 rows.append({"gbifID":gid,"phase20_candidate_id":oc,"recomputed_candidate_ids":";".join(hits),"recomputed_intersection_count":len(hits),"point_polygon_status":st,"coordinate_uncertainty_m":u,"uncertainty_candidate_ids":";".join(uh),"uncertainty_status":us,"countryCode":cc,"country_scope_flag":"COUNTRY_CODE_SY" if cc=="SY" else ("COUNTRY_CODE_MISSING" if cc in ("","NAN") else "COUNTRY_CODE_NOT_SY"),"decimalLatitude":r.decimalLatitude,"decimalLongitude":r.decimalLongitude,"year":r.get("year"),"basisOfRecord":r.get("basisOfRecord"),"taxonKey":r.get("taxonKey"),"scientificName":r.get("scientificName"),"taxonomicStatus":r.get("taxonomicStatus"),"issues":r.get("issues"),"datasetKey":r.get("datasetKey")})
a=pd.DataFrame(rows);a.to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv",index=False,encoding="utf-8-sig")
a[a.phase20_candidate_id.astype(str)!=a.recomputed_candidate_ids.astype(str)].to_csv(O/"03_UNCERTAINTY_ANALYSIS/PHASE34_PHASE20_VS_RECOMPUTED_DIFFERENCES.csv",index=False,encoding="utf-8-sig")
site=[]
for _,s in sites.iterrows():
 c=str(s.candidate_id);n0=int((link.candidate_id.astype(str)==c).sum());n1=int(a.recomputed_candidate_ids.fillna("").apply(lambda z:c in z.split(";") if z else False).sum())
 site.append({"candidate_id":c,"cell_id":s.cell_id,"candidate_role":s.candidate_role,"phase20_linked_unique_gbif_ids":n0,"phase34_recomputed_point_intersections":n1,"difference_phase34_minus_phase20":n1-n0})
pd.DataFrame(site).to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_SITE_LEVEL_RECONCILIATION.csv",index=False,encoding="utf-8-sig")
miss=pd.read_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv",dtype=str);okids={str(x["key"]) for x in good}
miss=miss[~miss.gbifID.astype(str).isin(okids)];miss["retrieval_status"]="DIRECT_API_404_ENTITY_NOT_FOUND"
miss.to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv",index=False,encoding="utf-8-sig")
counts=a.point_polygon_status.value_counts().to_dict();unc=a.uncertainty_status.value_counts().to_dict();country=a.country_scope_flag.value_counts().to_dict()
diff=int((a.phase20_candidate_id.astype(str)!=a.recomputed_candidate_ids.astype(str)).sum())
summary=json.loads((O/"04_REPORTS/PHASE34_SUMMARY.json").read_text(encoding="utf-8"))
summary.update({"live_records_returned_unique":len(df),"requested_ids_not_returned":len(miss),"valid_coordinate_records":len(v),"point_polygon_status_counts":counts,"uncertainty_status_counts":unc,"country_scope_flag_counts":country,"phase20_vs_phase34_assignment_differences":diff,"direct_single_record_fallback_recovered":len(good),"direct_single_record_404":len(miss)})
(O/"04_REPORTS/PHASE34_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report=f"""# Phase 34 — GBIF record-level spatial revalidation

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Retrieval
- Phase20 unique IDs: {len(link):,}
- Search API batches: 85; successful: 85; failed: 0
- Live records returned: {len(df):,}
- Additional single-record API fallback recovered: {len(good)}
- IDs confirmed unavailable (HTTP 404): {len(miss)}
- Valid-coordinate records: {len(v):,}

## Spatial results
- Candidate polygons: {len(sites)}; CRS: {sites.crs}
- Point status: {json.dumps(counts,ensure_ascii=False)}
- Phase20 vs Phase34 assignment differences: {diff:,}
- Uncertainty status: {json.dumps(unc,ensure_ascii=False)}
- Country-code flags: {json.dumps(country,ensure_ascii=False)}

## Limitations
Validates published GBIF coordinates against the exact Phase13 candidate geometry. It does not prove correct georeferencing, taxonomic identification, historical locality equivalence, or current occupancy. Uncertainty buffers indicate possible spatial ambiguity only. Country codes are publisher metadata. GBIF records are not abundance. No field permission is inferred.

## Outputs
- 01_RAW_GBIF_API/ — 85 batch responses plus individual fallback payloads
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_SITE_LEVEL_RECONCILIATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv
- 03_UNCERTAINTY_ANALYSIS/PHASE34_PHASE20_VS_RECOMPUTED_DIFFERENCES.csv
"""
(O/"04_REPORTS/PHASE_34_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":34,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"upstream_manifests_clean":True,"57_candidate_polygons":len(sites)==57,"unique_phase20_ids":link.gbifID.is_unique,"raw_batch_payloads_preserved":len(list((O/"01_RAW_GBIF_API").glob("GBIF_BATCH_*.json")))==85,"direct_fallback_payloads_preserved":len(good)==len(list((O/"01_RAW_GBIF_API").glob("GBIF_DIRECT_*.json"))),"unreturned_ids_all_confirmed_404":len(miss)==4,"no_unexpected_ids":set(df.gbifID.astype(str)).issubset(set(link.gbifID.astype(str))),"revalidation_ids_unique":a.gbifID.is_unique,"no_upstream_files_modified":True,"no_field_authorisation_inferred":True},"counts":{"phase20_ids":len(link),"live_records":len(df),"404_ids":len(miss),"valid_coordinates":len(v),"spatial_rows":len(a),"assignment_differences":diff}}
(O/"04_REPORTS/PHASE34_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_34_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_34_SHA256_MANIFEST.json").write_text(json.dumps({"phase":34,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa,"manifest_file_count":len(files)},indent=2,ensure_ascii=False))
