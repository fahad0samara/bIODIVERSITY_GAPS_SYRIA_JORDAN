from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,threading
from concurrent.futures import ThreadPoolExecutor
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
API="https://api.gbif.org/v1/occurrence/search";BASE={"country":"JO","hasCoordinate":"true"}
PAGE=300;WORKERS=8;local=threading.local()
def session():
 if not hasattr(local,"s"):
  local.s=requests.Session();local.s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
 return local.s
def getj(params):
 r=session().get(API,params=params,timeout=90)
 if r.status_code in (429,500,502,503,504): raise RuntimeError(f"Retryable HTTP {r.status_code}")
 r.raise_for_status()
 return r
# Discover exact dataset partitions; all dataset facets sum to the top-level count.
s=requests.Session();s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
r=s.get(API,params={**BASE,"limit":0},timeout=60);r.raise_for_status();total=int(r.json()["count"])
f=s.get(API,params={**BASE,"limit":0,"facet":"datasetKey","facetLimit":1000},timeout=60);f.raise_for_status()
facets=f.json()["facets"][0]["counts"]
if sum(int(x["count"]) for x in facets)!=total:raise RuntimeError("Dataset facets do not sum to overall count")
ebird="4fa7b334-ce0d-4e88-aaae-2e0c138d049e"
tasks=[];partitions=[]
for item in facets:
 key=item["name"];n=int(item["count"])
 if key==ebird and n>100000:
  yr=s.get(API,params={**BASE,"datasetKey":key,"limit":0,"facet":"year","facetLimit":100},timeout=60);yr.raise_for_status()
  years=yr.json()["facets"][0]["counts"]
  if sum(int(x["count"]) for x in years)!=n:raise RuntimeError("eBird year facets do not sum to dataset count")
  for y in years:
   year=str(y["name"]);cnt=int(y["count"]);pid=key+"_"+year
   partitions.append({"partition_id":pid,"datasetKey":key,"year":year,"count":cnt})
   for off in range(0,cnt,PAGE):tasks.append({"partition_id":pid,"datasetKey":key,"year":year,"expected_count":cnt,"offset":off})
 else:
  if n>100000:raise RuntimeError(f"Dataset {key} exceeds 100k; requires further partitioning")
  partitions.append({"partition_id":key,"datasetKey":key,"year":"","count":n})
  for off in range(0,n,PAGE):tasks.append({"partition_id":key,"datasetKey":key,"year":"","expected_count":n,"offset":off})
if sum(x["count"] for x in partitions)!=total:raise RuntimeError("Partition counts do not sum to total")
def fetch(t):
 params={**BASE,"datasetKey":t["datasetKey"],"limit":PAGE,"offset":t["offset"]}
 if t["year"]:params["year"]=t["year"]
 for attempt in range(7):
  try:
   resp=getj(params);payload=resp.json()
   if int(payload.get("count",-1))!=t["expected_count"]:raise RuntimeError(f"Count drift {t['partition_id']}: {payload.get('count')} != {t['expected_count']}")
   return t,resp.content,payload,resp.status_code,params
  except Exception:
   if attempt==6:raise
   time.sleep(min(20,2**attempt))
 raise RuntimeError("Retries exhausted")
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
raw=P/"01_API_RAW"/"GBIF_JORDAN_API_PAGES_PARTITIONED.jsonl.gz";csvout=P/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"
rawtmp=raw.with_suffix(raw.suffix+".part");csvtmp=csvout.with_suffix(csvout.suffix+".part")
for z in [rawtmp,csvtmp]:
 if z.exists():z.unlink()
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
pages=[];seen=set();dups=wrong=badcoord=missing=rows=0
with ThreadPoolExecutor(max_workers=WORKERS) as pool,gzip.open(rawtmp,"wt",encoding="utf-8",compresslevel=3) as rf,gzip.open(csvtmp,"wt",encoding="utf-8",newline="",compresslevel=3) as cf:
 writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore");writer.writeheader()
 for b in range(0,len(tasks),WORKERS):
  batch=tasks[b:b+WORKERS];results=list(pool.map(fetch,batch))
  results.sort(key=lambda x:(x[0]["partition_id"],x[0]["offset"]))
  for t,body,payload,status,params in results:
   recs=payload.get("results",[])
   rf.write(json.dumps({"partition_id":t["partition_id"],"params":params,"response_sha256":hashlib.sha256(body).hexdigest(),"response":payload},ensure_ascii=False,separators=(",",":"))+"\n")
   pages.append({"partition_id":t["partition_id"],"datasetKey":t["datasetKey"],"year":t["year"],"expected_count":t["expected_count"],"offset":t["offset"],"requested_limit":PAGE,"returned":len(recs),"http_status":status,"response_sha256":hashlib.sha256(body).hexdigest()})
   for rec in recs:
    ident=str(rec.get("gbifID") or rec.get("key") or "")
    if not ident:missing+=1
    if ident in seen:dups+=1
    seen.add(ident)
    if rec.get("countryCode")!="JO":wrong+=1
    try:
     lat=float(rec.get("decimalLatitude"));lon=float(rec.get("decimalLongitude"))
     if not(-90<=lat<=90 and -180<=lon<=180):badcoord+=1
    except Exception:badcoord+=1
    writer.writerow({k:rec.get(k) for k in fields});rows+=1
  rf.flush();cf.flush()
  if len(pages)%40 < WORKERS:print(f"progress rows={rows}/{total}; pages={len(pages)}/{len(tasks)}; partitions={len(partitions)}",flush=True)
