import re,json,csv,hashlib,time
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from html.parser import HTMLParser
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); OUT=ROOT/"PHASE_44_MCZ_135C_ORIGINAL_CATALOGUE_AND_LABEL_INVESTIGATION"; SRC=ROOT/"PHASE_43_HISTORICAL_CATALOGUE_NUMBER_CROSSWALK_AND_135C_IDENTITY_INVESTIGATION"
IDS=["843621","843622","843623","843624","843625","843626"]; GBIF={"843621":"6181874806","843622":"6181874865","843623":"6181874871","843624":"6181874812","843625":"6181874828","843626":"6181874823"}
class P(HTMLParser):
 def __init__(self):super().__init__();self.text=[];self.links=[];self.img=[]
 def handle_data(self,d):
  s=" ".join(d.split())
  if s:self.text.append(s)
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=="a" and d.get("href"):self.links.append(d["href"])
  if t=="img" and d.get("src"):self.img.append(d["src"])
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
up=SRC/"PHASE_43_SHA256_MANIFEST.json"; upsha=sha(up) if up.exists() else None; rows=[]
for cat in IDS:
 url=f"https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:{cat}"; row={"catalogNumber":cat,"gbifID":GBIF[cat],"url":url,"http_status":None,"final_url":None,"content_type":None,"bytes":0,"sha256":None,"page_title":None,"image_urls":[],"media_urls":[],"error":None}
 try:
  req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; biodiversity-research/1.0)","Accept":"text/html,application/xhtml+xml"})
  with urlopen(req,timeout=45) as r:data=r.read();row.update(http_status=r.status,final_url=r.geturl(),content_type=r.headers.get("Content-Type"),bytes=len(data))
  hp=OUT/"01_RAW_MCZBASE_HTML"/f"MCZ_ENT_{cat}.html";hp.write_bytes(data);row["sha256"]=sha(hp);decoded=data.decode("utf-8","replace");p=P();p.feed(decoded)
  (OUT/"02_PARSED_CATALOGUE_RECORDS"/f"MCZ_ENT_{cat}.txt").write_text("\n".join(p.text),encoding="utf-8")
  mt=re.search(r"<title[^>]*>(.*?)</title>",decoded,re.I|re.S)
  if mt:row["page_title"]=re.sub(r"\s+"," ",re.sub(r"<[^>]+>","",mt.group(1))).strip()
  row["image_urls"]=list(dict.fromkeys(p.img));row["media_urls"]=list(dict.fromkeys([x for x in p.links if re.search(r"media|iiif|image|file",x,re.I)]))
 except HTTPError as e:row["http_status"]=e.code;row["error"]=str(e)
 except Exception as e:row["error"]=repr(e)
 rows.append(row);print(cat,row["http_status"],row["bytes"],row["error"]);time.sleep(.5)
with open(OUT/"03_RECORD_LEVEL_RESULTS"/"PHASE44_MCZBASE_ACCESS_REGISTER.csv","w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=["catalogNumber","gbifID","url","http_status","final_url","content_type","bytes","sha256","page_title","image_urls","media_urls","error"]);w.writeheader()
 for x in rows:
  y=x.copy();y["image_urls"]=" | ".join(y["image_urls"]);y["media_urls"]=" | ".join(y["media_urls"]);w.writerow(y)
(OUT/"03_RECORD_LEVEL_RESULTS"/"PHASE44_MCZBASE_ACCESS_REGISTER.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
(OUT/"00_CONTROL"/"PHASE44_UPSTREAM_PHASE43_MANIFEST_BASELINE.json").write_text(json.dumps({"phase43_manifest":str(up),"sha256_before":upsha,"checked_utc":datetime.now(timezone.utc).isoformat()},indent=2),encoding="utf-8")
print("SUMMARY",json.dumps({"records":len(rows),"http_200":sum(x["http_status"]==200 for x in rows),"statuses":[x["http_status"] for x in rows],"with_images":sum(bool(x["image_urls"]) for x in rows),"with_media_links":sum(bool(x["media_urls"]) for x in rows),"phase43_manifest_sha256":upsha}))
