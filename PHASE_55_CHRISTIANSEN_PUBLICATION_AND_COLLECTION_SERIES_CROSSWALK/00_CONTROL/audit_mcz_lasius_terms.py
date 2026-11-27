from pathlib import Path
import json
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\02_TEXT_EXTRACTION\MCZ_BULLETIN_113_1955_FULL_TEXT.txt")
t=p.read_text(encoding="utf-8",errors="replace")
terms=["Syria","Bahr","Atibe","Ataibe","Damascus","Monomorium","135-c","135 c","Wadi Jahhnam","Kammouha","Christiansen"]
rows=[]
for term in terms:
 s=0;ctx=[]
 while True:
  pos=t.casefold().find(term.casefold(),s)
  if pos<0:break
  ctx.append(t[max(0,pos-500):min(len(t),pos+1000)])
  s=pos+len(term)
 rows.append({"term":term,"count":len(ctx),"contexts":ctx[:10]})
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\04_CROSSWALKS\PHASE55_LASIUS_MONOGRAPH_TERM_AUDIT.json")
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for x in rows:print(x["term"],x["count"])
