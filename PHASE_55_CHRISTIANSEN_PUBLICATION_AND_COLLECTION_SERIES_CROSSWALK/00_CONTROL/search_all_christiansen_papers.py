from pathlib import Path
import json,unicodedata
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
files=[
root/"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION"/"03_TEXT_EXTRACTION"/"CHRISTIANSEN_1958_FULL_TEXT.txt",
root/"PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK"/"02_TEXT_EXTRACTION"/"PSYCHE_63_64_1956_1957_FULL_TEXT.txt"
]
terms=["Bahr Atibe","Bahr Ataibe","Bahrat","Ataibe","Atibe","Utaybah","135-c","135 c","235-c","235 c","235-b","Cyphoderus assimilis","July 10, 1953"]
rows=[]
for fp in files:
 t=fp.read_text(encoding="utf-8",errors="replace");norm=unicodedata.normalize("NFKD",t).casefold()
 for term in terms:
  key=unicodedata.normalize("NFKD",term).casefold();positions=[];s=0
  while True:
   pos=norm.find(key,s)
   if pos<0:break
   positions.append(pos);s=pos+len(key)
  rows.append({"file":str(fp),"term":term,"count":len(positions),"contexts":[t[max(0,p-220):min(len(t),p+500)] for p in positions[:5]]})
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK\04_CROSSWALKS\PHASE55_ALL_PAPER_TERM_AUDIT.json")
out.write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
for x in rows:
 if x["count"]:print(Path(x["file"]).name,repr(x["term"]),x["count"])
