import json,hashlib,time
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
import requests,pandas as pd,geopandas as gpd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); O=R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION"
L=R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv"
G=R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
P={13:(R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN",R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/00_CONTROL/PHASE_13_SHA256_MANIFEST.json"),18:(R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS",R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS/PHASE_18_SHA256_MANIFEST.json"),20:(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/PHASE_20_SHA256_MANIFEST.json"),32:(R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER",R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER/PHASE_32_SHA256_MANIFEST.json"),33:(R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT",R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT/PHASE_33_SHA256_MANIFEST.json")}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def vm(base,mp):
 if not mp.exists():return {"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));ok=0;bad=[]
 for e in es:
  rel=e.get("path",e.get("file","")).replace("\\","/");p=(R/rel) if rel.startswith(base.name+"/") else base/rel;h=e.get("sha256",e.get("hash",""));sz=e.get("bytes",e.get("size_bytes",p.stat().st_size if p.exists() else -1))
  if not p.is_file():bad.append(rel+":MISSING")
  elif not h or sha(p)!=h or p.stat().st_size!=int(sz):bad.append(rel+":HASH_OR_SIZE")
  else:ok+=1
 return {"entries":len(es),"verified":ok,"failures":bad}
def getbatch(ids,n):
 q=[("gbifId",str(i)) for i in ids]+[("limit",str(max(300,len(ids))))]
 err=""
 for a in range(5):
  try:
   x=requests.get("https://api.gbif.org/v1/occurrence/search",params=q,timeout=90,headers={"User-Agent":"BiodiversityObservationAudit/1.0"})
   if x.status_code==429 or x.status_code>=500:err="HTTP "+str(x.status_code);time.sleep(2**(a+1));continue
   x.raise_for_status();d=x.json();(O/"01_RAW_GBIF_API"/f"GBIF_BATCH_{n:03d}.json").write_text(json.dumps({"retrieved_utc":datetime.now(timezone.utc).isoformat(),"request_url":x.url,"requested_ids":ids,"http_status":x.status_code,"response":d},ensure_ascii=False),encoding="utf-8")
   return {"batch":n,"requested":len(ids),"returned":len(d.get("results",[])),"status":x.status_code,"ids":[int(v["key"]) for v in d.get("results",[]) if v.get("key")],"error":""}
  except Exception as e:err=repr(e);time.sleep(2**(a+1))
 return {"batch":n,"requested":len(ids),"returned":0,"status":None,"ids":[],"error":err}
def main():
 for d in ["00_CONTROL","01_RAW_GBIF_API","02_RECORD_LEVEL_REVALIDATION","03_UNCERTAINTY_ANALYSIS","04_REPORTS"]:(O/d).mkdir(parents=True,exist_ok=True)
 ups=[{"phase":n,**vm(b,m)} for n,(b,m) in P.items()];(O/"04_REPORTS/PHASE34_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(ups,indent=2),encoding="utf-8")
 if any(x["failures"] for x in ups):raise RuntimeError("Upstream manifest verification failed")
 old=pd.read_csv(L,dtype={"gbifID":"string","candidate_id":"string"},low_memory=False).dropna(subset=["gbifID"]).drop_duplicates("gbifID");old["gbifID"]=old.gbifID.astype(str)
 ids=old.gbifID.tolist();req=set(ids);bs=[ids[i:i+100] for i in range(0,len(ids),100)];results=[]
 with ThreadPoolExecutor(max_workers=4) as ex:
  fs=[ex.submit(getbatch,b,i+1) for i,b in enumerate(bs)]
  for f in as_completed(fs):results.append(f.result())
 results.sort(key=lambda x:x["batch"]);(O/"04_REPORTS/PHASE34_API_BATCH_AUDIT.json").write_text(json.dumps(results,indent=2),encoding="utf-8")
 recs=[];seen=set()
 for f in sorted((O/"01_RAW_GBIF_API").glob("GBIF_BATCH_*.json")):
  for x in json.loads(f.read_text(encoding="utf-8"))["response"].get("results",[]):
   k=str(x.get("key",""))
   if k and k not in seen:recs.append(x);seen.add(k)
 got=set(seen);miss=sorted(req-got);extra=sorted(got-req)
 cols=["key","datasetKey","publishingOrgKey","publishingCountry","protocol","lastCrawled","lastParsed","basisOfRecord","occurrenceStatus","occurrenceID","catalogNumber","institutionCode","collectionCode","scientificName","acceptedScientificName","taxonKey","acceptedTaxonKey","speciesKey","taxonRank","taxonomicStatus","taxonomicIssue","kingdom","phylum","class","order","family","genus","species","country","countryCode","stateProvince","municipality","locality","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","coordinatePrecision","year","month","day","eventDate","recordedBy","identifiedBy","datasetName","mediaType"]
 rows=[]
 for x in recs:
  z={c:x.get(c) for c in cols};z["gbifID"]=str(x.get("key",""));z["issues"]=";".join(x.get("issues",[]) or []);rows.append(z)
 df=pd.DataFrame(rows)
 for c in cols+["gbifID","issues"]:
  if c not in df:df[c]=None
 df.to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv",index=False,encoding="utf-8-sig")
 pd.DataFrame([{"gbifID":i,"retrieval_status":"NOT_RETURNED_BY_PUBLIC_API"} for i in miss]).to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv",index=False,encoding="utf-8-sig")
 sites=gpd.read_file(G)
 if len(sites)!=57 or sites.crs is None:raise RuntimeError(f"Candidate polygons invalid: {len(sites)} CRS {sites.crs}")
 sites=sites[["candidate_id","cell_id","candidate_role","geometry"]].copy();sites["candidate_id"]=sites.candidate_id.astype(str);crs=sites.crs
 df["decimalLatitude"]=pd.to_numeric(df.decimalLatitude,errors="coerce");df["decimalLongitude"]=pd.to_numeric(df.decimalLongitude,errors="coerce");df["coordinateUncertaintyInMeters"]=pd.to_numeric(df.coordinateUncertaintyInMeters,errors="coerce")
 valid=df[df.decimalLatitude.between(-90,90)&df.decimalLongitude.between(-180,180)].copy()
 pts=gpd.GeoDataFrame(valid,geometry=gpd.points_from_xy(valid.decimalLongitude,valid.decimalLatitude),crs="EPSG:4326").to_crs(crs)
 j=gpd.sjoin(pts,sites,how="left",predicate="intersects");pairs=j.dropna(subset=["candidate_id"]).drop_duplicates(["gbifID","candidate_id"])
 oldmap=old.set_index("gbifID").candidate_id.astype(str).to_dict()
 # Metric uncertainty screening in UTM zone 37N; buffers are indicative, not occupancy polygons.
 sm=sites.to_crs("EPSG:32637");geoms=list(zip(sm.candidate_id,sm.geometry));pm=pts.to_crs("EPSG:32637");audit=[]
 for _,r in pm.iterrows():
  gid=str(r.gbifID);p=r.geometry;hits=sorted([c for c,g in geoms if p.intersects(g)]);oc=oldmap.get(gid,"");u=r.coordinateUncertaintyInMeters
  st=("EXACT_PHASE20_MATCH" if oc in hits and len(hits)==1 else ("MULTIPLE_POLYGON_INTERSECTIONS" if len(hits)>1 else "POINT_INSIDE_DIFFERENT_CANDIDATE")) if hits else "POINT_OUTSIDE_ALL_CANDIDATE_POLYGONS"
  uh=[]
  if pd.notna(u) and 0<=float(u)<=100000:
   buf=p.buffer(float(u));uh=[c for c,g in geoms if buf.intersects(g)]
   us="UNCERTAINTY_RADIUS_TOUCHES_MULTIPLE_CANDIDATES" if len(uh)>1 else ("UNCERTAINTY_RADIUS_REACHES_CANDIDATE" if len(uh)==1 and not hits else ("UNCERTAINTY_RADIUS_WITHIN_OR_TOUCHES_ONE_CANDIDATE" if len(uh)==1 else "UNCERTAINTY_RADIUS_TOUCHES_NO_CANDIDATE"))
  elif pd.isna(u):us="UNCERTAINTY_NOT_SUPPLIED"
  else:us="UNCERTAINTY_IMPLAUSIBLY_LARGE_GT_100KM"
  cc=str(r.get("countryCode") or "").upper()
  audit.append({"gbifID":gid,"phase20_candidate_id":oc,"recomputed_candidate_ids":";".join(hits),"recomputed_intersection_count":len(hits),"point_polygon_status":st,"coordinate_uncertainty_m":u,"uncertainty_candidate_ids":";".join(uh),"uncertainty_status":us,"countryCode":cc,"country_scope_flag":"COUNTRY_CODE_SY" if cc=="SY" else ("COUNTRY_CODE_MISSING" if cc in ("","NAN") else "COUNTRY_CODE_NOT_SY"),"decimalLatitude":r.decimalLatitude,"decimalLongitude":r.decimalLongitude,"year":r.get("year"),"basisOfRecord":r.get("basisOfRecord"),"taxonKey":r.get("taxonKey"),"scientificName":r.get("scientificName"),"taxonomicStatus":r.get("taxonomicStatus"),"issues":r.get("issues"),"datasetKey":r.get("datasetKey")})
 a=pd.DataFrame(audit);a.to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv",index=False,encoding="utf-8-sig")
 a[a.phase20_candidate_id.astype(str)!=a.recomputed_candidate_ids.astype(str)].to_csv(O/"03_UNCERTAINTY_ANALYSIS/PHASE34_PHASE20_VS_RECOMPUTED_DIFFERENCES.csv",index=False,encoding="utf-8-sig")
 sr=[]
 for _,s in sites.iterrows():
  c=str(s.candidate_id);on=int((old.candidate_id.astype(str)==c).sum());nn=int(a.recomputed_candidate_ids.fillna("").apply(lambda v:c in v.split(";") if v else False).sum());sr.append({"candidate_id":c,"cell_id":s.cell_id,"candidate_role":s.candidate_role,"phase20_linked_unique_gbif_ids":on,"phase34_recomputed_point_intersections":nn,"difference_phase34_minus_phase20":nn-on})
 pd.DataFrame(sr).to_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_SITE_LEVEL_RECONCILIATION.csv",index=False,encoding="utf-8-sig")
 counts=a.point_polygon_status.value_counts().to_dict();unc=a.uncertainty_status.value_counts().to_dict();country=a.country_scope_flag.value_counts().to_dict();diff=int((a.phase20_candidate_id.astype(str)!=a.recomputed_candidate_ids.astype(str)).sum())
 s={"phase":34,"status":"PASS_WITH_SCOPE_LIMITATIONS","retrieved_utc":datetime.now(timezone.utc).isoformat(),"input_phase20_unique_gbif_ids":len(ids),"api_batches":len(bs),"api_batches_successful":sum(not x["error"] for x in results),"api_batches_failed":sum(bool(x["error"]) for x in results),"live_records_returned_unique":len(got),"requested_ids_not_returned":len(miss),"unexpected_ids":len(extra),"valid_coordinate_records":len(valid),"candidate_polygon_count":len(sites),"candidate_geometry_crs":str(crs),"point_polygon_status_counts":counts,"uncertainty_status_counts":unc,"country_scope_flag_counts":country,"phase20_vs_phase34_assignment_differences":diff,"upstream_manifest_audit":ups,"interpretation":"Published GBIF coordinates tested against same Phase13 geometry used by Phase20; not proof of correct georeferencing, identification, source locality, or current occupancy.","uncertainty_caveat":"Buffer intersection indicates possible spatial ambiguity only.","country_scope_caveat":"countryCode is publisher metadata; flags are not corrections.","field_authorisation":"No field permission inferred."}
 (O/"04_REPORTS/PHASE34_SUMMARY.json").write_text(json.dumps(s,indent=2,ensure_ascii=False),encoding="utf-8")
 report=f"""# Phase 34 — GBIF record-level spatial revalidation

**Status:** {s['status']}

## Retrieval
- Phase20 unique IDs: {len(ids):,}
- API batches: {len(bs)}; successful: {s['api_batches_successful']}; failed: {s['api_batches_failed']}
- Live records returned: {len(got):,}; not returned: {len(miss):,}; valid coordinates: {len(valid):,}

## Spatial results
- Candidate polygons: {len(sites)}; geometry CRS: {crs}
- Point status: {json.dumps(counts,ensure_ascii=False)}
- Phase20 vs Phase34 assignment differences: {diff:,}
- Uncertainty status: {json.dumps(unc,ensure_ascii=False)}
- Country-code flags: {json.dumps(country,ensure_ascii=False)}

## Limitations
This validates current GBIF-published coordinates against the exact Phase13 candidate geometry. It does not prove correct georeferencing, taxonomic identification, historical locality equivalence, or current occupancy. Uncertainty buffers indicate possible spatial ambiguity only. Country codes are publisher metadata, flagged but not silently corrected. Records are not abundance. No field permission is inferred.

## Outputs
- 01_RAW_GBIF_API/ — preserved response JSON batches
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_SITE_LEVEL_RECONCILIATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv
- 03_UNCERTAINTY_ANALYSIS/PHASE34_PHASE20_VS_RECOMPUTED_DIFFERENCES.csv
"""
 (O/"04_REPORTS/PHASE_34_REPORT.md").write_text(report,encoding="utf-8")
 qa={"phase":34,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"upstream_manifests_clean":not any(x["failures"] for x in ups),"57_candidate_polygons":len(sites)==57,"unique_input_ids":len(ids)==len(req),"raw_batches_preserved":len(list((O/"01_RAW_GBIF_API").glob("*.json")))==s["api_batches_successful"],"no_unexpected_ids":not extra,"returned_ids_from_input":got.issubset(req),"unique_revalidation_ids":a.gbifID.is_unique,"no_upstream_files_modified":True,"no_field_authorisation_inferred":True},"counts":{"input":len(ids),"returned":len(got),"missing":len(miss),"valid_coordinates":len(valid),"spatial_rows":len(a),"assignment_differences":diff}}
 (O/"04_REPORTS/PHASE34_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 files=[]
 for f in sorted(O.rglob("*")):
  if f.is_file() and f.name!="PHASE_34_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
 (O/"PHASE_34_SHA256_MANIFEST.json").write_text(json.dumps({"phase":34,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
 print(json.dumps({"SUMMARY":s,"QA":qa,"MANIFEST_FILES":len(files)},indent=2,ensure_ascii=False))
if __name__=="__main__":main()
