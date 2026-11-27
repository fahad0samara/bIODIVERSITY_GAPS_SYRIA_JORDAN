import requests,json
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
S=requests.Session(); S.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json"})
targets=["843621","843622","843623","843624","843625","843626"]
auto="https://mczbase.mcz.harvard.edu/specimens/component/search.cfc"
media="https://mczbase.mcz.harvard.edu/media/component/search.cfc"
out=[]
for cat in targets:
 item={"catalog_number":cat}
 try:
  r=S.get(auto,params={"term":cat,"method":"getCatalogedItemAutocompleteMeta"},timeout=(8,20))
  j=r.json() if r.ok else []
  exact=[x for x in j if x.get("value")==f"MCZ:Ent:{cat}"]
  item["autocomplete_status"]=r.status_code
  item["autocomplete_matches"]=j
  if len(exact)==1:
   oid=str(exact[0]["id"]); item["collection_object_id"]=oid
   item["media_queries"]=[]
   for label,extra in [("all_media",{}),("image_only",{"media_type":"image"})]:
    params={"method":"getMedia","collection_object_id":oid,"related_cataloged_item":f"MCZ:Ent:{cat}","media_relationship_type":"ANY cataloged_item","returnformat":"json"}
    params.update(extra)
    rr=S.get(media,params=params,timeout=(8,25))
    try: body=rr.json()
    except: body={"body_preview":rr.text[:1000]}
    q={"query":label,"status":rr.status_code,"url":rr.url,"body":body,"result_count":len(body) if isinstance(body,list) else None}
    item["media_queries"].append(q)
  else:
   item["media_queries"]=[]; item["identity_match_count"]=len(exact)
 except Exception as e: item["error"]=repr(e)
 out.append(item)
 (B/"03_TARGETED_SEARCH_TESTS"/f"mczbase_media_{cat}.json").write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding="utf-8")
summary={"phase":49,"targets":out,"autocomplete_successes":sum(x.get("autocomplete_status")==200 and x.get("collection_object_id") for x in out),"media_queries":sum(len(x.get("media_queries",[])) for x in out),"media_query_successes":sum(q.get("status")==200 for x in out for q in x.get("media_queries",[])),"nonempty_media_results":sum(q.get("result_count",0)>0 for x in out for q in x.get("media_queries",[])),"errors":sum("error" in x for x in out)}
(B/"04_REPORTS"/"PHASE49_TARGETED_MCZBASE_MEDIA_RESULTS.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"autocomplete_successes":summary["autocomplete_successes"],"media_queries":summary["media_queries"],"media_query_successes":summary["media_query_successes"],"nonempty_media_results":summary["nonempty_media_results"],"per_specimen":[{"cat":x["catalog_number"],"id":x.get("collection_object_id"),"queries":[{"q":q["query"],"status":q["status"],"count":q["result_count"]} for q in x.get("media_queries",[])]} for x in out],"errors":summary["errors"]},ensure_ascii=True,indent=2))
