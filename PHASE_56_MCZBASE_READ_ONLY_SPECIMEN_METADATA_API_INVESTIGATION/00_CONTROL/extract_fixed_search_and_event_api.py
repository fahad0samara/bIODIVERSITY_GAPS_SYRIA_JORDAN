from pathlib import Path
import re,json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE")
out={}
for fn,names in [("specimens__component__search.cfc",["executeFixedSearch","executeBuilderSearch","executeKeywordSearch"]),("localities__component__search.cfc",["getCollectingEvents","getCollectingEvents_queryExecute","getLocalities","getLocalitySummary"])]:
 t=(root/fn).read_text(encoding="utf-8",errors="replace");res=[]
 for name in names:
  m=re.search(r'<cffunction\b(?=[^>]*\bname\s*=\s*["\']'+re.escape(name)+r'["\'])[^>]*>',t,re.I)
  if m:
   end=t.find("</cffunction>",m.end());body=t[m.start():end+13 if end>=0 else m.end()+5000]
   args=re.findall(r'<cfargument\b[^>]*>',body,re.I)
   res.append({"name":name,"tag":m.group(0),"args":args,"body_excerpt":body[:8000]})
 out[fn]=res
js=(root/"specimens__js__search.js").read_text(encoding="utf-8",errors="replace")
jsrows=[]
for term in ["executeFixedSearch","executeBuilderSearch","SpecimenResultsHTML","search.cfc","ajax"]:
 for m in list(re.finditer(term,js,re.I))[:10]:
  jsrows.append({"term":term,"context":js[max(0,m.start()-800):min(len(js),m.start()+1600)]})
out["search_js"]=jsrows
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\01_PUBLIC_SOURCE_CODE\PHASE56_FIXED_SEARCH_EVENT_API.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
for file,vals in out.items():
 if isinstance(vals,list) and vals and isinstance(vals[0],dict) and "name" in vals[0]:
  for v in vals:print(file,v["name"],"args",v["args"])
