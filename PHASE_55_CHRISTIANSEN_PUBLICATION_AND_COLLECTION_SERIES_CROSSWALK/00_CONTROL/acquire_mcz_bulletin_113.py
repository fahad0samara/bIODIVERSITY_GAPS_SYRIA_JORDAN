import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
url="https://archive.org/download/bulletinofmuseum113harv/bulletinofmuseum113harv.pdf"
rec={"url":url}
try:
 r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=(20,120));rec.update(status=r.status_code,bytes=len(r.content),content_type=r.headers.get("content-type"),final_url=r.url,sha256=hashlib.sha256(r.content).hexdigest())
 if r.status_code==200 and r.content[:4]==b"%PDF":
  p=ROOT/"01_PRIMARY_PUBLICATIONS"/"MCZ_BULLETIN_113_1955_FULL_VOLUME.pdf";p.write_bytes(r.content);rec["saved_file"]=str(p.relative_to(ROOT))
  import fitz
  doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(pg.get_text("text") for pg in doc);rec["pages"]=len(doc)
  tp=ROOT/"02_TEXT_EXTRACTION"/"MCZ_BULLETIN_113_1955_FULL_TEXT.txt";tp.write_text(text,encoding="utf-8");rec["text_file"]=str(tp.relative_to(ROOT))
  hits={}
  for term in ["Wadi Jahnam","Wadi Jahhnam","Kammouha","Kammouha Plain","Berouk Cedars","K. Christiansen","Christiansen leg.","MCZ"]:
   hits[term]=text.casefold().count(term.casefold())
  rec["term_counts"]=hits
  for term in ["Wadi Jahnam","Wadi Jahhnam"]:
   pos=text.casefold().find(term.casefold())
   if pos>=0:rec["locality_context"]=text[max(0,pos-3000):min(len(text),pos+4000)]
  print("PDF",r.status_code,len(r.content),"pages",len(doc),"hits",hits)
 else:print("NOT_PDF",r.status_code,len(r.content),r.headers.get("content-type"))
except Exception as e:rec["error"]=repr(e);print("ERROR",repr(e))
(ROOT/"00_CONTROL"/"PHASE55_MCZ_BULLETIN113_ACQUISITION.json").write_text(json.dumps(rec,ensure_ascii=False,indent=2),encoding="utf-8")
