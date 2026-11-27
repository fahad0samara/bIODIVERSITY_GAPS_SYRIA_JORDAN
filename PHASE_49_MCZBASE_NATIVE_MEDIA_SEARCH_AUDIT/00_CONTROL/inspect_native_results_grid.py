import re,json
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
p=B/"03_TARGETED_SEARCH_TESTS"/"relation_843621_with_id.html"
lines=p.read_text(encoding="utf-8",errors="replace").splitlines()
out=[]
for i,line in enumerate(lines):
 if any(k in line.lower() for k in ["searchresultsgrid","getmedia","search.cfc","method:","method =","searching...","mediaresults"]):
  out.append({"line":i+1,"context":"\n".join(lines[max(0,i-3):min(len(lines),i+5)])[:3500]})
(B/"04_REPORTS"/"PHASE49_GRID_JS_CLUES.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out[:30],ensure_ascii=True,indent=2)[:18000])
