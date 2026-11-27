import requests, json, time, uuid, hashlib, pathlib, csv
from urllib.parse import urlencode
ROOT=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY")
OUT=ROOT/"01_MCZBASE_PUBLIC_ACCESS"
OUT.mkdir(parents=True,exist_ok=True)
ids=["843621","843622","843623","843624","843625","843626"]
tests=[]
s=requests.Session()
s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; biodiversity-research/1.0)","Accept":"application/json,text/html,*/*"})
# Public fixed-field specimen search endpoint documented by MCZbase API
for cat in ids:
    params={"method":"executeFixedSearch","returnformat":"json","result_id":str(uuid.uuid4()),"collection":"MCZ:Ent","cat_num":cat,"pagesize":"25","recordstartindex":"0","recordendindex":"24"}
    url="https://mczbase.mcz.harvard.edu/specimens/component/search.cfc"
    rec={"catalog_number":cat,"endpoint":url,"params":params}
    try:
        r=s.get(url,params=params,timeout=(10,25))
        rec.update(http_status=r.status_code,final_url=r.url,content_type=r.headers.get("Content-Type"),body_preview=r.text[:2500])
        try:
            data=r.json(); rec["json"]=data
        except Exception: pass
        (OUT/f"MCZBASE_SEARCH_{cat}.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    except Exception as e:
        rec["error"]=repr(e)
        (OUT/f"MCZBASE_SEARCH_{cat}.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
    tests.append({k:v for k,v in rec.items() if k not in ("json","body_preview","params")})
    time.sleep(0.4)
# Test documented direct GUID representations in HTML and RDF JSON-LD
for cat in ids:
    guid=f"MCZ:Ent:{cat}"
    for suffix,accept in [("", "text/html"),("/json-ld","application/ld+json"),("/turtle","text/turtle")]:
        url="https://mczbase.mcz.harvard.edu/guid/"+guid+suffix
        rec={"catalog_number":cat,"representation":suffix or "html","url":url}
        try:
            r=s.get(url,headers={"Accept":accept},timeout=(10,20))
            rec.update(http_status=r.status_code,final_url=r.url,content_type=r.headers.get("Content-Type"),body_preview=r.text[:1800])
            if "json" in (r.headers.get("Content-Type") or "").lower():
                try: rec["json"]=r.json()
                except: pass
        except Exception as e: rec["error"]=repr(e)
        (OUT/f"MCZBASE_GUID_{cat}_{'html' if not suffix else suffix.strip('/').replace('-','_')}.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
        tests.append({k:v for k,v in rec.items() if k not in ("json","body_preview")})
        time.sleep(0.25)
(ROOT/"02_ALTERNATIVE_DATA_ENDPOINTS"/"PHASE46_ENDPOINT_TESTS.json").write_text(json.dumps(tests,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"tested":len(tests),"results":tests},ensure_ascii=False,indent=2)[:14000])
