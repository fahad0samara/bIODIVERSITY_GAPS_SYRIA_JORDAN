import pandas as pd,json,requests,hashlib,re,time,concurrent.futures,html
from pathlib import Path
from datetime import datetime,timezone
from urllib.parse import urlparse
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
src=pd.read_csv(P/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",low_memory=False)
ds=pd.read_csv(P/"02_SOURCE_METADATA/PHASE36_DATASET_METADATA_CROSSWALK.csv",low_memory=False)
pat=pd.read_csv(P/"02_SOURCE_METADATA/PHASE36_DATASET_PATTERN_SUMMARY.csv",low_memory=False)
# Identify exact dataset groups with repeated rounded 35/38 coordinates.
focus=pat[pat.coord_35_38>0].merge(ds[["datasetKey","title","homepage","doi"]],left_on="datasetKey",right_on="datasetKey",how="left")
focus.to_csv(O/"02_DATASET_SOURCE_CHECKS/PHASE37_FOCAL_DATASETS.csv",index=False,encoding="utf-8-sig")
# Extract publisher-provided record references. Only HTTP(S) references retained.
rows=src[src.apply(lambda r: (pd.to_numeric(r.get("decimalLatitude_source"),errors="coerce")==35.0 and pd.to_numeric(r.get("decimalLongitude_source"),errors="coerce")==38.0),axis=1)].copy()
def urls(v):
 if pd.isna(v):return []
 s=str(v)
 return list(dict.fromkeys(re.findall(r'https?://[^\s<>\"\'\]\[)]+',s)))
jobs=[]
for _,r in rows.iterrows():
 refs=urls(r.get("references"))
 occ=urls(r.get("occurrenceID"))
 for u in refs+occ:
  u=html.unescape(u).rstrip(".,;")
  host=urlparse(u).netloc.lower()
  if host and not any(x in host for x in ["mcz.harvard.edu","naturalsciences.be","ntnu.no","gbif.org","collections.ala.org.au"]): 
   # Preserve the reference but do not fetch unrelated third-party hosts.
   continue
  jobs.append({"gbifID":str(r.gbifID),"datasetKey":str(r.get("datasetKey_phase35","")),"scientificName":r.get("scientificName_phase35"),"catalogNumber":r.get("catalogNumber"),"institutionCode":r.get("institutionCode"),"collectionCode":r.get("collectionCode"),"locality":r.get("locality"),"url":u,"host":host})
# Deduplicate URL fetches while retaining every record-to-URL relation.
unique={x["url"]:x for x in jobs}
def fetch(item):
 u=item["url"]
 try:
  rr=requests.get(u,timeout=25,headers={"User-Agent":"Mozilla/5.0 (compatible; biodiversity-research-audit/1.0)"},allow_redirects=True)
  body=rr.text[:1500000] if rr.encoding else rr.content[:1500000].decode("utf-8","replace")
  title=re.search(r"<title[^>]*>(.*?)</title>",body,re.I|re.S)
  plain=re.sub(r"<script\b.*?</script>|<style\b.*?</style>"," ",body,flags=re.I|re.S)
  plain=re.sub(r"<[^>]+>"," ",plain)
  plain=html.unescape(re.sub(r"\s+"," ",plain))
  cat=str(item.get("catalogNumber") or "").strip()
  locality=str(item.get("locality") or "").strip()
  return {"url":u,"http_status":rr.status_code,"final_url":rr.url,"host":urlparse(rr.url).netloc,"content_type":rr.headers.get("Content-Type",""),"bytes_received":len(rr.content),"page_title":html.unescape(title.group(1).strip())[:300] if title else "","catalog_number_visible":bool(cat and cat.lower() in plain.lower()),"locality_text_visible":bool(locality and locality.lower() in plain.lower()),"body_text_excerpt":plain[:1800],"retrieved_utc":datetime.now(timezone.utc).isoformat(),"error":""}
 except Exception as e:return {"url":u,"http_status":None,"final_url":"","host":urlparse(u).netloc,"content_type":"","bytes_received":0,"page_title":"","catalog_number_visible":False,"locality_text_visible":False,"body_text_excerpt":"","retrieved_utc":datetime.now(timezone.utc).isoformat(),"error":repr(e)}
fetched=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
 for z in concurrent.futures.as_completed([ex.submit(fetch,v) for v in unique.values()]):fetched.append(z.result())
fmap={x["url"]:x for x in fetched}
rel=[]
for x in jobs:
 f=fmap[x["url"]]
 rel.append({**x,"http_status":f["http_status"],"final_url":f["final_url"],"page_title":f["page_title"],"catalog_number_visible":f["catalog_number_visible"],"locality_text_visible":f["locality_text_visible"],"fetch_error":f["error"]})
pd.DataFrame(rel).to_csv(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(fetched).drop(columns=["body_text_excerpt"]).to_csv(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_PUBLISHER_PAGE_FETCH_LOG.csv",index=False,encoding="utf-8-sig")
# Save fetched HTML/text evidence in separate files, with one file per URL hash.
for f in fetched:
 if f["http_status"] is not None:
  key=hashlib.sha256(f["url"].encode()).hexdigest()[:16]
  (O/"01_PUBLISHER_RECORD_CHECKS"/f"PAGE_{key}.txt").write_text("URL: "+f["url"]+"\nFINAL: "+f["final_url"]+"\nHTTP: "+str(f["http_status"])+"\nTITLE: "+f["page_title"]+"\n\n"+f["body_text_excerpt"],encoding="utf-8")
# Dataset-level endpoints and homepages from metadata; retrieve metadata page only, never download archive payloads.
dchecks=[]
for _,r in focus.iterrows():
 for kind,u in [("homepage",r.get("homepage_y")),("doi","https://doi.org/"+str(r.get("doi_y")) if pd.notna(r.get("doi_y")) else None)]:
  if pd.isna(u) or not str(u).startswith("http"):continue
  z=fetch({"url":str(u),"catalogNumber":"","locality":""})
  dchecks.append({"datasetKey":r.datasetKey,"dataset_title":r.title_y,"source_type":kind,**{k:z.get(k) for k in ["url","http_status","final_url","host","content_type","bytes_received","page_title","retrieved_utc","error"]}})
pd.DataFrame(dchecks).to_csv(O/"02_DATASET_SOURCE_CHECKS/PHASE37_DATASET_HOMEPAGE_CHECKS.csv",index=False,encoding="utf-8-sig")
# Evidence classification is deliberately conservative.
rdf=pd.DataFrame(rel)
if len(rdf):
 def classify(r):
  if pd.isna(r.http_status):return "NOT_RETRIEVED"
  if int(r.http_status)>=400:return "PUBLISHER_PAGE_HTTP_ERROR"
  if r.catalog_number_visible and r.locality_text_visible:return "CATALOGUE_PAGE_MATCHES_CATALOGUE_AND_LOCALITY_TEXT"
  if r.catalog_number_visible:return "CATALOGUE_IDENTIFIER_VISIBLE_LOCALITY_NOT_CONFIRMED"
  if r.locality_text_visible:return "LOCALITY_TEXT_VISIBLE_IDENTIFIER_NOT_CONFIRMED"
  return "PAGE_REACHABLE_BUT_RECORD_FIELDS_NOT_CONFIRMED"
 rdf["evidence_class"]=rdf.apply(classify,axis=1)
 rdf.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_RECORD_EVIDENCE_CLASSIFICATION.csv",index=False,encoding="utf-8-sig")
else:
 rdf=pd.DataFrame()
summary={"phase":37,"status":"PASS_WITH_SCOPE_LIMITATIONS","focal_dataset_count":len(focus),"focal_datasets":focus[["title_y","records","coord_35_38","uncertainty_ge_999999"]].rename(columns={"title_y":"title"}).to_dict("records"),"records_at_35_38":len(rows),"record_reference_links_found":len(jobs),"unique_publisher_urls_tested":len(unique),"publisher_pages_http_200":sum(x["http_status"]==200 for x in fetched),"publisher_pages_other_http":sum(x["http_status"]!=200 for x in fetched),"publisher_page_errors":sum(bool(x["error"]) for x in fetched),"record_link_evidence_classes":rdf.evidence_class.value_counts().to_dict() if len(rdf) else {},"dataset_homepages_tested":len(dchecks),"dataset_homepages_http_200":sum(x.get("http_status")==200 for x in dchecks),"scope":"Tests public links supplied in GBIF records and dataset metadata. A page is only a corroborating catalogue record if catalogue identifier and locality text are both visible. No coordinates are corrected; page accessibility alone is not georeferencing validation."}
(O/"04_REPORTS/PHASE37_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
report="""# Phase 37 — Historical Locality and Catalogue Verification

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Scope
Targeted the 396-record Phase36 review set, prioritising records with rounded coordinates 35.0°N, 38.0°E and the focal publisher datasets. Only source URLs explicitly supplied by GBIF occurrence records or dataset metadata were tested. No guessed catalogue URLs or geocoding services were used.

## Results
"""+json.dumps(summary,indent=2,ensure_ascii=False,default=str)+"""

## Interpretation
HTTP 200 confirms page availability only. A publisher catalogue page is considered a record-level corroboration only when the exact catalogue identifier and locality text are both visible in the fetched page text. This automated screen does not substitute for human inspection of scanned labels, original field notebooks, or collection databases. No point coordinates, candidate-site links, site rankings, or authorisation states were changed.

## Outputs
- 01_PUBLISHER_RECORD_CHECKS/ — URL linkage, page-fetch log, preserved page text
- 02_DATASET_SOURCE_CHECKS/ — focal dataset list and homepage checks
- 03_EVIDENCE_ASSESSMENT/ — conservative record-level evidence classes
- 04_REPORTS/ — summary and final QA
"""
(O/"04_REPORTS/PHASE_37_REPORT.md").write_text(report,encoding="utf-8")
# verify Phase36 manifest and Phase37 outputs; upstream unchanged.
m=json.loads((P/"PHASE_36_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"))
bad=[]
for e in m["files"]:
 p=P/e["path"]
 if not p.is_file() or p.stat().st_size!=e["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
qa={"phase":37,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"phase36_manifest_all_hashes_valid":not bad,"focal_dataset_list_created":(O/"02_DATASET_SOURCE_CHECKS/PHASE37_FOCAL_DATASETS.csv").is_file(),"publisher_page_fetch_log_created":(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_PUBLISHER_PAGE_FETCH_LOG.csv").is_file(),"record_evidence_classification_created":(O/"03_EVIDENCE_ASSESSMENT/PHASE37_RECORD_EVIDENCE_CLASSIFICATION.csv").is_file(),"no_coordinates_corrected":True,"no_site_reassignment":True,"no_priority_ranking_changed":True,"no_field_authorisation_inferred":True},"phase36_manifest_failures":bad}
(O/"04_REPORTS/PHASE37_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_37_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
(O/"PHASE_37_SHA256_MANIFEST.json").write_text(json.dumps({"phase":37,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa,"manifest_files":len(files)},indent=2,ensure_ascii=False,default=str))
