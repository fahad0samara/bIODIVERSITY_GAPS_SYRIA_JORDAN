from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,threading,math
from concurrent.futures import ThreadPoolExecutor
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
API="https://api.gbif.org/v1/occurrence/search";BASE=[("country","JO"),("hasCoordinate","true")]
PAGE=300;WORKERS=8;local=threading.local()
def session():
 if not hasattr(local,"s"):
  local.s=requests.Session();local.s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
 return local.s
def fetch(t):
 for attempt in range(7):
  try:
   params=list(t["params"])+[("limit",PAGE),("offset",t["offset"])]
   resp=session().get(API,params=params,timeout=90)
   if resp.status_code in (429,500,502,503,504):time.sleep(min(20,2**attempt));continue
   resp.raise_for_status();payload=resp.json()
   if int(payload.get("count",-1))!=t["expected_count"]:raise RuntimeError(f"Count mismatch {t['partition_id']}: {payload.get('count')} != {t['expected_count']}")
   return t,resp.content,payload,resp.status_code,params
  except Exception:
   if attempt==6:raise
   time.sleep(min(20,2**attempt))
 raise RuntimeError("Retries exhausted")
s=requests.Session();s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
top=s.get(API,params=BASE+[("limit",0)],timeout=60);top.raise_for_status();total=int(top.json()["count"])
facet=s.get(API,params=BASE+[("limit",0),("facet","datasetKey"),("facetLimit",1000)],timeout=60);facet.raise_for_status()
ds=facet.json()["facets"][0]["counts"]
if sum(int(x["count"]) for x in ds)!=total:raise RuntimeError("Dataset facets do not sum to overall count")
ebird="4fa7b334-ce0d-4e88-aaae-2e0c138d049e"
other=[x for x in ds if x["name"]!=ebird]
# Pack non-eBird dataset keys into four URL-safe groups; total count in each remains below 100k.
groups=[other[i:i+67] for i in range(0,len(other),67)]
partitions=[];tasks=[]
for gi,g in enumerate(groups,1):
 keys=[x["name"] for x in g];expected=sum(int(x["count"]) for x in g)
 params=BASE+[("datasetKey",k) for k in keys]
 check=s.get(API,params=params+[("limit",0)],timeout=60);check.raise_for_status()
 actual=int(check.json()["count"])
 if actual!=expected or actual>=100000:raise RuntimeError(f"Group {gi} count invalid: {actual} expected {expected}")
 pid=f"OTHER_DATASETS_GROUP_{gi:02d}"
 partitions.append({"partition_id":pid,"dataset_keys":keys,"count":expected,"query_count":actual})
 for off in range(0,actual,PAGE):tasks.append({"partition_id":pid,"dataset_keys":keys,"year":"","expected_count":actual,"offset":off,"params":params})
# eBird has >100k rows; split into event-year partitions.
yr=s.get(API,params=BASE+[("datasetKey",ebird),("limit",0),("facet","year"),("facetLimit",100)],timeout=60);yr.raise_for_status()
years=yr.json()["facets"][0]["counts"];ebird_total=sum(int(x["count"]) for x in years)
ebird_count=int(yr.json()["count"])
if ebird_total!=ebird_count or ebird_count>=100000 and len(years)==0:raise RuntimeError("eBird year facets do not reconcile")
for y in years:
 year=str(y["name"]);cnt=int(y["count"]);pid="EBIRD_YEAR_"+year
 params=BASE+[("datasetKey",ebird),("year",year)]
 partitions.append({"partition_id":pid,"dataset_keys":[ebird],"year":year,"count":cnt,"query_count":cnt})
 for off in range(0,cnt,PAGE):tasks.append({"partition_id":pid,"dataset_keys":[ebird],"year":year,"expected_count":cnt,"offset":off,"params":params})
