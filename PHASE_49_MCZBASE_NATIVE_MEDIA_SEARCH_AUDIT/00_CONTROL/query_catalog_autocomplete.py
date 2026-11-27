import requests,json
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
url="https://mczbase.mcz.harvard.edu/specimens/component/search.cfc"
out=[]
for term in ["843621","MCZ:Ent:843621"]:
 try:
  r=requests.get(url,params={"term":term,"method":"getCatalogedItemAutocompleteMeta"},headers={"User-Agent":"Mozilla/5.0"},timeout=(8,18))
  item={"term":term,"status":r.status_code,"url":r.url,"content_type":r.headers.get("content-type")}
  try: item["json"]=r.json()
  except: item["body_preview"]=r.text[:2000]
  out.append(item)
 except Exception as e: out.append({"term":term,"error":repr(e)})
(B/"04_REPORTS"/"PHASE49_CATALOG_AUTOCOMPLETE_RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2))
