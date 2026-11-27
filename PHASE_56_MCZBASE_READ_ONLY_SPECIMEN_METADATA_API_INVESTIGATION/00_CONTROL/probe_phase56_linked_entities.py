import requests,json,hashlib
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"02_READ_ONLY_ENDPOINT_TESTS";OUT.mkdir(exist_ok=True)
S= requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,application/json,application/ld+json,text/turtle,*/*"})
base="https://mczbase.mcz.harvard.edu"
requests_list=[
("AGENT_BY_ID",base+"/agents/component/search.cfc",{"method":"getAgents","agent_id":"24172","returnformat":"json"}),
("AGENT_NAME_CHRISTIANSON",base+"/agents/component/search.cfc",{"method":"getAgents","last_name":"Christianson","returnformat":"json"}),
("AGENT_NAME_CHRISTIANSEN",base+"/agents/component/search.cfc",{"method":"getAgents","last_name":"Christiansen","returnformat":"json"}),
("AGENT_KENNETH_CHRISTIANSEN",base+"/agents/component/search.cfc",{"method":"getAgents","first_name":"Kenneth","last_name":"Christiansen","returnformat":"json"}),
("AGENT_ANY_CHRISTIANSEN",base+"/agents/component/search.cfc",{"method":"getAgents","anyName":"Christiansen","returnformat":"json"}),
("EVENT_SPECIMEN_SEARCH",base+"/Specimens.cfm",{"execute":"true","builderMaxRows":"1","action":"builderSearch","nestdepth1":"0","field1":"CATALOGED_ITEM:CATALOGED ITEM_COLLECTING_EVENT_ID","searchText1":"Bahr Ataibe 1700-01-01 / 2013-12-31 (1590239)","searchId1":"1590239"}),
("LOCALITY_SPECIMEN_SEARCH",base+"/Specimens.cfm",{"execute":"true","builderMaxRows":"1","action":"builderSearch","nestdepth1":"0","field1":"LOCALITY:LOCALITY_LOCALITY_ID_PICK","searchText1":"Bahr Ataibe (1193178)","searchId1":"1193178"}),
("AGENT_PAGE",base+"/agents/Agent.cfm",{"agent_id":"24172"}),
("COLLECTING_EVENT_PAGE",base+"/collecting_events/CollectingEvent.cfm",{"collecting_event_id":"1590239"}),
("LOCALITY_PAGE",base+"/localities/Locality.cfm",{"locality_id":"1193178"})
]
results=[]
for name,url,params in requests_list:
 rec={"name":name,"url":url,"params":params}
 try:
  r=S.get(url,params=params,timeout=(10,35));b=r.content
  rec.update(status=r.status_code,final_url=r.url,bytes=len(b),content_type=r.headers.get("content-type"),sha256=hashlib.sha256(b).hexdigest())
  ext="json" if "json" in r.headers.get("content-type","") or name.startswith("AGENT_") and name!="AGENT_PAGE" else "html"
  fn=name+"."+ext;(OUT/fn).write_bytes(b);rec["saved_file"]=str((OUT/fn).relative_to(ROOT))
  if ext=="json":
   try:rec["parsed"]=r.json()
   except:rec["text"]=r.text[:5000]
  else:
   soup=BeautifulSoup(r.text,"html.parser");rec["title"]=soup.title.get_text(" ",strip=True) if soup.title else ""
   rec["text"]=" ".join(soup.get_text(" ",strip=True).split())[:15000]
   rec["links"]=[{"text":a.get_text(" ",strip=True),"href":a.get("href")} for a in soup.find_all("a",href=True)][:100]
  print(name,r.status_code,len(b),rec.get("title",""),rec.get("text","")[:120])
 except Exception as e:rec["error"]=repr(e);print(name,"ERROR",repr(e))
 results.append(rec)
# GUID linked data requests
guidrows=[]
for cat in ["843621","843622","843623","843624","843625","843626"]:
 url=base+"/guid/MCZ:Ent:"+cat
 for accept in ["application/ld+json","text/turtle","text/html"]:
  try:
   r=S.get(url,headers={"Accept":accept},timeout=(10,35));b=r.content
   rec={"catalog_number":cat,"url":url,"accept":accept,"status":r.status_code,"final_url":r.url,"bytes":len(b),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(b).hexdigest()}
   ext="jsonld" if "json" in accept else "ttl" if "turtle" in accept else "html"
   fn=f"GUID_{cat}_{ext}.{ext}";(OUT/fn).write_bytes(b);rec["saved_file"]=str((OUT/fn).relative_to(ROOT))
   rec["preview"]=r.text[:1200]
   guidrows.append(rec);print("GUID",cat,accept,r.status_code,len(b),r.headers.get("content-type"))
  except Exception as e:guidrows.append({"catalog_number":cat,"accept":accept,"error":repr(e)})
(OUT/"PHASE56_LINKED_ENTITY_PROBES.json").write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding="utf-8")
(OUT/"PHASE56_GUID_CONTENT_NEGOTIATION.json").write_text(json.dumps(guidrows,ensure_ascii=False,indent=2),encoding="utf-8")
print("DONE linked entity requests",len(results),"guid requests",len(guidrows),"200",sum(1 for x in results+guidrows if x.get("status")==200))
