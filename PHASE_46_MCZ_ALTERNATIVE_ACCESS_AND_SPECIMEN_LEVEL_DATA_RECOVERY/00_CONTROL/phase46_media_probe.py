import requests,json,pathlib
p=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY")/"02_ALTERNATIVE_DATA_ENDPOINTS"/"PHASE46_MEDIA_API_PROBE.json"
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/json,*/*"})
tests=[
 {"action":"search","related_to":"MCZ Ent 843621"},
 {"action":"search","relationship":"shows cataloged_item","related_to":"MCZ Ent 843621"},
 {"action":"search","relationship":"shows cataloged_item","related_to":"MCZ:Ent:843621"},
]
out=[]
for q in tests:
 x={"params":q}
 try:
  r=s.get("https://mczbase.mcz.harvard.edu/MediaSearch.cfm",params=q,timeout=(5,8))
  x.update(status=r.status_code,url=r.url,content_type=r.headers.get("Content-Type"),body_preview=r.text[:5000])
 except Exception as e:x["error"]=repr(e)
 out.append(x)
p.write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{k:v for k,v in x.items() if k!="body_preview"} for x in out],ensure_ascii=False,indent=2))