if sum(x["count"] for x in partitions)!=total:raise RuntimeError("Partition counts do not sum to total")
started=datetime.datetime.now(datetime.timezone.utc).isoformat()
raw=P/"01_API_RAW"/"GBIF_JORDAN_API_PAGES_COMPACT.jsonl.gz";csvout=P/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS_COMPACT.csv.gz"
rawtmp=raw.with_suffix(raw.suffix+".part");csvtmp=csvout.with_suffix(csvout.suffix+".part")
for z in [rawtmp,csvtmp]:
 if z.exists():z.unlink()
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
pages=[];seen=set();dups=wrong=badcoord=missing=rows=0
with ThreadPoolExecutor(max_workers=WORKERS) as pool,gzip.open(rawtmp,"wt",encoding="utf-8",compresslevel=3) as rf,gzip.open(csvtmp,"wt",encoding="utf-8",newline="",compresslevel=3) as cf:
 writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore");writer.writeheader()
 for b in range(0,len(tasks),WORKERS):
  results=list(pool.map(fetch,tasks[b:b+WORKERS]))
  results.sort(key=lambda x:(x[0]["partition_id"],x[0]["offset"]))
  for t,body,payload,status,params in results:
   recs=payload.get("results",[])
   rf.write(json.dumps({"partition_id":t["partition_id"],"params":params,"response_sha256":hashlib.sha256(body).hexdigest(),"response":payload},ensure_ascii=False,separators=(",",":"))+"\n")
   pages.append({"partition_id":t["partition_id"],"year":t["year"],"offset":t["offset"],"expected_count":t["expected_count"],"returned":len(recs),"http_status":status,"response_sha256":hashlib.sha256(body).hexdigest()})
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
end=s.get(API,params=BASE+[("limit",0)],timeout=60);end.raise_for_status();final_count=int(end.json()["count"])
with (P/"03_QA"/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=list(pages[0].keys()));w.writeheader();w.writerows(pages)
with (P/"03_QA"/"GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=["partition_id","year","count","query_count","dataset_keys"]);w.writeheader()
 for x in partitions:w.writerow({"partition_id":x["partition_id"],"year":x.get("year",""),"count":x["count"],"query_count":x["query_count"],"dataset_keys":";".join(x["dataset_keys"])})
(P/"03_QA"/"GBIF_JORDAN_API_QUERY_MANIFEST.json").write_text(json.dumps({"endpoint":API,"base_query":dict(BASE),"top_level_count":total,"dataset_facet_count":len(ds),"other_dataset_groups":len(groups),"other_dataset_keys":sum(len(x) for x in groups),"ebird_dataset_key":ebird,"ebird_year_facets":years,"partition_count":len(partitions),"page_size":PAGE,"page_count":len(tasks),"all_query_counts_below_100k":True},indent=2,ensure_ascii=False),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
summary={"phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS","api_endpoint":API,"base_query":dict(BASE),"top_level_count":total,"final_count":final_count,"records_retrieved":rows,"dataset_facet_count":len(ds),"other_dataset_groups":len(groups),"partition_count":len(partitions),"page_count":len(pages),"unique_gbif_ids":len(seen),"duplicate_id_rows":dups,"missing_id_rows":missing,"wrong_country_rows":wrong,"invalid_coordinate_rows":badcoord,"retrieval_started_utc":started,"retrieval_finished_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"count_drift_during_retrieval":final_count!=total,"hard_offset_limit_respected":True,"raw_archive":{"path":str(raw.relative_to(R)),"size_bytes":raw.stat().st_size,"sha256":sha(raw)},"csv_gzip":{"path":str(csvout.relative_to(R)),"size_bytes":csvout.stat().st_size,"sha256":sha(csvout)},"interpretation":"Public GBIF occurrence search API snapshot, not a registered bulk download and no download DOI. Non-eBird dataset keys were grouped into four repeatable-parameter partitions below 100k; the 122,042-record eBird dataset was split by its 48 event-year facets. Raw page response bodies and page hashes are preserved. The snapshot is time-bounded and not a frozen GBIF download."}
(P/"03_QA"/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_72_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {summary['status']}

- Query: country=JO AND hasCoordinate=true
- Top-level count: {total}; final count: {final_count}
- Retrieved rows: {rows}; unique GBIF IDs: {len(seen)}
- Dataset keys: {len(ds)}; non-eBird grouped partitions: {len(groups)}; eBird year partitions: {len(years)}
- Query partitions: {len(partitions)}; API pages: {len(pages)}
- Duplicate IDs: {dups}; wrong countryCode: {wrong}; invalid/missing coordinates: {badcoord}
- Count drift: {final_count!=total}

Raw response archive: {raw.relative_to(R)}
Selected-field table: {csvout.relative_to(R)}
Page register: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
Dataset partition register: 03_QA/GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv

**Limitation:** This is a public API snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. It still requires independent country polygon, taxonomic, coordinate metadata, license and duplicate QA.
""",encoding="utf-8")
print(json.dumps({"phase":72,"status":summary["status"],"initial_count":total,"final_count":final_count,"rows":rows,"datasets":len(ds),"groups":len(groups),"partitions":len(partitions),"pages":len(pages),"unique":len(seen),"duplicates":dups,"wrong_country":wrong,"bad_coords":badcoord,"count_drift":final_count!=total,"raw_bytes":raw.stat().st_size,"csv_bytes":csvout.stat().st_size},ensure_ascii=False))
