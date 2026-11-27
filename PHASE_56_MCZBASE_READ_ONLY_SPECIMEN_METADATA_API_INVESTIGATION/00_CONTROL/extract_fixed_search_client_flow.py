from pathlib import Path
import json
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
files=[root/"03_RECORD_RESPONSES"/"KEITH_CHRISTIANSON_FORMICIDAE.html",root/"03_RECORD_RESPONSES"/"KENNETH_CHRISTIANSEN_FORMICIDAE.html",root/"01_PUBLIC_SOURCE_CODE"/"specimens__js__search.js",root/"01_PUBLIC_SOURCE_CODE"/"specimens__component__search.cfc"]
terms=["result_id_fixedSearch","executeFixedSearch","result_id","createUUID","uuid","setupSpecimenSearch","fixedSearchForm"]
out=[]
for fp in files:
 if not fp.exists():continue
 t=fp.read_text(encoding="utf-8",errors="replace")
 for term in terms:
  s=0;count=0
  while True:
   pos=t.casefold().find(term.casefold(),s)
   if pos<0:break
   out.append({"file":fp.name,"term":term,"position":pos,"context":t[max(0,pos-800):min(len(t),pos+1600)]})
   s=pos+len(term);count+=1
   if count>=8:break
(root/"01_PUBLIC_SOURCE_CODE"/"PHASE56_FIXED_SEARCH_CLIENT_FLOW.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print("matches",len(out))
