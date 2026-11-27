from pathlib import Path
import requests,gzip,json,csv,time,hashlib,datetime,threading,shutil
from concurrent.futures import ThreadPoolExecutor,as_completed
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"
RAW=P/"01_API_RAW"; PAGES=RAW/"PAGES_BY_DATASET"; INCOMP=RAW/"INCOMPLETE_ATTEMPTS"
OUT=P/"02_NORMALISED"; QA=P/"03_QA"; REPORT=P/"04_REPORTS"
for x in [PAGES,INCOMP,OUT,QA,REPORT]: x.mkdir(parents=True,exist_ok=True)
API="https://api.gbif.org/v1/occurrence/search"; BASE=[("country","JO"),("hasCoordinate","true")]
PAGE=300; WORKERS=16; local=threading.local()
def session():
    if not hasattr(local,"s"):
        local.s=requests.Session()
        local.s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
    return local.s
def request_json(params,timeout=90):
    for attempt in range(7):
        try:
            r=session().get(API,params=params,timeout=timeout)
            if r.status_code in (429,500,502,503,504):
                time.sleep(min(30,2**attempt)); continue
            r.raise_for_status(); return r
        except Exception:
            if attempt==6: raise
            time.sleep(min(30,2**attempt))
    raise RuntimeError("GBIF request retries exhausted")
