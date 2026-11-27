import requests,json,hashlib,re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";OUT.mkdir(exist_ok=True)
targets=[
("843621",5930562),("843622",5930564),("843623",5930566),
("843624",5930568),("843625",5930572),("843626",5930570)]
methods=[
("getSummaryHeaderHTML","plain",{}),
("getLocalityHTML","plain",{"twoThreeColumnClasses":"col-12 col-md-6"}),
("getIdentifiersHTML","plain",{}),
("getMediaCounts","json",{}),
("getAttributesHTML","plain",{}),
("getRemarksHTML","plain",{}),
("getTransactionsHTML","plain",{}),
("getMetaHTML","plain",{})
]
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/json,*/*"})
base="https://mczbase.mcz.harvard.edu/specimens/component/public.cfc"
try:
 home=s.get("https://mczbase.mcz.harvard.edu/",timeout=(10,20))
 home_status=home.status_code
except Exception as e:home_status="ERROR:"+repr(e)
rows=[]
for cat,idv in targets:
 for method,fmt,extra in methods:
  params={"method":method,"collection_object_id":str(idv),"returnformat":fmt};params.update(extra)
  rec={"catalog_number":cat,"collection_object_id":idv,"method":method,"url":base,"params":params}
  try:
   r=s.get(base,params=params,timeout=(10,35));body=r.content
   rec.update(status=r.status_code,final_url=r.url,bytes=len(body),content_type=r.headers.get("content-type"),sha256=hashlib.sha256(body).hexdigest())
   ext="json" if fmt=="json" else "html"
   fn=f"MCZ_ENT_{cat}_{method}.{ext}"
   (OUT/fn).write_bytes(body);rec["saved_file"]=str((OUT/fn).relative_to(ROOT))
   if fmt=="json":
    try:rec["parsed"]=r.json()
    except Exception:rec["text_preview"]=r.text[:1000]
   else:
    soup=BeautifulSoup(r.text,"html.parser")
    rec["text"]=" ".join(soup.get_text(" ",strip=True).split())[:12000]
    rec["links"]=[{"text":a.get_text(" ",strip=True),"href":a.get("href")} for a in soup.find_all("a",href=True)][:20]
   print(cat,method,r.status_code,len(body),rec.get("text","")[:140])
  except Exception as e:rec["error"]=repr(e);print(cat,method,"ERROR",repr(e))
  rows.append(rec)
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_PUBLIC_METHOD_RESULTS.json").write_text(json.dumps({"homepage_status":home_status,"cookie_names":list(s.cookies.keys()),"records":rows},ensure_ascii=False,indent=2),encoding="utf-8")
print("DONE",len(rows),"calls","200",sum(1 for x in rows if x.get("status")==200),"nonempty",sum(1 for x in rows if x.get("bytes",0)>0))
