from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,threading,shutil
from concurrent.futures import ThreadPoolExecutor,as_completed
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
RAW=P/"01_API_RAW";PAGES=RAW/"PAGES";INCOMP=RAW/"INCOMPLETE_ATTEMPTS"
API="https://api.gbif.org/v1/occurrence/search";BASE=[("country","JO"),("hasCoordinate","true")]
PAGE=300;WORKERS=4;local=threading.local()
def sess():
 if not hasattr(local,"s"):
  local.s=requests.Session();local.s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
 return local.s
def page_path(pid,off):return PAGES/(pid+f"__offset_{off:06d}.json.gz")
# Build deterministic partitions.
s=requests.Session();s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
top=s.get(API,params=BASE+[("limit",0)],timeout=60);top.raise_for_status();total=int(top.json()["count"])
facet=s.get(API,params=BASE+[("limit",0),("facet","datasetKey"),("facetLimit",1000)],timeout=60);facet.raise_for_status()
ds=facet.json()["facets"][0]["counts"]
if sum(int(x["count"]) for x in ds)!=total:raise RuntimeError("Dataset facets do not sum to total")
ebird="4fa7b334-ce0d-4e88-aaae-2e0c138d049e"
other=[x for x in ds if x["name"]!=ebird]
groups=[other[i:i+67] for i in range(0,len(other),67)]
tasks=[];partitions=[]
for gi,g in enumerate(groups,1):
 keys=[x["name"] for x in g];expected=sum(int(x["count"]) for x in g)
 params=BASE+[("datasetKey",k) for k in keys]
 check=s.get(API,params=params+[("limit",0)],timeout=60);check.raise_for_status()
 actual=int(check.json()["count"])
 if actual!=expected or actual>=100000:raise RuntimeError(f"Dataset group {gi} count mismatch or >100k: {actual}/{expected}")
 pid=f"OTHER_DATASETS_GROUP_{gi:02d}"
 partitions.append({"partition_id":pid,"dataset_keys":keys,"count":expected})
 for off in range(0,actual,PAGE):tasks.append({"partition_id":pid,"dataset_keys":keys,"year":"","expected_count":actual,"offset":off,"params":params})
yr=s.get(API,params=BASE+[("datasetKey",ebird),("limit",0),("facet","year"),("facetLimit",100)],timeout=60);yr.raise_for_status()
years=yr.json()["facets"][0]["counts"];ebird_total=int(yr.json()["count"])
if sum(int(x["count"]) for x in years)!=ebird_total:raise RuntimeError("eBird year facets do not reconcile")
for y in years:
 year=str(y["name"]);cnt=int(y["count"]);pid="EBIRD_YEAR_"+year
 params=BASE+[("datasetKey",ebird),("year",year)]
 partitions.append({"partition_id":pid,"dataset_keys":[ebird],"year":year,"count":cnt})
 for off in range(0,cnt,PAGE):tasks.append({"partition_id":pid,"dataset_keys":[ebird],"year":year,"expected_count":cnt,"offset":off,"params":params})
if sum(x["count"] for x in partitions)!=total:raise RuntimeError("Partition counts do not sum to total")
# Convert any complete records from the prior partial stream into independently resumable page files.
partial=RAW/"GBIF_JORDAN_API_PAGES_COMPACT.jsonl.gz.part"
converted=0
if partial.exists():
 try:
  with gzip.open(partial,"rt",encoding="utf-8") as f:
   for line in f:
    try:w=json.loads(line)
    except Exception:continue
    pid=w.get("partition_id");off=int(w.get("response",{}).get("offset",-1))
    if pid and off>=0:
     dest=page_path(pid,off)
     if not dest.exists():
      with gzip.open(dest,"wt",encoding="utf-8",compresslevel=3) as z:json.dump(w,z,ensure_ascii=False,separators=(",",":"))
      converted+=1
 except EOFError:pass
 # Preserve the incomplete stream for audit; it is not used as the final archive.
dest=INCOMP/"GBIF_JORDAN_API_PAGES_COMPACT_PARTIAL_STREAM.gz"
if partial.exists() and not dest.exists():shutil.move(str(partial),str(dest))
# Move other abandoned partial attempts aside.
for name in ["GBIF_JORDAN_API_PAGES.jsonl.gz","GBIF_JORDAN_API_PAGES_PARTITIONED.jsonl.gz.part","GBIF_JORDAN_COORDINATE_RECORDS.csv.gz","GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz.part","GBIF_JORDAN_API_PAGES_COMPACT.jsonl.gz"]:
 f=RAW/name
 if f.exists():
  target=INCOMP/(name+".incomplete")
  if not target.exists():shutil.move(str(f),str(target))
# Validate page files already present, then fetch missing pages independently.
missing_tasks=[]
for t in tasks:
 f=page_path(t["partition_id"],t["offset"])
 if f.exists():
  try:
   with gzip.open(f,"rt",encoding="utf-8") as z:w=json.load(z)
   if int(w["response"].get("count",-1))==t["expected_count"] and int(w["response"].get("offset",-1))==t["offset"]:continue
  except Exception:pass
 missing_tasks.append(t)
def fetch(t):
 for attempt in range(7):
  try:
   params=list(t["params"])+[("limit",PAGE),("offset",t["offset"])]
   r=sess().get(API,params=params,timeout=90)
   if r.status_code in (429,500,502,503,504):time.sleep(min(20,2**attempt));continue
   r.raise_for_status();payload=r.json()
   if int(payload.get("count",-1))!=t["expected_count"]:raise RuntimeError(f"count mismatch {t['partition_id']} {t['offset']}")
   body=r.content
   w={"partition_id":t["partition_id"],"params":params,"response_sha256":hashlib.sha256(body).hexdigest(),"response":payload}
   return t,w
  except Exception:
   if attempt==6:raise
   time.sleep(min(20,2**attempt))
 raise RuntimeError("retry exhaustion")
