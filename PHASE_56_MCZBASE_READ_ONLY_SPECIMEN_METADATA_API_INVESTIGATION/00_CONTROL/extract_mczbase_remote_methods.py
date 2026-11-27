from pathlib import Path
import re,json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")
files=["specimens__component__search.cfc","specimens__component__public.cfc","specimens__component__metadata.cfc","specimens__component__functions.cfc","guid__handler.cfm","specimens__Specimen.cfm"]
rows=[]
for fn in files:
 p=root/fn
 if not p.exists():continue
 t=p.read_text(encoding="utf-8",errors="replace")
 if fn.endswith(".cfc"):
  for m in re.finditer(r'<cffunction\b[^>]*>',t,re.I):
   tag=m.group(0)
   name=re.search(r'name\s*=\s*["\']([^"\']+)',tag,re.I)
   access=re.search(r'access\s*=\s*["\']([^"\']+)',tag,re.I)
   if access and access.group(1).lower()=="remote":
    start=m.start();end=t.find("</cffunction>",m.end())
    body=t[start:min(len(t),end+13 if end>=0 else m.end()+3000)]
    if re.search(r'cataloged_item|cataloged item|collecting_event|locality|collector|guid',body,re.I):
     rows.append({"file":fn,"name":name.group(1) if name else "","tag":tag,"start_line":t[:start].count("\n")+1,"body_excerpt":body[:5000]})
 else:
  if fn=="guid__handler.cfm": rows.append({"file":fn,"body_excerpt":t[:10000]})
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE\PHASE56_REMOTE_METHOD_INDEX.json")
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for x in rows:print(x["file"],x.get("name"),"line",x.get("start_line"))
