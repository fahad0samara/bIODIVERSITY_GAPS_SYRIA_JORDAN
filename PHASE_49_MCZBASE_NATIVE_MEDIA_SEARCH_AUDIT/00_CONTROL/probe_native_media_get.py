import requests,json
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
S=requests.Session(); S.headers.update({"User-Agent":"Mozilla/5.0"})
tests=[
("keyword_get","https://mczbase.mcz.harvard.edu/MediaSearch.cfm",{"action":"search","srchType":"key","keyword":"843621","kwType":"phrase"}),
("native_find_media","https://mczbase.mcz.harvard.edu/media/findMedia.cfm",None),
("keyword_guid_get","https://mczbase.mcz.harvard.edu/MediaSearch.cfm",{"action":"search","srchType":"key","keyword":"MCZ:Ent:843621","kwType":"phrase"})
]
out=[]
for name,url,params in tests:
 try:
  r=S.get(url,params=params,timeout=(8,12))
  p=B/"03_TARGETED_SEARCH_TESTS"/(name+".html")
  p.parent.mkdir(exist_ok=True)
  p.write_bytes(r.content)
  out.append({"name":name,"status":r.status_code,"url":r.url,"bytes":len(r.content),"content_type":r.headers.get("content-type"),"saved":str(p.relative_to(B)),"text_preview":" ".join(r.text.split())[:1200]})
 except Exception as e: out.append({"name":name,"error":repr(e)})
(B/"04_REPORTS").mkdir(exist_ok=True)
(B/"04_REPORTS"/"PHASE49_NATIVE_MEDIA_GET_PROBES.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=False,indent=2))
