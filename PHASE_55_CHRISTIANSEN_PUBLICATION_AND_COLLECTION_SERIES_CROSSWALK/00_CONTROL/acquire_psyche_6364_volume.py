import requests,hashlib,json,unicodedata
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
url="https://archive.org/download/psyche636419561957camb/psyche636419561957camb.pdf"
r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=(20,120))
rec={"url":url,"status":r.status_code,"bytes":len(r.content),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(r.content).hexdigest()}
if r.status_code==200 and r.content[:4]==b"%PDF":
 p=ROOT/"01_PRIMARY_PUBLICATIONS"/"PSYCHE_63_64_1956_1957_FULL_VOLUME.pdf";p.write_bytes(r.content);rec["saved_file"]=str(p.relative_to(ROOT))
 import fitz
 doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(pg.get_text("text") for pg in doc);rec["pages"]=len(doc)
 tp=ROOT/"02_TEXT_EXTRACTION"/"PSYCHE_63_64_1956_1957_FULL_TEXT.txt";tp.write_text(text,encoding="utf-8");rec["text_file"]=str(tp.relative_to(ROOT))
 terms=["Bahr Ataibe","Bahrat","Ataibe","Utaybah","Damascus","Dimashk","Latakia","Wadi Jahnam","1952","1953","Christiansen"]
 norm=unicodedata.normalize("NFKD",text).casefold();hits=[]
 for term in terms:
  key=unicodedata.normalize("NFKD",term).casefold();positions=[];start=0
  while True:
   pos=norm.find(key,start)
   if pos<0:break
   positions.append(pos);start=pos+len(key)
  hits.append({"term":term,"count":len(positions),"contexts":[text[max(0,pos-300):min(len(text),pos+700)] for pos in positions[:8]]})
 rec["term_hits"]=hits
else:rec["note"]="No PDF body retrieved"
(ROOT/"00_CONTROL"/"PHASE55_PSYche_VOLUME_ACQUISITION.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":rec["status"],"bytes":rec["bytes"],"pages":rec.get("pages"),"saved":rec.get("saved_file"),"term_counts":{x["term"]:x["count"] for x in rec.get("term_hits",[])}},ensure_ascii=False,indent=2))
