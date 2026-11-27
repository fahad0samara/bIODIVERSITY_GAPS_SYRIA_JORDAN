from pathlib import Path
import re
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
files=[root/"01_PUBLIC_SOURCE_CODE"/"specimens__js__search.js",root/"01_PUBLIC_SOURCE_CODE"/"specimens__component__search.cfc",root/"03_RECORD_RESPONSES"/"KEITH_CHRISTIANSON_FORMICIDAE.html"]
terms=["result_id_fixedSearch","executeFixedSearch","result_id","generateUUID","createUUID","uuidv4","result_id="]
out=[]
for fp in files:
 t=fp.read_text(encoding="utf-8",errors="replace")
 for term in terms:
  s=0
  while True:
   pos=t.casefold().find(term.casefold(),s)
   if pos<0:break
   out.append(f"FILE {fp.name} TERM {term} POS {pos}\n"+t[max(0,pos-600):min(len(t),pos+1400)]+"\n"+"="*50)
   s=pos+len(term)
   if len(out)>100:break
  if len(out)>100:break
(root/"01_PUBLIC_SOURCE_CODE"/"PHASE56_RESULT_ID_FLOW_EXCERPTS.txt").write_text("\n".join(out),encoding="utf-8")
print("excerpts",len(out))
