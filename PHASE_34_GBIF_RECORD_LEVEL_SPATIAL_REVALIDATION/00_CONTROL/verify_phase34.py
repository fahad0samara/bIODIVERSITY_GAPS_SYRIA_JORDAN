import json,hashlib,requests,time
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION")
m=json.loads((O/"PHASE_34_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"));checks=[]
for e in m["files"]:
 p=O/e["path"];h=hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else ""
 checks.append({"path":e["path"],"ok":p.exists() and p.stat().st_size==e["bytes"] and h==e["sha256"]})
miss=pd.read_csv(O/"02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv",dtype=str)
rows=[]
for _,r in miss.iterrows():
 k=r.gbifID
 try:
  x=requests.get("https://api.gbif.org/v1/occurrence/"+k,timeout=40,headers={"User-Agent":"BiodiversityObservationAudit/1.0"})
  try:d=x.json()
  except:d={"body":x.text[:1000]}
  rows.append({"gbifID":k,"http_status":x.status_code,"record_key":d.get("key") if isinstance(d,dict) else None,"response":d})
 except Exception as e:rows.append({"gbifID":k,"http_status":None,"error":repr(e)})
 time.sleep(.2)
(O/"04_REPORTS/PHASE34_SIX_ID_DIRECT_LOOKUP.json").write_text(json.dumps({"checked_utc":datetime.now(timezone.utc).isoformat(),"results":rows},indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest_files":len(checks),"manifest_hash_failures":sum(not x["ok"] for x in checks),"individual_lookup": [{"gbifID":x["gbifID"],"http_status":x.get("http_status"),"record_key":x.get("record_key"),"error":x.get("error")} for x in rows]},indent=2))
