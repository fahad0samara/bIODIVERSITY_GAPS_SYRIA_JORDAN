from pathlib import Path
import json
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\02_TEXT_EXTRACTION\MCZ_BULLETIN_113_1955_FULL_TEXT.txt")
t=p.read_text(encoding="utf-8",errors="replace")
terms=["Wadi Jahhnam","Wadi Jahnam","K. Christiansen leg.","K. Christiansen"]
rows=[]
for term in terms:
 s=0
 while True:
  pos=t.casefold().find(term.casefold(),s)
  if pos<0:break
  rows.append({"term":term,"position":pos,"context":t[max(0,pos-1800):min(len(t),pos+1800)]})
  s=pos+len(term)
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\04_CROSSWALKS\PHASE55_MCZ_ANT_LEVANT_COLLECTION_CONTEXTS.json")
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print("records",len(rows))
