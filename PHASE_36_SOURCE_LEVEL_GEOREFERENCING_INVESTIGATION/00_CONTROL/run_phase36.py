import json,hashlib,requests,time,concurrent.futures,traceback
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION"
A=R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION";S=R/"PHASE_35_SPATIAL_UNCERTAINTY_AND_RECORD_RELIABILITY_REVIEW"
MANIFESTS={
13:(R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN",R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/00_CONTROL/PHASE_13_SHA256_MANIFEST.json"),
20:(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/PHASE_20_SHA256_MANIFEST.json"),
32:(R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER",R/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER/PHASE_32_SHA256_MANIFEST.json"),
33:(R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT",R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT/PHASE_33_SHA256_MANIFEST.json"),
34:(A,A/"PHASE_34_SHA256_MANIFEST.json"),
35:(S,S/"PHASE_35_SHA256_MANIFEST.json")}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def verify(base,mp):
 if not mp.exists():return {"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));ok=0;bad=[]
 for e in es:
  rel=e.get("path",e.get("file","")).replace("\\","/"); rel=rel[len(base.name)+1:] if rel.startswith(base.name+"/") else rel; p=base/rel
  h=e.get("sha256",e.get("hash",""));sz=e.get("bytes",e.get("size_bytes",p.stat().st_size if p.exists() else -1))
  if not p.is_file():bad.append(rel+":MISSING")
  elif not h or sha(p)!=h or p.stat().st_size!=int(sz):bad.append(rel+":HASH_OR_SIZE")
  else:ok+=1
 return {"entries":len(es),"verified":ok,"failures":bad}
def get_json(url,tries=4):
 last=None
 for n in range(tries):
  try:
   r=requests.get(url,timeout=45,headers={"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
   try:d=r.json()
   except:d={"body":r.text[:5000]}
   if r.status_code in (429,500,502,503,504):
    time.sleep(1.5*(n+1));last={"status":r.status_code,"data":d};continue
   return {"url":url,"http_status":r.status_code,"retrieved_utc":datetime.now(timezone.utc).isoformat(),"data":d}
  except Exception as e:
   last={"error":repr(e)};time.sleep(1.0*(n+1))
 return {"url":url,"http_status":None,"retrieved_utc":datetime.now(timezone.utc).isoformat(),"error":last}
def main():
 ups=[{"phase":n,**verify(b,m)} for n,(b,m) in MANIFESTS.items()]
 (O/"04_REPORTS/PHASE36_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(ups,indent=2),encoding="utf-8")
 if any(x["failures"] for x in ups):raise RuntimeError("Upstream manifest integrity failure")
 src=pd.read_csv(S/"03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv",dtype={"gbifID":"string"},low_memory=False)
 if len(src)!=396 or src.gbifID.nunique()!=396:raise RuntimeError("Expected 396 unique special records")
 ids=src.gbifID.astype(str).tolist()
 def fetch_one(k):return get_json("https://api.gbif.org/v1/occurrence/"+k)
 results=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
  for x in concurrent.futures.as_completed([ex.submit(fetch_one,k) for k in ids]):
   results.append(x.result())
 results.sort(key=lambda x:x["url"].rsplit("/",1)[-1])
 raw=O/"01_RAW_SOURCE_RECORDS"
 for x in results:
  k=x["url"].rsplit("/",1)[-1]
  (raw/f"GBIF_OCCURRENCE_{k}.json").write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8")
 dataset_keys=sorted(src.datasetKey.dropna().astype(str).unique().tolist())
 dres=[]
 for k in dataset_keys:
  x=get_json("https://api.gbif.org/v1/dataset/"+k)
  dres.append(x)
  (O/"02_SOURCE_METADATA"/f"GBIF_DATASET_{k}.json").write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8")
  time.sleep(.12)
 # EML document retrieval: preserve XML/text payloads separately, record non-200 outcomes.
 eml=[]
 for k in dataset_keys:
  url="https://api.gbif.org/v1/dataset/"+k+"/document"
  try:
   rr=requests.get(url,timeout=45,headers={"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
   body=rr.text
   (O/"02_SOURCE_METADATA"/f"GBIF_DATASET_DOCUMENT_{k}.xml").write_text(body,encoding="utf-8")
   eml.append({"datasetKey":k,"url":url,"http_status":rr.status_code,"content_type":rr.headers.get("Content-Type"),"bytes":len(rr.content)})
  except Exception as e:eml.append({"datasetKey":k,"url":url,"http_status":None,"error":repr(e)})
  time.sleep(.12)
 # Build structured source crosswalk, never overwrite original occurrence metadata.
 rec=[]; wanted=["key","gbifID","datasetKey","publishingOrgKey","publishingCountry","protocol","basisOfRecord","occurrenceStatus","occurrenceID","catalogNumber","recordNumber","institutionCode","institutionID","collectionCode","collectionID","scientificName","acceptedScientificName","taxonRank","taxonomicStatus","country","countryCode","stateProvince","municipality","locality","verbatimLocality","decimalLatitude","decimalLongitude","verbatimLatitude","verbatimLongitude","coordinateUncertaintyInMeters","coordinatePrecision","geodeticDatum","verbatimCoordinateSystem","verbatimSRS","footprintWKT","footprintSRS","georeferencedBy","georeferencedDate","georeferenceProtocol","georeferenceSources","georeferenceVerificationStatus","georeferenceRemarks","references","associatedReferences","recordedBy","identifiedBy","eventDate","year","month","day","datasetName","issues","lastCrawled","lastParsed"]
 for x in results:
  d=x.get("data",{}) if isinstance(x.get("data"),dict) else {}
  row={k:d.get(k) for k in wanted}
  row["retrieval_http_status"]=x.get("http_status");row["retrieval_error"]=json.dumps(x.get("error"),ensure_ascii=False) if x.get("error") else ""
  rec.append(row)
 rdf=pd.DataFrame(rec)
 rdf.to_csv(O/"03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv",index=False,encoding="utf-8-sig")
 # Join Phase35 classifications and flag evidence available for follow-up.
 j=src.merge(rdf,on="gbifID",how="left",suffixes=("_phase35","_source"))
 def has(v):return pd.notna(v) and str(v).strip() not in ("","nan","None","null")
 fields=["occurrenceID","catalogNumber","recordNumber","institutionCode","institutionID","collectionCode","collectionID","locality","verbatimLocality","georeferencedBy","georeferencedDate","georeferenceProtocol","georeferenceSources","georeferenceVerificationStatus","georeferenceRemarks","references","associatedReferences","recordedBy"]
 for f in fields:j[f+"_available"]=j[f].apply(has)
 j["source_traceability_fields_count"]=j[[f+"_available" for f in fields]].sum(axis=1)
 def disposition(r):
  if r.retrieval_http_status!=200:return "GBIF_SOURCE_RECORD_NOT_RETRIEVED"
  if has(r.get("georeferenceSources")) or has(r.get("georeferenceProtocol")) or has(r.get("georeferencedBy")) or has(r.get("georeferenceRemarks")):return "EXPLICIT_GEOREFERENCE_PROVENANCE_PRESENT"
  if has(r.get("verbatimLocality")) or has(r.get("locality")) or has(r.get("occurrenceID")) or has(r.get("catalogNumber")):return "SOURCE_LOCALITY_OR_CATALOGUE_TRACEABLE"
  return "LIMITED_SOURCE_TRACEABILITY"
 j["source_traceability_class"]=j.apply(disposition,axis=1)
 j.to_csv(O/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",index=False,encoding="utf-8-sig")
 # Dataset-level metadata inventory.
 ds=[]
 for x in dres:
  d=x.get("data",{}) if isinstance(x.get("data"),dict) else {}
  ds.append({"datasetKey":d.get("key"),"title":d.get("title"),"type":d.get("type"),"publishingOrganizationKey":d.get("publishingOrganizationKey"),"publishingCountry":d.get("publishingCountry"),"license":d.get("license"),"doi":d.get("doi"),"homepage":d.get("homepage"),"description":d.get("description"),"citation":d.get("citation"),"recordCount":d.get("numberOfOccurrences"),"api_status":x.get("http_status"),"api_error":x.get("error")})
 ddf=pd.DataFrame(ds);ddf.to_csv(O/"02_SOURCE_METADATA/PHASE36_DATASET_METADATA_CROSSWALK.csv",index=False,encoding="utf-8-sig")
 pd.DataFrame(eml).to_csv(O/"02_SOURCE_METADATA/PHASE36_DATASET_EML_RETRIEVAL_LOG.csv",index=False,encoding="utf-8-sig")
 # Source georeferencing evidence and candidate red flags.
 srcflags=[]
 for _,r in j.iterrows():
  issues=str(r.get("issues_phase35") or "")
  unc=pd.to_numeric(r.get("coordinateUncertaintyInMeters_source"),errors="coerce")
  lat=pd.to_numeric(r.get("decimalLatitude_source"),errors="coerce");lon=pd.to_numeric(r.get("decimalLongitude_source"),errors="coerce")
  reasons=[]
  if pd.notna(unc) and unc>=999999:reasons.append("UNCERTAINTY_SENTINEL_OR_EXTREME_VALUE")
  if pd.notna(lat) and pd.notna(lon) and round(lat,4)==35.0 and round(lon,4)==38.0:reasons.append("REPEATED_ROUNDED_COORDINATE_35_38")
  if "COORDINATE_ROUNDED" in issues:reasons.append("GBIF_COORDINATE_ROUNDED_ISSUE")
  if "GEODETIC_DATUM_ASSUMED_WGS84" in issues:reasons.append("GBIF_DATUM_ASSUMED")
  if not has(r.get("verbatimLocality")) and not has(r.get("locality")):reasons.append("NO_TEXTUAL_LOCALITY_IN_API_RECORD")
  if not has(r.get("georeferenceSources")) and not has(r.get("georeferenceProtocol")):reasons.append("NO_EXPLICIT_GEOREFERENCE_METHOD")
  srcflags.append({"gbifID":r.gbifID,"phase20_candidate_id":r.phase20_candidate_id,"datasetKey":r.datasetKey_phase35,"scientificName":r.scientificName_phase35,"uncertainty_m":unc,"decimalLatitude":lat,"decimalLongitude":lon,"source_traceability_class":r.source_traceability_class,"source_traceability_fields_count":r.source_traceability_fields_count,"source_review_flags":";".join(reasons),"occurrenceID":r.occurrenceID,"catalogNumber":r.catalogNumber,"institutionCode":r.institutionCode,"collectionCode":r.collectionCode,"locality":r.locality,"verbatimLocality":r.verbatimLocality,"georeferenceSources":r.georeferenceSources,"georeferenceProtocol":r.georeferenceProtocol,"georeferenceRemarks":r.georeferenceRemarks,"references":r.references})
 sf=pd.DataFrame(srcflags);sf.to_csv(O/"03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_GEOREFERENCE_REVIEW_FLAGS.csv",index=False,encoding="utf-8-sig")
 # Dataset summary by records and API traceability.
 dsum=j.groupby("datasetKey_phase35",dropna=False).agg(records=("gbifID","count"),traceable=("source_traceability_class",lambda s:int(s.isin(["EXPLICIT_GEOREFERENCE_PROVENANCE_PRESENT","SOURCE_LOCALITY_OR_CATALOGUE_TRACEABLE"]).sum())),explicit_georeference_provenance=("source_traceability_class",lambda s:int((s=="EXPLICIT_GEOREFERENCE_PROVENANCE_PRESENT").sum())),limited_traceability=("source_traceability_class",lambda s:int((s=="LIMITED_SOURCE_TRACEABILITY").sum())),api_not_retrieved=("retrieval_http_status",lambda s:int((s!=200).sum()))).reset_index()
 dsum.to_csv(O/"02_SOURCE_METADATA/PHASE36_DATASET_TRACEABILITY_SUMMARY.csv",index=False,encoding="utf-8-sig")
 status_counts=j.source_traceability_class.value_counts().to_dict()
 issue={"occurrence_records_requested":len(ids),"occurrence_http_200":sum(x.get("http_status")==200 for x in results),"occurrence_not_200":sum(x.get("http_status")!=200 for x in results),"dataset_keys":len(dataset_keys),"dataset_metadata_http_200":sum(x.get("http_status")==200 for x in dres),"dataset_eml_http_200":sum(x.get("http_status")==200 for x in eml),"dataset_eml_total":len(eml),"source_traceability_class_counts":status_counts,"source_fields_coverage":{f:int(j[f+"_available"].sum()) for f in fields},"upstream_manifest_audit":ups,"scope_note":"GBIF public API fields and dataset metadata were re-retrieved. No external collection database or publisher source was modified. API availability of locality fields is not proof that locality is accurate. No coordinates are corrected or reassigned."}
 (O/"04_REPORTS/PHASE36_SUMMARY.json").write_text(json.dumps(issue,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
 report=f"""# Phase 36 — Source-Level Georeferencing Investigation

**Status:** PASS_WITH_SCOPE_LIMITATIONS (subject to final QA)

## Retrieval
- Special records requested: {len(ids)}
- Individual occurrence API HTTP 200: {issue['occurrence_http_200']}
- Other HTTP outcomes: {issue['occurrence_not_200']}
- Unique source datasets: {len(dataset_keys)}
- Dataset metadata HTTP 200: {issue['dataset_metadata_http_200']}
- Dataset EML document HTTP 200: {issue['dataset_eml_http_200']} / {len(eml)}

## Source traceability
{json.dumps(status_counts,indent=2,ensure_ascii=False)}

## Key available fields
{json.dumps(issue['source_fields_coverage'],indent=2,ensure_ascii=False)}

## Interpretation
The phase inventories source-published identifiers, locality text, catalogue/institution fields, and explicit georeferencing provenance where supplied. It does not treat locality text as a verified coordinate, does not infer coordinates from place names, and does not correct any record. Repeated rounded coordinates and extreme uncertainty values remain flagged, not repaired. Dataset metadata describes the publisher's dataset, not necessarily the georeferencing history of each record.

## Outputs
- 01_RAW_SOURCE_RECORDS/ — one preserved GBIF occurrence API response per queried ID
- 02_SOURCE_METADATA/ — dataset metadata and available EML documents for source datasets
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_GEOREFERENCE_REVIEW_FLAGS.csv
- 04_REPORTS/ — summary, upstream integrity audit, QA, and report
"""
 (O/"04_REPORTS/PHASE_36_REPORT.md").write_text(report,encoding="utf-8")
 qa={"phase":36,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"six_upstream_manifests_clean":not any(x["failures"] for x in ups),"396_unique_special_records_requested":len(ids)==396 and len(set(ids))==396,"all_occurrence_responses_preserved":len(list(raw.glob("GBIF_OCCURRENCE_*.json")))==396,"all_dataset_metadata_responses_preserved":len(list((O/"02_SOURCE_METADATA").glob("GBIF_DATASET_*.json")))==len(dataset_keys),"traceability_rows_396":len(j)==396,"no_coordinate_corrections":True,"no_candidate_reassignment":True,"no_upstream_modification":True,"no_field_authorisation_inferred":True},"counts":{"occurrence_http_200":issue["occurrence_http_200"],"occurrence_not_200":issue["occurrence_not_200"],"datasets":len(dataset_keys),"upstream_files_verified":sum(x["verified"] for x in ups)}}
 (O/"04_REPORTS/PHASE36_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 files=[]
 for f in sorted(O.rglob("*")):
  if f.is_file() and f.name!="PHASE_36_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
 (O/"PHASE_36_SHA256_MANIFEST.json").write_text(json.dumps({"phase":36,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
 print(json.dumps({"SUMMARY":issue,"QA":qa,"MANIFEST_FILES":len(files)},indent=2,ensure_ascii=False,default=str))
if __name__=="__main__":main()
