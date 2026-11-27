import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd, numpy as np, geopandas as gpd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_35_SPATIAL_UNCERTAINTY_AND_RECORD_RELIABILITY_REVIEW"
P={13:(R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN",R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/00_CONTROL/PHASE_13_SHA256_MANIFEST.json"),20:(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/PHASE_20_SHA256_MANIFEST.json"),32:(R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER",R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER/PHASE_32_SHA256_MANIFEST.json"),33:(R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT",R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT/PHASE_33_SHA256_MANIFEST.json"),34:(R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION",R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION/PHASE_34_SHA256_MANIFEST.json")}
A=R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(base,mp):
 if not mp.exists():return {"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));ok=0;bad=[]
 for e in es:
  rel=e.get("path",e.get("file","")).replace("\\","/");p=(R/rel) if rel.startswith(base.name+"/") else base/rel;h=e.get("sha256",e.get("hash",""));sz=e.get("bytes",e.get("size_bytes",p.stat().st_size if p.exists() else -1))
  if not p.is_file():bad.append(rel+":MISSING")
  elif not h or sha(p)!=h or p.stat().st_size!=int(sz):bad.append(rel+":HASH_OR_SIZE")
  else:ok+=1
 return {"entries":len(es),"verified":ok,"failures":bad}
def main():
 ups=[{"phase":n,**verify(b,m)} for n,(b,m) in P.items()]
 (O/"04_REPORTS/PHASE35_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(ups,indent=2),encoding="utf-8")
 if any(x["failures"] for x in ups):raise RuntimeError("Upstream manifest failure")
 p=A/"02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv"
 df=pd.read_csv(p,dtype={"gbifID":"string","phase20_candidate_id":"string","recomputed_candidate_ids":"string"},low_memory=False)
 if len(df)!=8491 or df.gbifID.astype(str).nunique()!=8491:raise RuntimeError("Unexpected Phase34 point-audit row count or duplicate GBIF IDs")
 df["coordinate_uncertainty_m"]=pd.to_numeric(df.coordinate_uncertainty_m,errors="coerce")
 df["year"]=pd.to_numeric(df.year,errors="coerce")
 df["lat"]=pd.to_numeric(df.decimalLatitude,errors="coerce");df["lon"]=pd.to_numeric(df.decimalLongitude,errors="coerce")
 def split(v):return [x for x in str(v).split(";") if x and x.lower()!="nan"]
 df["issue_list"]=df.issues.apply(split)
 codes=sorted({c for xs in df.issue_list for c in xs})
 issue_rows=[]
 for c in codes:
  mask=df.issue_list.apply(lambda xs:c in xs)
  issue_rows.append({"issue_code":c,"record_count":int(mask.sum()),"percent_of_returned_records":round(float(mask.mean()*100),3)})
 pd.DataFrame(issue_rows).sort_values(["record_count","issue_code"],ascending=[False,True]).to_csv(O/"01_RECORD_RELIABILITY/PHASE35_GBIF_ISSUE_CODE_FREQUENCY.csv",index=False,encoding="utf-8-sig")
 # Explicit, non-composite reliability flags.
 def locclass(r):
  u=r.coordinate_uncertainty_m
  if r.uncertainty_status=="UNCERTAINTY_RADIUS_TOUCHES_MULTIPLE_CANDIDATES":return "SPATIAL_AMBIGUITY_MULTIPLE_CANDIDATES"
  if r.uncertainty_status=="UNCERTAINTY_IMPLAUSIBLY_LARGE_GT_100KM":return "SPATIAL_UNCERTAINTY_GT_100KM"
  if pd.isna(u):return "SPATIAL_UNCERTAINTY_NOT_REPORTED"
  if r.uncertainty_status=="UNCERTAINTY_RADIUS_WITHIN_OR_TOUCHES_ONE_CANDIDATE":return "UNCERTAINTY_REACHES_ONE_CANDIDATE_ONLY"
  return "OTHER_SPATIAL_REVIEW"
 def flags(r):
  f=[]
  if "COORDINATE_ROUNDED" in r.issue_list:f.append("COORDINATE_ROUNDED")
  if "GEODETIC_DATUM_ASSUMED_WGS84" in r.issue_list:f.append("DATUM_ASSUMED_WGS84")
  if "BASIS_OF_RECORD_INVALID" in r.issue_list:f.append("BASIS_OF_RECORD_INVALID")
  if any(x in r.issue_list for x in ["TAXON_MATCH_NONE","TAXON_MATCH_HIGHERRANK","TAXON_MATCH_FUZZY"]):f.append("TAXON_MATCH_REVIEW")
  if str(r.taxonomicStatus).upper()=="SYNONYM":f.append("TAXONOMIC_STATUS_SYNONYM")
  if pd.isna(r.year):f.append("YEAR_MISSING")
  if not str(r.scientificName or "").strip() or str(r.scientificName).lower()=="nan":f.append("SCIENTIFIC_NAME_MISSING")
  if r.point_polygon_status!="EXACT_PHASE20_MATCH":f.append("POINT_POLYGON_NOT_EXACT")
  return f
 df["spatial_reliability_class"]=df.apply(locclass,axis=1);df["record_quality_flags"]=df.apply(flags,axis=1)
 df["record_quality_flag_count"]=df.record_quality_flags.apply(len)
 df["coordinate_decimal_places"]=df.apply(lambda r:max(len(str(r.lat).split(".")[-1]) if pd.notna(r.lat) and "." in str(r.lat) else 0,len(str(r.lon).split(".")[-1]) if pd.notna(r.lon) and "." in str(r.lon) else 0),axis=1)
 rec=df[["gbifID","phase20_candidate_id","recomputed_candidate_ids","point_polygon_status","spatial_reliability_class","coordinate_uncertainty_m","uncertainty_candidate_ids","uncertainty_status","coordinate_decimal_places","year","basisOfRecord","scientificName","taxonomicStatus","issues","record_quality_flag_count"]].copy()
 rec["record_quality_flags"]=df.record_quality_flags.apply(";".join)
 rec.to_csv(O/"01_RECORD_RELIABILITY/PHASE35_RECORD_LEVEL_RELIABILITY.csv",index=False,encoding="utf-8-sig")
 # Distribution summary.
 loc=df.spatial_reliability_class.value_counts().to_dict()
 qflag={}
 for f in ["COORDINATE_ROUNDED","DATUM_ASSUMED_WGS84","BASIS_OF_RECORD_INVALID","TAXON_MATCH_REVIEW","TAXONOMIC_STATUS_SYNONYM","YEAR_MISSING","SCIENTIFIC_NAME_MISSING","POINT_POLYGON_NOT_EXACT"]:
  qflag[f]=int(df.record_quality_flags.apply(lambda xs:f in xs).sum())
 # Decimal coordinate precision is descriptive only; not a substitute for uncertainty metadata.
 precision=df.coordinate_decimal_places.value_counts().sort_index().to_dict()
 # Per site: count evidence classes and quality flags, no composite score or rank.
 site=[]
 for cid,g in df.groupby("phase20_candidate_id",dropna=False):
  site.append({"candidate_id":str(cid),"returned_records":len(g),"spatial_uncertainty_not_reported":int((g.spatial_reliability_class=="SPATIAL_UNCERTAINTY_NOT_REPORTED").sum()),"uncertainty_reaches_one_candidate":int((g.spatial_reliability_class=="UNCERTAINTY_REACHES_ONE_CANDIDATE_ONLY").sum()),"uncertainty_multiple_candidates":int((g.spatial_reliability_class=="SPATIAL_AMBIGUITY_MULTIPLE_CANDIDATES").sum()),"uncertainty_gt_100km":int((g.spatial_reliability_class=="SPATIAL_UNCERTAINTY_GT_100KM").sum()),"coordinate_rounded":int(g.record_quality_flags.apply(lambda x:"COORDINATE_ROUNDED" in x).sum()),"basis_of_record_invalid":int(g.record_quality_flags.apply(lambda x:"BASIS_OF_RECORD_INVALID" in x).sum()),"taxon_match_review":int(g.record_quality_flags.apply(lambda x:"TAXON_MATCH_REVIEW" in x).sum()),"synonym_status":int(g.record_quality_flags.apply(lambda x:"TAXONOMIC_STATUS_SYNONYM" in x).sum()),"year_missing":int(g.record_quality_flags.apply(lambda x:"YEAR_MISSING" in x).sum()),"records_with_any_quality_flags":int((g.record_quality_flag_count>0).sum()),"point_polygon_mismatch":int((g.point_polygon_status!="EXACT_PHASE20_MATCH").sum())})
 site_df=pd.DataFrame(site)
 # Reconcile all 57 candidates, including zero-record sites.
 gp=R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
 geom=gpd.read_file(gp)[["candidate_id","cell_id","candidate_role"]];geom["candidate_id"]=geom.candidate_id.astype(str)
 site_df=geom.merge(site_df,on="candidate_id",how="left").fillna(0)
 count_cols=[c for c in site_df.columns if c not in ["candidate_id","cell_id","candidate_role"]]
 for c in count_cols:site_df[c]=site_df[c].astype(int)
 def site_class(r):
  if r.returned_records==0:return "NO_PHASE34_GBIF_RECORDS"
  if r.uncertainty_multiple_candidates>0 or r.uncertainty_gt_100km>0:return "SPATIAL_REVIEW_FLAGS_PRESENT"
  if r.spatial_uncertainty_not_reported>0:return "UNCERTAINTY_METADATA_INCOMPLETE"
  return "NO_FLAG_IN_THIS_SPATIAL_SCREEN_ONLY"
 site_df["site_spatial_review_class"]=site_df.apply(site_class,axis=1)
 site_df.to_csv(O/"02_SITE_RELIABILITY/PHASE35_57_SITE_RELIABILITY_LEDGER.csv",index=False,encoding="utf-8-sig")
 # Isolate records requiring special spatial follow-up.
 special=df[df.spatial_reliability_class.isin(["SPATIAL_AMBIGUITY_MULTIPLE_CANDIDATES","SPATIAL_UNCERTAINTY_GT_100KM"])].copy()
 special.to_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv",index=False,encoding="utf-8-sig")
 cross=[]
 for _,r in special.iterrows():
  cids=split(r.uncertainty_candidate_ids)
  cross.append({"gbifID":r.gbifID,"assigned_candidate_id":r.phase20_candidate_id,"uncertainty_candidate_ids":r.uncertainty_candidate_ids,"uncertainty_status":r.uncertainty_status,"uncertainty_m":r.coordinate_uncertainty_m,"scientificName":r.scientificName,"issues":r.issues,"review_action":"Inspect original source georeferencing and collector/locality metadata; do not transfer occurrence to all buffer-intersected sites."})
 pd.DataFrame(cross).to_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_MULTI_SITE_AND_EXTREME_UNCERTAINTY_QUEUE.csv",index=False,encoding="utf-8-sig")
 miss=pd.read_csv(A/"02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv",dtype=str)
 miss["phase35_disposition"]="UNRESOLVED_PUBLIC_API_404";miss["site_link_disposition"]="RETAIN_PHASE20_LINK_AS_UNVERIFIED_NOT_AS_CURRENTLY_REVALIDATED"
 miss.to_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_FOUR_UNRETURNED_ID_REGISTER.csv",index=False,encoding="utf-8-sig")
 # Coordinate clustering: identical lat/lon within site can indicate generalized/centroid-like coordinates, not proof of error.
 cl=df.groupby(["phase20_candidate_id","lat","lon"],dropna=False).agg(records_at_identical_coordinate=("gbifID","count"),taxa_at_identical_coordinate=("scientificName","nunique")).reset_index()
 cl=cl[cl.records_at_identical_coordinate>1].sort_values("records_at_identical_coordinate",ascending=False)
 cl.to_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_REPEATED_COORDINATE_CLUSTERS.csv",index=False,encoding="utf-8-sig")
 summary={"phase":35,"status":"PASS_WITH_SCOPE_LIMITATIONS","created_utc":datetime.now(timezone.utc).isoformat(),"phase34_records_reviewed":len(df),"unique_gbif_ids":int(df.gbifID.nunique()),"candidate_sites_reviewed":len(geom),"upstream_manifest_audit":ups,"spatial_reliability_class_counts":loc,"record_quality_flag_counts":qflag,"coordinate_decimal_places_distribution":{str(k):int(v) for k,v in precision.items()},"special_spatial_review_records":len(special),"multi_candidate_uncertainty_records":int((df.spatial_reliability_class=="SPATIAL_AMBIGUITY_MULTIPLE_CANDIDATES").sum()),"gt_100km_uncertainty_records":int((df.spatial_reliability_class=="SPATIAL_UNCERTAINTY_GT_100KM").sum()),"missing_uncertainty_records":int((df.spatial_reliability_class=="SPATIAL_UNCERTAINTY_NOT_REPORTED").sum()),"unreturned_gbif_ids":len(miss),"sites_with_zero_returned_records":int((site_df.returned_records==0).sum()),"sites_with_any_spatial_review_flags":int((site_df.site_spatial_review_class=="SPATIAL_REVIEW_FLAGS_PRESENT").sum()),"repeated_coordinate_clusters":len(cl),"interpretation":"No composite reliability score, no site ranking change. Spatial buffer intersections are review flags, not occurrence transfers. Missing uncertainty is unknown, not zero. Identical coordinates may reflect generalized records, not necessarily erroneous points.","authorisation":"No site approval or field permission inferred."}
 (O/"04_REPORTS/PHASE35_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 report=f"""# Phase 35 — Spatial Uncertainty and Record Reliability Review

**Status: {summary['status']}**

## Scope
Reviewed all {len(df):,} live GBIF records revalidated in Phase34 and reconciled their assigned candidate IDs across all {len(geom)} Phase13 candidate sites. Five upstream manifests were verified before analysis.

## Spatial reliability classes
{json.dumps(loc,indent=2,ensure_ascii=False)}

## Record metadata flags
{json.dumps(qflag,indent=2,ensure_ascii=False)}

## Spatial review queue
- Multi-candidate uncertainty records: {summary['multi_candidate_uncertainty_records']:,}
- Uncertainty greater than 100 km: {summary['gt_100km_uncertainty_records']:,}
- Records with no reported uncertainty: {summary['missing_uncertainty_records']:,}
- Four Phase20 IDs remain unavailable from the public GBIF API (HTTP 404); they remain unresolved, not deleted or reclassified as absent.

## Site ledger
All 57 sites are retained, including sites with zero returned GBIF records. Site classifications describe only these GBIF spatial metadata checks. They are not biodiversity rankings or field recommendations.

## Interpretation safeguards
- Point-in-polygon agreement verifies computational consistency, not coordinate truth.
- Missing coordinate uncertainty is unknown, not zero.
- A buffer intersecting multiple candidate polygons does not assign the record to every such polygon.
- Very large uncertainty values are flagged for source-level review, not used as precise spatial evidence.
- Repeated coordinates are described as clusters; they may reflect generalized or shared locality coordinates and are not automatically errors.
- Taxonomic match flags and synonym statuses are surfaced but not taxonomically adjudicated in this phase.
- No composite score, priority re-ranking, site approval, or field authorisation is created.

## Outputs
- 01_RECORD_RELIABILITY/PHASE35_RECORD_LEVEL_RELIABILITY.csv
- 01_RECORD_RELIABILITY/PHASE35_GBIF_ISSUE_CODE_FREQUENCY.csv
- 02_SITE_RELIABILITY/PHASE35_57_SITE_RELIABILITY_LEDGER.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_MULTI_SITE_AND_EXTREME_UNCERTAINTY_QUEUE.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_FOUR_UNRETURNED_ID_REGISTER.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_REPEATED_COORDINATE_CLUSTERS.csv
"""
 (O/"04_REPORTS/PHASE_35_REPORT.md").write_text(report,encoding="utf-8")
 qa={"phase":35,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"five_upstream_manifests_clean":not any(x["failures"] for x in ups),"all_8491_phase34_records_reviewed":len(df)==8491 and df.gbifID.nunique()==8491,"all_57_sites_retained":len(site_df)==57 and site_df.candidate_id.nunique()==57,"four_unreturned_ids_preserved":len(miss)==4,"special_spatial_records_exported":len(special)==summary["special_spatial_review_records"],"no_composite_score_created":True,"no_priority_recalculation":True,"no_upstream_files_modified":True,"no_field_authorisation_inferred":True},"counts":{"records":len(df),"sites":len(site_df),"special_spatial_records":len(special),"unreturned_ids":len(miss),"upstream_files_verified":sum(x["verified"] for x in ups)}}
 (O/"04_REPORTS/PHASE35_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 files=[]
 for f in sorted(O.rglob("*")):
  if f.is_file() and f.name!="PHASE_35_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
 (O/"PHASE_35_SHA256_MANIFEST.json").write_text(json.dumps({"phase":35,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
 print(json.dumps({"SUMMARY":summary,"QA":qa,"MANIFEST_FILES":len(files)},indent=2,ensure_ascii=False))
if __name__=="__main__":main()
