import requests,json,os,hashlib,csv,time
from urllib.parse import quote
from pathlib import Path

BASE=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY")
for d in ["01_IDIGBIO_API_METADATA","02_RECORD_SEARCH","03_MEDIA_SEARCH","04_MEDIA_ASSETS","05_REPORTS"]:
    (BASE/d).mkdir(parents=True,exist_ok=True)
S=requests.Session()
S.headers.update({"User-Agent":"BiodiversityResearch/1.0 (targeted museum metadata verification)"})
targets=["843621","843622","843623","843624","843625","843626"]
recordset="271a9ce9-c6d3-4b63-a722-cb0adc48863f"
base="https://search.idigbio.org/v2"
results={"phase":47,"api_base":base,"targets":targets,"recordset":recordset,"metadata":{},"record_searches":[],"media_searches":[],"media_downloads":[],"errors":[]}
def get_json(url,params=None):
    r=S.get(url,params=params,timeout=(12,35))
    out={"status":r.status_code,"url":r.url,"content_type":r.headers.get("content-type","")}
    try: out["json"]=r.json()
    except Exception: out["body_preview"]=r.text[:1200]
    return out
# Field metadata is used to ground the query field names.
for typ in ["records","mediarecords"]:
    try:
        x=get_json(f"{base}/meta/fields/{typ}")
        results["metadata"][typ]={"status":x["status"],"url":x["url"],"json":x.get("json"),"body_preview":x.get("body_preview")}
        (BASE/"01_IDIGBIO_API_METADATA"/f"{typ}_fields.json").write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding="utf-8")
    except Exception as e: results["errors"].append({"stage":"metadata_"+typ,"error":repr(e)})
# Search specimen and media by multiple exact-ish query paths.
for cat in targets:
    rq_candidates=[
        {"catalognumber":cat,"recordset":recordset},
        {"catalognumber":cat},
        {"coreid":f"MCZ:Ent:{cat}"},
    ]
    for qi,rq in enumerate(rq_candidates,1):
        try:
            x=get_json(f"{base}/search/records/",{"rq":json.dumps(rq,separators=(",",":")),"limit":25})
            item={"catalog_number":cat,"query_index":qi,"rq":rq,"status":x["status"],"url":x["url"],"json":x.get("json"),"body_preview":x.get("body_preview")}
            results["record_searches"].append(item)
            (BASE/"02_RECORD_SEARCH"/f"record_{cat}_q{qi}.json").write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf-8")
        except Exception as e: results["errors"].append({"stage":"record_search","catalog_number":cat,"query":rq,"error":repr(e)})
    # Media endpoint accepts either rq (linked specimen fields) or mq (media fields).
    media_queries=[
        ("rq",{"catalognumber":cat,"recordset":recordset}),
        ("rq",{"catalognumber":cat}),
        ("mq",{"coreid":f"MCZ:Ent:{cat}"}),
        ("mq",{"ac:associatedSpecimenReference":f"http://mczbase.mcz.harvard.edu/guid/MCZ:Ent:{cat}"}),
    ]
    for qi,(key,q) in enumerate(media_queries,1):
        try:
            x=get_json(f"{base}/search/media/",{key:json.dumps(q,separators=(",",":")),"limit":50})
            item={"catalog_number":cat,"query_index":qi,"query_type":key,"query":q,"status":x["status"],"url":x["url"],"json":x.get("json"),"body_preview":x.get("body_preview")}
            results["media_searches"].append(item)
            (BASE/"03_MEDIA_SEARCH"/f"media_{cat}_q{qi}.json").write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf-8")
        except Exception as e: results["errors"].append({"stage":"media_search","catalog_number":cat,"query":q,"error":repr(e)})
# Deduplicate and download returned access URIs only when they are clearly linked to target GUID.
seen=set()
for item in results["media_searches"]:
    data=item.get("json") or {}
    for rec in data.get("items",[]):
        rd=rec.get("data",{})
        core=rd.get("coreid") or rd.get("ac:associatedSpecimenReference","")
        cat=item["catalog_number"]
        if f"MCZ:Ent:{cat}" not in str(core): continue
        uri=rd.get("ac:accessURI") or rd.get("accessuri")
        if not uri or uri in seen: continue
        seen.add(uri)
        entry={"catalog_number":cat,"uri":uri,"title":rd.get("dcterms:title"),"rights":rd.get("dcterms:rights") or rd.get("dc:rights"),"status":None}
        try:
            rr=S.get(uri,timeout=(15,45),stream=True)
            entry["status"]=rr.status_code
            entry["content_type"]=rr.headers.get("content-type")
            if rr.ok and "image" in (rr.headers.get("content-type") or ""):
                fn=f"MCZ_{cat}_{len(results['media_downloads'])+1}.jpg"
                out=BASE/"04_MEDIA_ASSETS"/fn
                total=0
                with out.open("wb") as f:
                    for chunk in rr.iter_content(1024*128):
                        if chunk:
                            total+=len(chunk)
                            if total>30_000_000: raise RuntimeError("image exceeds 30MB cap")
                            f.write(chunk)
                entry["file"]=str(out.relative_to(BASE))
                entry["bytes"]=total
                entry["sha256"]=hashlib.sha256(out.read_bytes()).hexdigest()
            else: entry["body_preview"]=rr.text[:500] if "text" in (rr.headers.get("content-type") or "") else ""
        except Exception as e: entry["error"]=repr(e)
        results["media_downloads"].append(entry)
results["unique_media_uris_linked_to_targets"]=len(seen)
results["record_search_successes"]=sum(1 for x in results["record_searches"] if x["status"]==200)
results["media_search_successes"]=sum(1 for x in results["media_searches"] if x["status"]==200)
results["media_results_count"]=sum(len((x.get("json") or {}).get("items",[])) for x in results["media_searches"])
(BASE/"05_REPORTS"/"PHASE47_API_RESULTS.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"record_searches":len(results["record_searches"]),"record_200":results["record_search_successes"],"media_searches":len(results["media_searches"]),"media_200":results["media_search_successes"],"media_items_raw":results["media_results_count"],"unique_target_media_uris":len(seen),"downloads":results["media_downloads"],"errors":results["errors"][:10]},ensure_ascii=False,indent=2))
