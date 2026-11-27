import json,csv,re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";AUD=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"
data=json.loads((AUD/"PHASE56_PUBLIC_METHOD_RESULTS.json").read_text(encoding="utf-8"))
rows=[];summary=[]
for rec in data["records"]:
 cat=rec["catalog_number"];method=rec["method"];status=rec.get("status")
 if method=="getLocalityHTML":
  p=OUT/f"MCZ_ENT_{cat}_{method}.html"
  raw=p.read_text(encoding="utf-8",errors="replace") if p.exists() else ""
  soup=BeautifulSoup(raw,"html.parser")
  txt="\n".join(x.strip() for x in soup.get_text("\n").splitlines() if x.strip())
  (OUT/f"MCZ_ENT_{cat}_LOCALITY_FULL_TEXT.txt").write_text(txt,encoding="utf-8")
  for tr in soup.find_all("tr"):
   cells=[c.get_text(" ",strip=True) for c in tr.find_all(["th","td"])]
   cells=[c for c in cells if c]
   if len(cells)>=2:
    rows.append({"catalog_number":cat,"field":cells[0],"value":" | ".join(cells[1:])})
  for line in txt.splitlines():
   if any(k in line.casefold() for k in ["verbatim","latitude","longitude","coordinate","date","collector","field number","locality","georeference","uncertainty","datum","country","state","county","source","remarks","elevation"]):
    rows.append({"catalog_number":cat,"field":"TEXT_LINE","value":line})
 if method=="getMediaCounts":
  p=OUT/f"MCZ_ENT_{cat}_{method}.json"
  try:media=json.loads(p.read_text(encoding="utf-8"))
  except Exception as e:media={"parse_error":repr(e)}
  summary.append({"catalog_number":cat,"method":"getMediaCounts","status":status,"bytes":rec.get("bytes"),"media_counts":media})
 if method=="getSummaryHeaderHTML":
  summary.append({"catalog_number":cat,"method":"getSummaryHeaderHTML","status":status,"bytes":rec.get("bytes"),"summary_text":rec.get("text","")})
with (AUD/"PHASE56_LOCALITY_FIELD_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["catalog_number","field","value"]);w.writeheader();w.writerows(rows)
(AUD/"PHASE56_MEDIA_AND_SUMMARY_AUDIT.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
print("locality field rows",len(rows))
for x in summary:
 print(x["catalog_number"],x["method"],x.get("media_counts",x.get("summary_text","")[:300]))