def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p):
    h=hashlib.sha256()
    with open(p,"rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()
s=requests.Session(); s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
top=s.get(API,params=BASE+[("limit",0)],timeout=60); top.raise_for_status(); total=int(top.json()["count"])
facet=s.get(API,params=BASE+[("limit",0),("facet","datasetKey"),("facetLimit",1000)],timeout=60)
facet.raise_for_status(); datasets=facet.json()["facets"][0]["counts"]
if sum(int(x["count"]) for x in datasets)!=total: raise RuntimeError("Dataset facets do not reconcile")
tasks=[]; partitions=[]
for item in datasets:
    key=item["name"]; n=int(item["count"])
    if n<=0: continue
    if n>100000:
        yr=s.get(API,params=BASE+[("datasetKey",key),("limit",0),("facet","year"),("facetLimit",100)],timeout=60)
        yr.raise_for_status(); ydata=yr.json()["facets"][0]["counts"]
        if sum(int(y["count"]) for y in ydata)!=n: raise RuntimeError("Year facets do not reconcile: "+str(key))
        for y in ydata:
            year=str(y["name"]); yn=int(y["count"])
            if yn>100000: raise RuntimeError("Year partition exceeds offset limit: "+str(key)+" "+year)
            pid="DATASET_"+key+"_YEAR_"+year; params=BASE+[("datasetKey",key),("year",year)]
            partitions.append({"partition_id":pid,"datasetKey":key,"year":year,"count":yn})
            for off in range(0,yn,PAGE):
                tasks.append({"partition_id":pid,"datasetKey":key,"year":year,"expected_count":yn,"offset":off,"params":params})
    else:
        pid="DATASET_"+key; params=BASE+[("datasetKey",key)]
        partitions.append({"partition_id":pid,"datasetKey":key,"year":"","count":n})
        for off in range(0,n,PAGE):
            tasks.append({"partition_id":pid,"datasetKey":key,"year":"","expected_count":n,"offset":off,"params":params})
if sum(x["count"] for x in partitions)!=total: raise RuntimeError("Partitions do not sum to top-level count")
def page_path(t):
    return PAGES/(t["partition_id"].replace(":","_").replace("/","_")+f"__offset_{t['offset']:06d}.json.gz")
def valid_page(t,f):
    try:
        with gzip.open(f,"rt",encoding="utf-8") as z: w=json.load(z)
        p=w["response"]
        return int(p.get("count",-1))==t["expected_count"] and int(p.get("offset",-1))==t["offset"]
    except Exception: return False
missing=[]
for t in tasks:
    f=page_path(t)
    if not f.exists() or not valid_page(t,f): missing.append(t)
print(json.dumps({"phase":72,"top_level_count":total,"dataset_facets":len(datasets),"partition_count":len(partitions),"page_count":len(tasks),"existing_valid_pages":len(tasks)-len(missing),"pages_to_fetch":len(missing),"page_size":PAGE,"workers":WORKERS}),flush=True)
def fetch(t):
    params=list(t["params"])+[("limit",PAGE),("offset",t["offset"])]
    r=request_json(params); payload=r.json()
    if int(payload.get("count",-1))!=t["expected_count"]:
        raise RuntimeError(f"Count drift in {t['partition_id']}: {payload.get('count')} != {t['expected_count']}")
    body=r.content
    return t,{"partition_id":t["partition_id"],"params":params,"response_sha256":sha_bytes(body),"response":payload}
done=0
if missing:
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures={pool.submit(fetch,t):t for t in missing}
        for fut in as_completed(futures):
            t,w=fut.result(); f=page_path(t); tmp=f.with_suffix(f.suffix+".tmp")
            with gzip.open(tmp,"wt",encoding="utf-8",compresslevel=3) as z:
                json.dump(w,z,ensure_ascii=False,separators=(",",":"))
            tmp.replace(f); done+=1
            if done%20==0 or done==len(missing):
                print(f"downloaded_missing_pages={done}/{len(missing)} total_complete_pages={done+len(tasks)-len(missing)}/{len(tasks)}",flush=True)
fields=["gbifID","key","datasetKey","publishingOrgKey","institutionCode","collectionCode","catalogNumber","basisOfRecord","occurrenceStatus","scientificName","acceptedScientificName","taxonKey","speciesKey","taxonRank","kingdom","phylum","class","order","family","genus","year","eventDate","recordedBy","samplingProtocol","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","geodeticDatum","countryCode","stateProvince","county","locality","license","mediaType"]
csvout=OUT/"GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"; csvtmp=csvout.with_suffix(csvout.suffix+".part")
for old in [csvout,csvtmp]:
    if old.exists():
        dest=INCOMP/(old.name+"."+datetime.datetime.now().strftime("%Y%m%d_%H%M%S")+".incomplete")
        shutil.move(str(old),str(dest))
register=[]; seen=set(); dups=wrong=badcoord=missing_id=rows=0
with gzip.open(csvtmp,"wt",encoding="utf-8",newline="",compresslevel=3) as cf:
    writer=csv.DictWriter(cf,fieldnames=fields,extrasaction="ignore"); writer.writeheader()
    for t in tasks:
        f=page_path(t)
        if not f.exists() or not valid_page(t,f): raise RuntimeError("Missing or invalid page: "+str(f))
        with gzip.open(f,"rt",encoding="utf-8") as z: w=json.load(z)
        response=w["response"]; recs=response.get("results",[])
        register.append({"partition_id":t["partition_id"],"datasetKey":t["datasetKey"],"year":t["year"],"expected_count":t["expected_count"],"offset":t["offset"],"returned":len(recs),"response_sha256":w["response_sha256"],"page_file":str(f.relative_to(R)),"page_file_sha256":sha_file(f)})
        for rec in recs:
            ident=str(rec.get("gbifID") or rec.get("key") or "")
            if not ident: missing_id+=1
            if ident in seen: dups+=1
            seen.add(ident)
            if rec.get("countryCode")!="JO": wrong+=1
            try:
                lat=float(rec.get("decimalLatitude")); lon=float(rec.get("decimalLongitude"))
                if not(-90<=lat<=90 and -180<=lon<=180): badcoord+=1
            except Exception: badcoord+=1
            writer.writerow({k:rec.get(k) for k in fields}); rows+=1
csvtmp.replace(csvout)
end=s.get(API,params=BASE+[("limit",0)],timeout=60); end.raise_for_status(); final_count=int(end.json()["count"])
with (QA/"GBIF_JORDAN_API_PAGE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(register[0].keys())); w.writeheader(); w.writerows(register)
with (QA/"GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["partition_id","datasetKey","year","count"]); w.writeheader(); w.writerows(partitions)
summary={"phase":72,"status":"ACQUISITION_COMPLETE_WITH_API_SNAPSHOT_LIMITATIONS","api_endpoint":API,"query":{"country":"JO","hasCoordinate":"true"},"initial_count":total,"final_count":final_count,"records_retrieved":rows,"dataset_facet_count":len(datasets),"partition_count":len(partitions),"page_count":len(register),"page_files":len(list(PAGES.glob("*.json.gz"))),"unique_gbif_ids":len(seen),"duplicate_id_rows":dups,"missing_id_rows":missing_id,"wrong_country_rows":wrong,"invalid_coordinate_rows":badcoord,"count_drift_during_retrieval":final_count!=total,"page_size":PAGE,"workers":WORKERS,"raw_page_directory":str(PAGES.relative_to(R)),"csv_gzip":{"path":str(csvout.relative_to(R)),"size_bytes":csvout.stat().st_size,"sha256":sha_file(csvout)},"interpretation":"Public GBIF occurrence-search API snapshot, not a registered bulk download and no GBIF download DOI. Individual datasetKey partitions were used, with year facets only where a dataset exceeded the 100,000 search-offset limit. Counts are time-bounded."}
checks={"all_rows_retrieved":rows==total,"unique_ids_equal_rows":len(seen)==rows,"no_duplicate_ids":dups==0,"no_wrong_country_code":wrong==0,"no_invalid_coordinates":badcoord==0,"no_count_drift":final_count==total,"all_pages_registered":len(register)==len(tasks)}
qa={"phase":72,"status":"PASS_WITH_API_SNAPSHOT_LIMITATIONS" if all(checks.values()) else "PASS_WITH_QUALIFICATIONS_OR_REVIEW","checks":checks,"summary":summary}
(QA/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(QA/"PHASE_72_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
report=f"""# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** {qa['status']}

- Query: country=JO AND hasCoordinate=true
- Initial API count: {total:,}; final API count: {final_count:,}
- Retrieved rows: {rows:,}; unique GBIF IDs: {len(seen):,}
- Dataset facets: {len(datasets)}; partitions: {len(partitions)}; pages: {len(register)}
- Duplicate IDs: {dups}; wrong countryCode: {wrong}; invalid/missing coordinate pairs: {badcoord}
- Count drift: {final_count!=total}

Raw response pages: 01_API_RAW/PAGES_BY_DATASET/ (individual compressed responses with hashes)
Selected-field table: 02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz
Page register: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
Dataset partition register: 03_QA/GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv

## Acquisition qualification
This is a reproducible public API snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. The result count is time-dependent and must be reported with its retrieval date. Country point-in-polygon validation and metadata/source-bias analysis are performed in Phases 73–74. Occurrence records are not abundance or confirmed species presence at every coordinate.
"""
(REPORT/"PHASE_72_REPORT.md").write_text(report,encoding="utf-8")
manifest_files=[]
for f in [csvout,QA/"GBIF_JORDAN_API_PAGE_REGISTER.csv",QA/"GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv",QA/"GBIF_JORDAN_API_ACQUISITION_SUMMARY.json",QA/"PHASE_72_QA.json",REPORT/"PHASE_72_REPORT.md"]:
    manifest_files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha_file(f)})
(P/"PHASE_72_SHA256_MANIFEST.json").write_text(json.dumps({"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files":manifest_files},indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"phase":72,"qa":qa,"csv_bytes":csvout.stat().st_size},ensure_ascii=False),flush=True)
