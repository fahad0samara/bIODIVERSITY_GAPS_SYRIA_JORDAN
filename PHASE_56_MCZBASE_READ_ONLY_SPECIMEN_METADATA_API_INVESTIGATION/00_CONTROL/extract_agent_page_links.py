from pathlib import Path
from bs4 import BeautifulSoup
import json,re
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
p=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"AGENT_PAGE.html"
s=BeautifulSoup(p.read_text(encoding="utf-8",errors="replace"),"html.parser")
rows=[]
for a in s.find_all("a",href=True):
 h=a["href"]
 if "Specimens.cfm" in h or "family" in h.lower() or "Formicidae" in a.get_text(" ",strip=True):
  rows.append({"text":a.get_text(" ",strip=True),"href":h})
out=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_AGENT_PAGE_SPECIMEN_LINKS.json"
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for x in rows:print(x["text"],x["href"])
