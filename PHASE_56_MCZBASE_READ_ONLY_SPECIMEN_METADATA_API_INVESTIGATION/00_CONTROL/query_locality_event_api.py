import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"02_READ_ONLY_ENDPOINT_TESTS";s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,*/*"})
base="https://mczbase.mcz.harvard.edu/localities/component/search.cfc"
queries=[
("EVENT_BY_ID","getCollectingEvents_queryExecute",{"collecting_event_id":"1590239","returnformat":"json"}),
("EVENT_BY_ID_LOCALITY","getCollectingEvents_queryExecute",{"collecting_event_id":"1590239","locality_id":"1193178","returnformat":"json"}),
("EVENTS_BY_LOCALITY","getCollectingEvents",{"locality_id":"1193178","include_counts":"true","returnformat":"json"}),
("LOCALITY_BY_ID","getLocalities",{"locality_id":"1193178","returnformat":"json"}),
("LOCALITY_SUMMARY","getLocalitySummary",{"locality_id":"1193178","returnformat":"json"}),
("EVENTS_BY_AGENT_AND_LOCALITY","getCollectingEvents_queryExecute",{"collector_agent_id":"24172","locality_id":"1193178","returnformat":"json"}),
("EVENTS_BY_KENNETH_AND_LOCALITY","getCollectingEvents_queryExecute",{"collector_agent_id":"53750","locality_id":"1193178","returnformat":"json"})
]
rows=[]
for name,method,params in queries:
 p={"method":method};p.update(params);rec={"name":name,"method":method,"params":p}
 try:
  r=s.get(base,params=p,timeout=(10,45));b=r.content
  rec.update(status=r.status_code,bytes=len(b),content_type=r.headers.get("content-type"),final_url=r.url,sha256=hashlib.sha256(b).hexdigest())
  fn=name+".json";(OUT/fn).write_bytes(b);rec["saved_file"]=fn
  try:rec["parsed"]=r.json()
  except:rec["text"]=r.text[:4000]
  print(name,r.status_code,len(b),r.headers.get("content-type"),r.text[:300])
 except Exception as e:rec["error"]=repr(e);print(name,"ERROR",repr(e))
 rows.append(rec)
(OUT/"PHASE56_LOCALITY_EVENT_API_RESULTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print("DONE",len(rows),"requests","200",sum(1 for x in rows if x.get("status")==200))
