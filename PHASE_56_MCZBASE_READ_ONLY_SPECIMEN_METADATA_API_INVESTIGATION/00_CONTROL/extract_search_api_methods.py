from pathlib import Path
import re,json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")
spec=root/"specimens__component__search.cfc"
agents=root/"agents__component__search.cfc"
local=root/"localities__component__search.cfc"
out={}
for p in [spec,agents,local]:
 t=p.read_text(encoding="utf-8",errors="replace");names=[]
 for m in re.finditer(r'<cffunction\b[^>]*>',t,re.I):
  tag=m.group(0);nm=re.search(r'name\s*=\s*["\']([^"\']+)',tag,re.I);ac=re.search(r'access\s*=\s*["\']([^"\']+)',tag,re.I)
  if ac and ac.group(1).lower()=="remote":
   name=nm.group(1) if nm else ""
   args=re.findall(r'<cfargument\b[^>]*>',t[m.start():min(len(t),t.find("</cffunction>",m.end())+13)])
   names.append({"name":name,"tag":tag,"args":args})
 out[p.name]=names
js=root/"specimens__js__search.js"
jt=js.read_text(encoding="utf-8",errors="replace")
matches=[]
for pat in ["search.cfc","getSpecimens","getSpecimen","getSpecimenSearch","getResults","ajax","dataAdapter","url:"]:
 for m in re.finditer(re.escape(pat),jt,re.I):
  matches.append({"term":pat,"context":jt[max(0,m.start()-500):min(len(jt),m.start()+1200)]})
out["specimens_search_js"]=matches[:80]
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE\PHASE56_SEARCH_API_METHODS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
for key,vals in out.items():
 if isinstance(vals,list) and vals and isinstance(vals[0],dict) and "name" in vals[0]:print(key,[x["name"] for x in vals])