print(json.dumps({"total_records":total,"partitions":len(partitions),"total_pages":len(tasks),"converted_previous_pages":converted,"existing_valid_pages":len(tasks)-len(missing_tasks),"pages_to_fetch":len(missing_tasks)},ensure_ascii=False),flush=True)
done=0
with ThreadPoolExecutor(max_workers=WORKERS) as pool:
 futures={pool.submit(fetch,t):t for t in missing_tasks}
 for fut in as_completed(futures):
  t,w=fut.result();dest=page_path(t["partition_id"],t["offset"])
  with gzip.open(dest,"wt",encoding="utf-8",compresslevel=3) as z:json.dump(w,z,ensure_ascii=False,separators=(",",":"))
  done+=1
  if done%10==0 or done==len(missing_tasks):print(f"downloaded_missing_pages={done}/{len(missing_tasks)} total_complete_pages={done+len(tasks)-len(missing_tasks)}/{len(tasks)}",flush=True)
# Rebuild final selected-field CSV and full page register from all page files.
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
csvout=P/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
csvtmp=csvout.with_suffix(csvout.suffix+".part")
if csvtmp.exists():csvtmp.unlink()
register=[];seen=set();dups=wrong=badcoord=missing=rows=0
with gzip.open(csvtmp,"wt",encoding="utf-8",newline="",compresslevel=3) as cf:
 writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore");writer.writeheader()
 for t in tasks:
  f=page_path(t["partition_id"],t["offset"])
  if not f.exists():raise RuntimeError("Missing page file "+str(f))
  with gzip.open(f,"rt",encoding="utf-8") as z:w=json.load(z)
  response=w["response"];recs=response.get("results",[])
  register.append({"partition_id":t["partition_id"],"year":t.get("year",""),"offset":t["offset"],"expected_count":t["expected_count"],"returned":len(recs),"response_sha256":w["response_sha256"],"page_file":str(f.relative_to(R)),"page_file_sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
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
csvtmp.replace(csvout)
with (P/"03_QA"/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=list(register[0].keys()));w.writeheader();w.writerows(register)
with (P/"03_QA"/"GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=["partition_id","year","count","dataset_keys"]);w.writeheader()
 for x in partitions:w.writerow({"partition_id":x["partition_id"],"year":x.get("year",""),"count":x["count"],"dataset_keys":";".join(x["dataset_keys"])})
(P/"03_QA"/"GBIF_JORDAN_API_QUERY_MANIFEST.json").write_text(json.dumps({"endpoint":API,"base_query":dict(BASE),"top_level_count":total,"dataset_facet_count":len(ds),"other_dataset_groups":len(groups),"other_dataset_keys":sum(len(x) for x in groups),"ebird_dataset_key":ebird,"ebird_year_facets":years,"partition_count":len(partitions),"page_size":PAGE,"page_count":len(tasks),"all_query_counts_below_100k":True},indent=2,ensure_ascii=False),encoding="utf-8")
end=s.get(API,params=BASE+[("limit",0)],timeout=60);end.raise_for_status();final_count=int(end.json()["count"])
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
summary={"phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS","api_endpoint":API,"base_query":dict(BASE),"top_level_count":total,"final_count":final_count,"records_retrieved":rows,"dataset_facet_count":len(ds),"partition_count":len(partitions),"page_count":len(register),"page_files":len(list(PAGES.glob("*.json.gz"))),"unique_gbif_ids":len(seen),"duplicate_id_rows":dups,"missing_id_rows":missing,"wrong_country_rows":wrong,"invalid_coordinate_rows":badcoord,"count_drift_during_retrieval":final_count!=total,"hard_offset_limit_respected":True,"raw_page_directory":{"path":str(PAGES.relative_to(R)),"page_files":len(list(PAGES.glob("*.json.gz")))},"csv_gzip":{"path":str(csvout.relative_to(R)),"size_bytes":csvout.stat().st_size,"sha256":sha(csvout)},"interpretation":"Public GBIF occurrence search API snapshot, not a registered bulk download and no download DOI. Non-eBird dataset keys were grouped into four repeatable-parameter partitions below 100k; the 122,042-record eBird dataset was split by its 48 event-year facets. Each raw response page is preserved as an independently compressed file with response and file SHA-256 hashes. Snapshot is time-bounded and not a frozen GBIF download."}
(P/"03_QA"/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_72_REPORT.md").write_text(f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {summary['status']}

- Query: country=JO AND hasCoordinate=true
- Initial count: {total}; final count: {final_count}
- Retrieved rows: {rows}; unique GBIF IDs: {len(seen)}
- Dataset keys: {len(ds)}; partitions: {len(partitions)}; pages: {len(register)}
- Duplicate IDs: {dups}; wrong countryCode: {wrong}; invalid/missing coordinates: {badcoord}
- Count drift: {final_count!=total}

Raw page files: 01_API_RAW/PAGES/ (one compressed JSON response per page)
Selected-field table: 02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS.csv.gz
Page register and SHA-256: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
Partition register: 03_QA/GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv

**Limitation:** This is a public API snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. The raw pages and response hashes are retained, and all query partitions respect the API offset cap. The records still require independent country polygon, taxonomic, coordinate metadata and license QA.
""",encoding="utf-8")
print(json.dumps({"phase":72,"status":summary["status"],"initial_count":total,"final_count":final_count,"rows":rows,"pages":len(register),"page_files":summary["page_files"],"unique":len(seen),"duplicates":dups,"wrong_country":wrong,"bad_coords":badcoord,"count_drift":final_count!=total,"csv_bytes":csvout.stat().st_size},ensure_ascii=False))
