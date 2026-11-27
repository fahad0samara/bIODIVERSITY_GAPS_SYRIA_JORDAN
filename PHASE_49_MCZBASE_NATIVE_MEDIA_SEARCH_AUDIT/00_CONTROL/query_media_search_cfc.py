import requests,json
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
url="https://mczbase.mcz.harvard.edu/media/component/search.cfc"
params={"method":"getMedia","collection_object_id":"5930562","related_cataloged_item":"MCZ:Ent:843621","media_relationship_type":"ANY cataloged_item","media_type":"image","returnformat":"json"}
try:
 r=requests.get(url,params=params,headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"},timeout=(8,30))
 out={"status":r.status_code,"url":r.url,"content_type":r.headers.get("content-type"),"bytes":len(r.content)}
 try: out["json"]=r.json()
 except: out["body_preview"]=r.text[:4000]
except Exception as e: out={"error":repr(e)}
(B/"04_REPORTS"/"PHASE49_MEDIA_SEARCH_CFC_RESULT.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2)[:10000])
