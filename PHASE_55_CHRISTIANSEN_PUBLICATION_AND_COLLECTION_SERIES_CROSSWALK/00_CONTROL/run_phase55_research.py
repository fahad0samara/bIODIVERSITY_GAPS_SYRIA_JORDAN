import requests,json,hashlib,unicodedata,csv
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
PDF=ROOT/"01_PRIMARY_PUBLICATIONS";TXT=ROOT/"02_TEXT_EXTRACTION";FTS=ROOT/"03_FTS_SEARCH"
sources=[
("CHRISTIANSEN_PART_I_1956","https://psyche2.entclub.org/articles/63/63-119.pdf",["Bahr","Ataibe","Utaybah","Damascus","Syria","1952","1953","Christiansen"]),
("CHRISTIANSEN_PART_II_1957","https://psyche2.entclub.org/articles/64/64-077.pdf",["Bahr","Ataibe","Utaybah","Damascus","Syria","1952","1953","Christiansen"])
]
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0"})
records=[]
for name,url,terms in sources:
 rec={"name":name,"url":url}
 try:
  r=s.get(url,timeout=(15,60));rec.update(status=r.status_code,bytes=len(r.content),content_type=r.headers.get("content-type"),final_url=r.url,sha256=hashlib.sha256(r.content).hexdigest())
  if r.status_code==200 and r.content[:4]==b"%PDF":
   fp=PDF/(name+".pdf");fp.write_bytes(r.content);rec["saved_file"]=str(fp.relative_to(ROOT))
   text=""
   try:
    import fitz
    doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(p.get_text("text") for p in doc);rec["pages"]=len(doc);rec["extract_engine"]="PyMuPDF"
   except Exception as e:rec["extract_error"]=repr(e)
   if text:
    tp=TXT/(name+"_FULL_TEXT.txt");tp.write_text(text,encoding="utf-8");rec["text_file"]=str(tp.relative_to(ROOT))
    norm=unicodedata.normalize("NFKD",text).casefold();hits=[]
    for term in terms:
     key=unicodedata.normalize("NFKD",term).casefold();pos=norm.find(key)
     hits.append({"term":term,"found":pos>=0,"context":text[max(0,pos-300):min(len(text),pos+700)] if pos>=0 else ""})
    rec["term_hits"]=hits
  else:rec["note"]="Not a PDF response; raw body not saved unless status is 200 HTML."
  print(name,rec.get("status"),rec.get("bytes"),"pdf",bool(rec.get("saved_file")))
 except Exception as e:rec["error"]=repr(e);print(name,"ERROR",repr(e))
 records.append(rec)
# BHL alternate route for Part I if Psyche host failed.
if not any(x.get("saved_file") for x in records if x["name"]=="CHRISTIANSEN_PART_I_1956"):
 for url in ["https://www.biodiversitylibrary.org/partpdf/181876","https://www.biodiversitylibrary.org/partpdf/181876.pdf"]:
  try:
   r=s.get(url,timeout=(15,45));rec={"name":"CHRISTIANSEN_PART_I_BHL_FALLBACK","url":url,"status":r.status_code,"bytes":len(r.content),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(r.content).hexdigest()}
   if r.status_code==200 and r.content[:4]==b"%PDF":
    fp=PDF/"CHRISTIANSEN_PART_I_1956.pdf";fp.write_bytes(r.content);rec["saved_file"]=str(fp.relative_to(ROOT))
    import fitz
    doc=fitz.open(stream=r.content,filetype="pdf");text="\n".join(p.get_text("text") for p in doc);(TXT/"CHRISTIANSEN_PART_I_1956_FULL_TEXT.txt").write_text(text,encoding="utf-8");rec["pages"]=len(doc);rec["text_file"]="02_TEXT_EXTRACTION/CHRISTIANSEN_PART_I_1956_FULL_TEXT.txt"
   records.append(rec);print("BHL_FALLBACK",r.status_code,len(r.content))
  except Exception as e:records.append({"name":"CHRISTIANSEN_PART_I_BHL_FALLBACK","url":url,"error":repr(e)})
  if any(x.get("saved_file") for x in records if x["name"]=="CHRISTIANSEN_PART_I_BHL_FALLBACK"):break
(ROOT/"00_CONTROL"/"PHASE55_PUBLICATION_ACQUISITION.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
# Search already-acquired Phase54 and Phase55 text for crosswalk terms.
p54=ROOT.parent/"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION"/"03_TEXT_EXTRACTION"
terms=["Bahr Ataibe","Bahrat","Ataibe","Utaybah","135-c","135 c","235-b","235-c","Christiansen","Latakia","Wadi Jahnam","1952","1953"]
files=list(TXT.glob("*.txt"))+list(p54.glob("*.txt"))
cross=[]
for fp in files:
 t=fp.read_text(encoding="utf-8",errors="replace")
 norm=unicodedata.normalize("NFKD",t).casefold()
 for term in terms:
  key=unicodedata.normalize("NFKD",term).casefold();start=0;count=0
  while True:
   pos=norm.find(key,start)
   if pos<0:break
   cross.append({"file":str(fp),"term":term,"context":t[max(0,pos-240):min(len(t),pos+600)]})
   start=pos+len(key);count+=1
   if count>=12:break
with (ROOT/"04_CROSSWALKS"/"PHASE55_PUBLICATION_TEXT_MATCHES.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["file","term","context"]);w.writeheader();w.writerows(cross)
# Harvard FTS targeted query check.
queries=["Bahr Ataibe Christiansen","Bahrat-el-Atebe","135-c Christiansen","135 c Christiansen","Utaybah Christiansen","Kenneth Allen Christiansen Syria","K Christiansen 1953","Wadi Jahnam Christiansen","Latakia oak grove Christiansen","Monomorium Christiansen Syria"]
ftsrows=[]
for i,q in enumerate(queries,1):
 url="https://fts.lib.harvard.edu/fts/search?query="+quote(q)
 try:
  r=s.get(url,timeout=(10,25));soup=BeautifulSoup(r.text,"html.parser")
  summary=soup.select_one("#summary");hits=[]
  for el in soup.select(".recordrow"):
   a=el.select_one("a.record-title");c=el.select_one(".result_context")
   hits.append({"title":a.get_text(" ",strip=True) if a else "","url":a.get("href","") if a else "","context":c.get_text(" ",strip=True) if c else ""})
  ftsrows.append({"query":q,"status":r.status_code,"summary":summary.get_text(" ",strip=True) if summary else "","hits":hits})
  (FTS/f"Q{i:02d}.html").write_bytes(r.content)
  print("FTS",i,r.status_code,ftsrows[-1]["summary"],"hits",len(hits))
 except Exception as e:ftsrows.append({"query":q,"error":repr(e)})
(ROOT/"03_FTS_SEARCH"/"PHASE55_FTS_RESULTS.json").write_text(json.dumps(ftsrows,ensure_ascii=False,indent=2),encoding="utf-8")
with (ROOT/"03_FTS_SEARCH"/"PHASE55_FTS_HITS.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["query","summary","title","url","context"])
 for x in ftsrows:
  for h in x.get("hits",[]):w.writerow([x["query"],x.get("summary",""),h["title"],h["url"],h["context"]])
print("DONE publications",len(records),"downloaded",sum(1 for x in records if x.get("saved_file")),"textmatches",len(cross),"FTSqueries",len(ftsrows),"FTShits",sum(len(x.get("hits",[])) for x in ftsrows))
