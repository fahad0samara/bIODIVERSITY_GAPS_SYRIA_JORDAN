import requests,json,hashlib,csv
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_48_GBIF_HOSTED_PORTAL_AND_MEDIA_CROSSCHECK")
for d in ["01_PORTAL_ACCESS","02_GBIF_OCCURRENCE_SEARCH","03_MEDIA_FILTER_CROSSCHECK","04_REPORTS"]:
    (B/d).mkdir(parents=True,exist_ok=True)
S=requests.Session(); S.headers.update({"User-Agent":"YarmoukSyriaJordan-BiodiversityResearch/1.0"})
dataset="4bfac3ea-8763-4f4b-a71a-76a6f5f243d3"
targets=["843621","843622","843623","843624","843625","843626"]
out={"phase":48,"datasetKey":dataset,"targets":targets,"portal":[],"queries":[],"errors":[]}
# Current GBIF-hosted iDigBio portal: page reachability only, no browser scraping.
for cat in targets[:1]:
    url=f"https://idigbio.gbif.us/occurrence/search?datasetKey={dataset}&catalogNumber={cat}"
    try:
        r=S.get(url,timeout=(15,35))
        out["portal"].append({"url":url,"status":r.status_code,"final_url":r.url,"content_type":r.headers.get("content-type"),"title_present":"iDigBio" in r.text or "GBIF" in r.text,"body_length":len(r.content)})
    except Exception as e: out["errors"].append({"stage":"portal","error":repr(e)})
# GBIF official API: unrestricted and image-type filtered searches for each exact catalogue number.
base="https://api.gbif.org/v1/occurrence/search"
for cat in targets:
    for label,extra in [
        ("all_media_types",{}),
        ("still_image",{"mediaType":"StillImage"}),
        ("moving_image",{"mediaType":"MovingImage"}),
        ("sound",{"mediaType":"Sound"}),
    ]:
        params={"datasetKey":dataset,"catalogNumber":cat,"limit":100}
        params.update(extra)
        try:
            r=S.get(base,params=params,timeout=(12,35))
            item={"catalog_number":cat,"query":label,"status":r.status_code,"url":r.url}
            try:
                j=r.json()
                item["count"]=j.get("count")
                item["results"]=[]
                for z in j.get("results",[]):
                    item["results"].append({"key":z.get("key"),"catalogNumber":z.get("catalogNumber"),"scientificName":z.get("scientificName"),"media":z.get("media",[]),"references":z.get("references"),"datasetKey":z.get("datasetKey")})
            except Exception: item["body_preview"]=r.text[:800]
            out["queries"].append(item)
            fn=f"{cat}_{label}.json"
            (B/("02_GBIF_OCCURRENCE_SEARCH" if label=="all_media_types" else "03_MEDIA_FILTER_CROSSCHECK")/fn).write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf-8")
        except Exception as e: out["errors"].append({"stage":"gbif_query","catalog_number":cat,"query":label,"error":repr(e)})
out["successful_queries"]=sum(x["status"]==200 for x in out["queries"])
out["total_queries"]=len(out["queries"])
out["any_media_results"]=sum((x.get("count") or 0)>0 for x in out["queries"] if x["query"]!="all_media_types")
out["all_media_results_total"]=sum(x.get("count",0) or 0 for x in out["queries"] if x["query"]=="all_media_types")
(B/"04_REPORTS"/"PHASE48_RAW_RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"portal":out["portal"],"queries":out["total_queries"],"successful":out["successful_queries"],"all_type_occurrence_results":out["all_media_results_total"],"media_filtered_nonzero":out["any_media_results"],"errors":out["errors"][:5]},ensure_ascii=False,indent=2))
