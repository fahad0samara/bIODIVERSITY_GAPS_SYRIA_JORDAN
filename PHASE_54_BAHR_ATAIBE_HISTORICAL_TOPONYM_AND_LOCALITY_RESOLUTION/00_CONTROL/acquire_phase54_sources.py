import requests,json,hashlib,re,unicodedata,math
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION")
PDF=ROOT/"01_PRIMARY_SOURCE_PDFS"; WEB=ROOT/"02_GAZETTEER_RECORDS"; TXT=ROOT/"03_TEXT_EXTRACTION"
sources=[
("KMENT_JINDRA_2005","https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf",["Bahr Ataibe","Bahrat-el","Coranus aegyptius","Christiansen","7.-10.iv.1952"]),
("HOBERLANDT_1983","https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf",["Bahr Ataibe","235 c","Patapius spinosus","Christiansen","7.-10. 4. 1953"]),
("BURTON_DRAKE_1872","https://tile.loc.gov/storage-services/service/gdc/gdclccn/05/00/35/18/v1/05003518v1.pdf",["Atêbe","Utaybah","Bahrat el","northern-most basin"]),
("STUBEL_GUTHE_1889","https://www.e-rara.ch/download/pdf/30847328.pdf",["bahrat el-âtebe","Porter","periodischen Seen","Verdunstung","provisorische"]),
("CHRISTIANSEN_1958","https://upload.wikimedia.org/wikipedia/commons/2/24/Psyche_%28IA_psyche656719581960camb%29.pdf",["Latakia","VIII '53","VII '53","Beirut","Christiansen"]),
("KUMERLOEVE_1975","https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf",["Ataibe","Hemiechinus auritus","Damaskus","Subspecieszugehörigkeit"])
]
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0 (compatible; historical-locality-research/1.0)"})
results=[]
for name,url,terms in sources:
 rec={"name":name,"url":url}
 try:
  r=s.get(url,timeout=(15,60));rec.update(status=r.status_code,bytes=len(r.content),content_type=r.headers.get("content-type"),final_url=r.url,sha256=hashlib.sha256(r.content).hexdigest())
  if r.status_code==200 and len(r.content)>1000:
   path=PDF/(name+".pdf");path.write_bytes(r.content);rec["saved_file"]=str(path.relative_to(ROOT))
   text=""
   engine=""
   try:
    import fitz
    doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(pg.get_text("text") for pg in doc);engine="PyMuPDF";rec["pdf_pages"]=len(doc)
   except Exception as e1:
    try:
     from pypdf import PdfReader
     from io import BytesIO
     rd=PdfReader(BytesIO(r.content));text="\n".join(pg.extract_text() or "" for pg in rd.pages);engine="pypdf";rec["pdf_pages"]=len(rd.pages)
    except Exception as e2:rec["extract_error"]=repr(e1)+"; "+repr(e2)
   if text:
    tpath=TXT/(name+"_FULL_TEXT.txt");tpath.write_text(text,encoding="utf-8");rec["text_file"]=str(tpath.relative_to(ROOT));rec["extract_engine"]=engine
    norm=unicodedata.normalize("NFKD",text).casefold()
    excerpts=[]
    for term in terms:
     key=unicodedata.normalize("NFKD",term).casefold()
     pos=norm.find(key)
     if pos>=0:excerpts.append({"term":term,"context":text[max(0,pos-500):min(len(text),pos+1200)]})
    rec["term_hits"]=excerpts
  else:rec["body_saved"]=False
  print(name,rec.get("status"),rec.get("bytes"),"text",bool(rec.get("text_file")))
 except Exception as e:rec["error"]=repr(e);print(name,"ERROR",repr(e))
 results.append(rec)
(ROOT/"00_CONTROL"/"PHASE54_SOURCE_ACQUISITION.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
# Gazetteer pages
gaz=[
("LAKE_GEONAMES_162763","https://www.geonames.org/162763/buhayrat-al-utaybah.html"),
("VILLAGE_GEONAMES_162764","https://www.geonames.org/162764/-utaybah.html")
]
grows=[]
for name,url in gaz:
 rec={"name":name,"url":url}
 try:
  r=s.get(url,timeout=(10,30));rec.update(status=r.status_code,bytes=len(r.content),final_url=r.url,sha256=hashlib.sha256(r.content).hexdigest())
  if r.status_code==200:
   (WEB/(name+".html")).write_bytes(r.content)
   soup=BeautifulSoup(r.text,"html.parser");rec["title"]=soup.title.get_text(" ",strip=True) if soup.title else ""
   rec["text"]=soup.get_text(" ",strip=True)[:10000]
  print(name,rec.get("status"),rec.get("bytes"))
 except Exception as e:rec["error"]=repr(e)
 grows.append(rec)
(ROOT/"00_CONTROL"/"PHASE54_GAZETTEER_ACQUISITION.json").write_text(json.dumps(grows,ensure_ascii=False,indent=2),encoding="utf-8")
print("DONE pdf_sources",len(results),"downloaded",sum(1 for x in results if x.get("saved_file")),"gazetteer",len(grows),"success",sum(1 for x in grows if x.get("status")==200))
