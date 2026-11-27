from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,sys,collections
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
API="https://api.gbif.org/v1/occurrence/search"
BASE={"country":"JO","hasCoordinate":"true"}
PAGE=300
session=requests.Session()
session.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0 (reproducible open-data research)"})
def get(params):
 for attempt in range(6):
  try:
   r=session.get(API,params=params,timeout=60)
   if r.status_code in (429,500,502,503,504):
    time.sleep(2*(attempt+1));continue
   r.raise_for_status()
   return r
  except Exception:
   if attempt==5: raise
   time.sleep(2*(attempt+1))
meta0=get({**BASE,"limit":0}).json()
count=int(meta0["count"])
if count<1: raise SystemExit("GBIF returned zero records")
retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat()
raw_path=P/"01_API_RAW"/"GBIF_JORDAN_API_PAGES.jsonl.gz"
csv_path=P/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
register=[]
seen=set(); dup=0; rows=0; badcountry=0; badcoord=0; missing_id=0
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
with gzip.open(raw_path,"wt",encoding="utf-8") as raw, gzip.open(csv_path,"wt",encoding="utf-8",newline="") as cf:
 writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore")
 writer.writeheader()
 for offset in range(0,count,PAGE):
  started=datetime.datetime.now(datetime.timezone.utc).isoformat()
  resp=get({**BASE,"limit":PAGE,"offset":offset})
  payload=resp.json()
  results=payload.get("results",[])
  if int(payload.get("count",-1))!=count:
   raise RuntimeError(f"Count drift at offset {offset}: {payload.get('count')} != {count}")
  raw.write(json.dumps({"offset":offset,"limit":PAGE,"retrieved_utc":started,"http_status":resp.status_code,"response":payload},ensure_ascii=False,separators=(",",":"))+"\n")
  body=resp.content
  register.append({"offset":offset,"requested_limit":PAGE,"returned":len(results),"http_status":resp.status_code,"retrieved_utc":started,"response_sha256":hashlib.sha256(body).hexdigest()})
  for rec in results:
   key=str(rec.get("gbifID") or rec.get("key") or "")
   if not key: missing_id+=1
   if key in seen: dup+=1
   seen.add(key)
   if rec.get("countryCode")!="JO": badcountry+=1
   try:
    lat=float(rec.get("decimalLatitude"));lon=float(rec.get("decimalLongitude"))
    if not (-90<=lat<=90 and -180<=lon<=180): badcoord+=1
   except Exception: badcoord+=1
   writer.writerow({k:rec.get(k) for k in fields})
   rows+=1
  if offset % 15000==0:
   print(f"progress offset={offset} rows={rows}/{count} pages={len(register)}",flush=True)
  time.sleep(0.08)
final_count=int(get({**BASE,"limit":0}).json()["count"])
with (P/"03_QA"/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(register[0].keys()));w.writeheader();w.writerows(register)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
summary={
 "phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS",
 "api_endpoint":API,"query":BASE,"page_size":PAGE,"initial_count":count,"final_count":final_count,
 "records_retrieved":rows,"pages_retrieved":len(register),"unique_gbif_ids":len(seen)- (1 if "" in seen else 0),
 "duplicate_id_rows":dup,"missing_id_rows":missing_id,"wrong_country_rows":badcountry,"invalid_coordinate_rows":badcoord,
 "retrieval_started_utc":retrieved_at,"retrieval_finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "count_drift_during_retrieval":final_count!=count,"api_response_pages_archive":{"path":str(raw_path.relative_to(R)),"size_bytes":raw_path.stat().st_size,"sha256":sha(raw_path)},
 "coordinate_records_csv_gzip":{"path":str(csv_path.relative_to(R)),"size_bytes":csv_path.stat().st_size,"sha256":sha(csv_path)},
 "interpretation":"Public GBIF occurrence search API snapshot, not a registered GBIF bulk download and therefore no GBIF download DOI. API pages were retrieved sequentially and preserved with response-page hashes. Counts may change between pages; retrieval window and count drift are recorded. Records require independent country polygon, coordinate, metadata, taxonomic, license and duplicate QA before analysis."
}
(P/"03_QA"/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_72_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {summary['status']}

## Acquisition
- Endpoint: {API}
- Exact query: country=JO AND hasCoordinate=true
- Initial count: {count}
- Final count after retrieval: {final_count}
- Rows retrieved: {rows}
- API pages: {len(register)} at up to {PAGE} records/page
- Unique GBIF identifiers: {len(seen)}
- Duplicate identifier rows: {dup}
- Wrong-country rows: {badcountry}
- Invalid/missing numeric coordinate rows: {badcoord}

## Files
- Raw page-response archive: {raw_path.relative_to(R)}
- Selected-field occurrence CSV (gzip): {csv_path.relative_to(R)}
- Page response register with SHA-256: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
- Machine-readable acquisition summary: 03_QA/GBIF_JORDAN_API_ACQUISITION_SUMMARY.json

## Important limitation
This is a reproducible public API retrieval snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. The API result count can change during pagination; count drift is recorded. The records have not yet passed independent Jordan point-in-polygon validation, taxonomic and metadata QA, duplicate review or harmonised spatial analysis. Do not treat the API snapshot as a cleaned analytical dataset.
""",encoding="utf-8")
print(json.dumps({"phase":72,"status":summary["status"],"initial_count":count,"final_count":final_count,"rows":rows,"pages":len(register),"duplicates":dup,"bad_country":badcountry,"bad_coords":badcoord,"count_drift":final_count!=count,"raw_bytes":raw_path.stat().st_size,"csv_bytes":csv_path.stat().st_size},ensure_ascii=False))
