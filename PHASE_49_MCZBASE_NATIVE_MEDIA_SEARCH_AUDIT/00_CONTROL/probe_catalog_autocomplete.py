import requests,json,re
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
S=requests.Session()
urls=[
("shared","https://mczbase.mcz.harvard.edu/shared/js/shared-scripts.js?v=20261123214933"),
("media","https://mczbase.mcz.harvard.edu/media/js/media.js?v=20261022180839"),
]
out=[]
for name,url in urls:
 try:
  r=S.get(url,timeout=(8,18)); (B/"02_FORM_SCHEMA"/(name+"_scripts.js")).write_bytes(r.content)
  lines=[]
  for i,line in enumerate(r.text.splitlines(),1):
   if "makeCatalogedItemAutocompleteMeta" in line or "getCatalogedItemAutocomplete" in line or "cataloged_item" in line.lower() and "autocomplete" in line.lower():
    lines.append({"line":i,"text":line[:1000]})
  out.append({"name":name,"status":r.status_code,"bytes":len(r.content),"matches":lines})
 except Exception as e: out.append({"name":name,"error":repr(e)})
(B/"04_REPORTS"/"PHASE49_AUTOCOMPLETE_SCRIPT_PROBE.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2))
