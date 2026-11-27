import requests,json,hashlib,re
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";AUD=ROOT/"02_READ_ONLY_ENDPOINT_TESTS";S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,text/html,*/*"})
base="https://mczbase.mcz.harvard.edu"
cats=["839262","839263","839264","843627","843628","843629","843630","843631","843632","843668","843672","843673","543980"]
records=[]
for cat in cats:
 rec={"catalog_number":cat}
 try:
  r=S.get(base+"/specimens/component/search.cfc",params={"method":"getCatalogedItemAutocompleteMeta","term":cat,"returnformat":"json"},timeout=(10,30))
  rec["autocomplete_status"]=r.status_code;rec["autocomplete_bytes"]=len(r.content);rec["autocomplete_raw"]=r.text
  try:
   j=r.json();rec["autocomplete_parsed"]=j
   # derive the first numeric internal id from the returned structure
   flat=json.dumps(j)
   ids=re.findall(r'collection_object_id["\']?\s*[:=]\s*["\']?(\d+)',flat,re.I)
   if not ids:ids=re.findall(r'["\']value["\']\s*:\s*["\']?(\d+)',flat,re.I)
   if not ids:ids=re.findall(r'\b(\d{6,8})\b',flat)
   rec["internal_id"]=ids[0] if ids else None
  except:rec["internal_id"]=None
  if rec["internal_id"]:
   iid=rec["internal_id"]
   for method,fmt,extra in [
    ("getLocalityHTML","plain",{"twoThreeColumnClasses":"col-12 col-md-6"}),
    ("getMediaCounts","json",{})]:
    params={"method":method,"collection_object_id":iid,"returnformat":fmt};params.update(extra)
    rr=S.get(base+"/specimens/component/public.cfc",params=params,timeout=(10,35))
    fn=f"MCZ_ENT_{cat}_{method}.{ 'json' if fmt=='json' else 'html'}";(OUT/fn).write_bytes(rr.content)
    item={"method":method,"status":rr.status_code,"bytes":len(rr.content),"sha256":hashlib.sha256(rr.content).hexdigest(),"file":fn}
    if method=="getLocalityHTML":
     soup=BeautifulSoup(rr.text,"html.parser");txt="\n".join(x.strip() for x in soup.get_text("\n").splitlines() if x.strip());(OUT/f"MCZ_ENT_{cat}_LOCALITY_TEXT.txt").write_text(txt,encoding="utf-8")
     item["text"]=txt[:6000]
     item["anchors"]=[{"text":a.get_text(" ",strip=True),"href":a.get("href")} for a in soup.find_all("a",href=True)]
     item["ids"]=sorted(set(re.findall(r'(?:collection_event_id|locality_id|agent_id|collecting_event_id)[=:/"\']+(\d+)',rr.text,re.I)))
    else:
     try:item["parsed"]=rr.json()
     except:item["preview"]=rr.text[:1000]
    rec.setdefault("details",[]).append(item)
   print(cat,"internal",rec["internal_id"],"event/locality",rec.get("details",[{}])[0].get("ids"))
  else:print(cat,"no internal id",r.status_code,r.text[:100])
 except Exception as e:rec["error"]=repr(e);print(cat,"ERROR",repr(e))
 records.append(rec)
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_ADDITIONAL_RECORD_DETAIL_RESULTS.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf-8")
