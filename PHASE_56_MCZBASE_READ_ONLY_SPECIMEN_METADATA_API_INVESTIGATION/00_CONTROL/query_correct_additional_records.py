import requests,json,hashlib,re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";AUD=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"
rows=json.loads((AUD/"PHASE56_ADDITIONAL_RECORD_DETAIL_RESULTS.json").read_text(encoding="utf-8"))
s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/json,*/*"})
base="https://mczbase.mcz.harvard.edu/specimens/component/public.cfc"
out=[]
for rec in rows:
 cat=rec["catalog_number"];iid=rec["internal_id"];res={"catalog_number":cat,"collection_object_id":iid,"correct_internal_id_verified":True}
 for method,fmt,extra in [("getLocalityHTML","plain",{"twoThreeColumnClasses":"col-12 col-md-6"}),("getMediaCounts","json",{})]:
  params={"method":method,"collection_object_id":iid,"returnformat":fmt};params.update(extra)
  try:
   r=s.get(base,params=params,timeout=(10,35));body=r.content
   fn=f"MCZ_ENT_{cat}_{method}.{ 'json' if fmt=='json' else 'html'}";(OUT/fn).write_bytes(body)
   item={"method":method,"status":r.status_code,"bytes":len(body),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(body).hexdigest(),"file":fn}
   if method=="getLocalityHTML":
    soup=BeautifulSoup(r.text,"html.parser");txt="\n".join(x.strip() for x in soup.get_text("\n").splitlines() if x.strip())
    (OUT/f"MCZ_ENT_{cat}_LOCALITY_TEXT.txt").write_text(txt,encoding="utf-8")
    item["text"]=txt
    item["anchors"]=[{"text":a.get_text(" ",strip=True),"href":a.get("href")} for a in soup.find_all("a",href=True)]
    ids={}
    for a in item["anchors"]:
     h=a.get("href","")
     for key in ["collection_event_id","searchId1","locality_id","agent_id"]:
      m=re.search(key+r"=(\d+)",h,re.I)
      if m:ids[key]=m.group(1)
    item["linked_ids"]=ids
   else:
    try:item["parsed"]=r.json()
    except:item["preview"]=r.text[:1000]
   res.setdefault("details",[]).append(item)
   print(cat,method,r.status_code,len(body),res["details"][-1].get("parsed",res["details"][-1].get("linked_ids")))
  except Exception as e:res.setdefault("details",[]).append({"method":method,"error":repr(e)});print(cat,method,"ERROR",repr(e))
 out.append(res)
(AUD/"PHASE56_CORRECT_ADDITIONAL_RECORD_DETAILS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
