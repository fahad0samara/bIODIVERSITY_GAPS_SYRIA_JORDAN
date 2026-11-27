from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,collections
from concurrent.futures import ThreadPoolExecutor
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
API="https://api.gbif.org/v1/occurrence/search"
BASE={"country":"JO","hasCoordinate":"true"}
PAGE=300; WORKERS=8
HEAD={"User-Agent":"BiodiversityObservationCoverageResearch/1.0"}
def fetch(offset):
 for attempt in range(7):
  try:
   r=requests.get(API,params={**BASE,"limit":PAGE,"offset":offset},headers=HEAD,timeout=90)
   if r.status_code in (429,500,502,503,504):
    time.sleep(min(30,2**attempt));continue
   r.raise_for_status()
   payload=r.json()
   return offset,r.content,payload,r.status_code
  except Exception:
   if attempt==6: raise
   time.sleep(min(30,2**attempt))
 raise RuntimeError("retry exhaustion")
meta=requests.get(API,params={**BASE,"limit":0},headers=HEAD,timeout=60);meta.raise_for_status()
count=int(meta.json()["count"])
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
raw_path=P/"01_API_RAW"/"GBIF_JORDAN_API_PAGES.jsonl.gz"
csv_path=P/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
register=[];seen=set();dups=wrong=badcoord=missing=rows=0
offsets=list(range(0,count,PAGE))
with ThreadPoolExecutor(max_workers=WORKERS) as pool, gzip.open(raw_path,"wt",encoding="utf-8") as raw, gzip.open(csv_path,"wt",encoding="utf-8",newline="") as cf:
 writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore");writer.writeheader()
 for bstart in range(0,len(offsets),WORKERS):
  batch=offsets[bstart:bstart+WORKERS]
  results=list(pool.map(fetch,batch))
  results.sort(key=lambda x:x[0])
  for offset,body,payload,status in results:
   if int(payload.get("count",-1))!=count: raise RuntimeError(f"Count drift at offset {offset}: {payload.get('count')} != {count}")
   raw.write(body.decode("utf-8")+"\n")
   recs=payload.get("results",[])
   register.append({"offset":offset,"requested_limit":PAGE,"returned":len(recs),"http_status":status,"response_sha256":hashlib.sha256(body).hexdigest()})
   for rec in recs:
    ident=str(rec.get("gbifID") or rec.get("key") or "")
    if not ident: missing+=1
    if ident in seen: dups+=1
    seen.add(ident)
    if rec.get("countryCode")!="JO": wrong+=1
    try:
     lat=float(rec.get("decimalLatitude"));lon=float(rec.get("decimalLongitude"))
     if not (-90<=lat<=90 and -180<=lon<=180): badcoord+=1
    except Exception: badcoord+=1
    writer.writerow({k:rec.get(k) for k in fields});rows+=1
  if rows % 15000 < PAGE*WORKERS:
   print(f"progress rows={rows}/{count}; pages={len(register)}/{len(offsets)}",flush=True)
final_resp=requests.get(API,params={**BASE,"limit":0},headers=HEAD,timeout=60);final_resp.raise_for_status()
final_count=int(final_resp.json()["count"])
with (P/"03_QA"/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(register[0].keys()));w.writeheader();w.writerows(register)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
summary={"phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS","api_endpoint":API,"query":BASE,"page_size":PAGE,"workers":WORKERS,"initial_count":count,"final_count":final_count,"records_retrieved":rows,"pages_retrieved":len(register),"unique_gbif_ids":len(seen),"duplicate_id_rows":dups,"missing_id_rows":missing,"wrong_country_rows":wrong,"invalid_coordinate_rows":badcoord,"retrieval_started_utc":started,"retrieval_finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count_drift_during_retrieval":final_count!=count,"api_response_pages_archive":{"path":str(raw_path.relative_to(R)),"size_bytes":raw_path.stat().st_size,"sha256":sha(raw_path)},"coordinate_records_csv_gzip":{"path":str(csv_path.relative_to(R)),"size_bytes":csv_path.stat().st_size,"sha256":sha(csv_path)},"interpretation":"Public GBIF occurrence search API snapshot, not a registered GBIF bulk download and therefore no GBIF download DOI. Raw page response bodies are preserved in request-offset order and page hashes recorded. Counts may change between pages; retrieval window and count drift are recorded. Records require independent country polygon, coordinate, metadata, taxonomic, license and duplicate QA before analysis."}
(P/"03_QA"/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_72_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {summary['status']}

- Endpoint: {API}
- Query: country=JO AND hasCoordinate=true
- Initial count: {count}; final count: {final_count}
- Retrieved rows: {rows}; pages: {len(register)}; unique GBIF IDs: {len(seen)}
- Duplicate IDs: {dups}; wrong countryCode: {wrong}; invalid/missing numeric coordinates: {badcoord}
- Count drift: {final_count!=count}

Raw page archive: {raw_path.relative_to(R)}
Selected-field occurrence table: {csv_path.relative_to(R)}
Page register and SHA-256: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv

**Limitation:** This is a reproducible public API retrieval snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. It still requires independent Jordan polygon QA, metadata/taxonomy checks, license review and harmonised spatial analysis.
""",encoding="utf-8")
print(json.dumps({"phase":72,"status":summary["status"],"initial_count":count,"final_count":final_count,"rows":rows,"pages":len(register),"unique":len(seen),"duplicates":dups,"wrong_country":wrong,"bad_coords":badcoord,"count_drift":final_count!=count,"raw_bytes":raw_path.stat().st_size,"csv_bytes":csv_path.stat().st_size},ensure_ascii=False))