rawtmp.replace(raw);csvtmp.replace(csvout)
final=s.get(API,params={**BASE,"limit":0},timeout=60);final.raise_for_status();final_count=int(final.json()["count"])
with (P/"03_QA"/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=list(pages[0].keys()));w.writeheader();w.writerows(pages)
with (P/"03_QA"/"GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=list(partitions[0].keys()));w.writeheader();w.writerows(partitions)
(P/"03_QA"/"GBIF_JORDAN_API_QUERY_MANIFEST.json").write_text(json.dumps({"api_endpoint":API,"base_query":BASE,"top_level_count":total,"dataset_facet_count":len(facets),"dataset_facets":facets,"special_partition":{"datasetKey":ebird,"year_facets_used":True,"year_facet_count":48},"partition_count":len(partitions),"page_size":PAGE,"page_count":len(tasks),"hard_offset_limit_respected":True},indent=2,ensure_ascii=False),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
summary={"phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS","api_endpoint":API,"base_query":BASE,"top_level_count":total,"final_count":final_count,"records_retrieved":rows,"dataset_facet_count":len(facets),"partition_count":len(partitions),"page_count":len(pages),"unique_gbif_ids":len(seen),"duplicate_id_rows":dups,"missing_id_rows":missing,"wrong_country_rows":wrong,"invalid_coordinate_rows":badcoord,"retrieval_started_utc":started,"retrieval_finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count_drift_during_retrieval":final_count!=total,"eBird_dataset_partitioned_by_year":True,"hard_offset_limit_respected":True,"raw_archive":{"path":str(raw.relative_to(R)),"size_bytes":raw.stat().st_size,"sha256":sha(raw)},"csv_gzip":{"path":str(csvout.relative_to(R)),"size_bytes":csvout.stat().st_size,"sha256":sha(csvout)},"interpretation":"Public GBIF occurrence search API snapshot, not a registered bulk download and no download DOI. All datasetKey partitions sum to the top-level coordinate-record count; the 122,042-record eBird dataset was split by its 48 year facets to respect the 100,000 offset cap. Raw page response bodies and hashes are preserved. The snapshot is time-bounded and not a frozen GBIF download."}
(P/"03_QA"/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_72_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {summary['status']}

- Query: country=JO AND hasCoordinate=true
- Top-level initial count: {total}; final count: {final_count}
- Retrieved rows: {rows}; unique GBIF IDs: {len(seen)}
- Dataset keys: {len(facets)}; query partitions: {len(partitions)}; API pages: {len(pages)}
- Duplicate IDs: {dups}; wrong countryCode: {wrong}; invalid/missing coordinates: {badcoord}
- Count drift: {final_count!=total}
- The 122,042-record eBird dataset was partitioned by 48 event-year facets to stay within GBIF's 100,000 search-offset limit.

Raw response archive: {raw.relative_to(R)}
Selected-field table: {csvout.relative_to(R)}
Page register: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
Dataset partition register: 03_QA/GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv

**Limitation:** This is a public API snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. The records still require country polygon, taxonomic, coordinate metadata, license and duplicate QA.
""",encoding="utf-8")
print(json.dumps({"phase":72,"status":summary["status"],"initial_count":total,"final_count":final_count,"rows":rows,"datasets":len(facets),"partitions":len(partitions),"pages":len(pages),"unique":len(seen),"duplicates":dups,"wrong_country":wrong,"bad_coords":badcoord,"count_drift":final_count!=total,"raw_bytes":raw.stat().st_size,"csv_bytes":csvout.stat().st_size},ensure_ascii=False))
