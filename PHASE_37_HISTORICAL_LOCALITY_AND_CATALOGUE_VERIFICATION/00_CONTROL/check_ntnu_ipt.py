import requests,json
from pathlib import Path
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
urls=[
("NTNU_RESOURCE","https://ipt.gbif.no/resource?r=trh_terrestrial_limnic_invertebrates","GET"),
("NTNU_EML","https://ipt.gbif.no/eml.do?r=trh_terrestrial_limnic_invertebrates","GET"),
("NTNU_ARCHIVE","https://ipt.gbif.no/archive.do?r=trh_terrestrial_limnic_invertebrates","HEAD"),
("NTNU_OLD_RESOURCE","https://gbif.vm.ntnu.no/resource?r=terr_limn_inv_systematic_collection","GET")]
out=[]
for name,u,m in urls:
 try:
  r=requests.head(u,timeout=20,allow_redirects=True) if m=="HEAD" else requests.get(u,timeout=20,allow_redirects=True)
  body=r.text[:2500] if m=="GET" else ""
  out.append({"name":name,"url":u,"status":r.status_code,"final_url":r.url,"content_type":r.headers.get("Content-Type"),"content_length":r.headers.get("Content-Length"),"bytes":len(r.content),"body_excerpt":body,"retrieved_utc":datetime.now(timezone.utc).isoformat()})
  if m=="GET":(O/"02_DATASET_SOURCE_CHECKS"/(name+".txt")).write_text(body,encoding="utf-8")
 except Exception as e:out.append({"name":name,"url":u,"error":repr(e)})
(O/"02_DATASET_SOURCE_CHECKS/PHASE37_NTNU_IPT_CHECKS.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(out,indent=2,ensure_ascii=False))
