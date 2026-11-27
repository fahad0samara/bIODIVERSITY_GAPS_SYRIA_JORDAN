import pandas as pd,requests,re,json,hashlib,time
from pathlib import Path
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
L=pd.read_csv(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv",low_memory=False)
L=L[L.host.eq("darwin.naturalsciences.be")].copy()
uuids=sorted(set(re.findall(r"/uuid/([0-9a-f-]{36})", " ".join(L.final_url.dropna().astype(str)))))
out=[]; raw=O/"01_PUBLISHER_RECORD_CHECKS"
for u in uuids:
 url="https://darwin.naturalsciences.be/dw_public/ws/ws.php?operation=get_specimen&uuid="+u
 try:
  r=requests.get(url,timeout=25,headers={"User-Agent":"Mozilla/5.0"})
  try:d=r.json()
  except:d={"raw_text":r.text[:10000]}
  (raw/("RBINS_SPECIMEN_"+u+".json")).write_text(json.dumps({"url":url,"http_status":r.status_code,"retrieved_utc":datetime.now(timezone.utc).isoformat(),"data":d},ensure_ascii=False,indent=2),encoding="utf-8")
  if isinstance(d,dict):
   v=d.get("data",d)
   if isinstance(v,list):v=v[0] if v else {}
  else:v={}
  if not isinstance(v,dict):v={}
  out.append({"uuid":u,"http_status":r.status_code,"id_spec":v.get("id_spec"),"taxon_name":v.get("taxon_name"),"country":v.get("gtu_country_tag_value"),"locality":v.get("locality"),"locality2":v.get("locality2"),"latitude":v.get("latitude"),"longitude":v.get("longitude"),"date_from":v.get("date_from_display"),"date_to":v.get("date_to_display"),"collectors":v.get("collectors"),"collection_name":v.get("collection_name_full_path"),"response_keys":list(v.keys())[:60]})
 except Exception as e:out.append({"uuid":u,"http_status":None,"error":repr(e)})
 time.sleep(.15)
df=pd.DataFrame(out)
df.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv",index=False,encoding="utf-8-sig")
print(json.dumps({"unique_rb_ins_uuids":len(uuids),"http_200":int(df.http_status.eq(200).sum()),"with_latlon":int(df.latitude.notna().sum()) if "latitude" in df else 0,"with_locality":int(df.locality.notna().sum()) if "locality" in df else 0,"records":out},indent=2,ensure_ascii=False,default=str))
