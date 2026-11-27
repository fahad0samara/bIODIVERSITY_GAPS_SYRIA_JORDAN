import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"02_READ_ONLY_ENDPOINT_TESTS";s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,*/*"})
base="https://mczbase.mcz.harvard.edu/localities/component/search.cfc"
events={"135-c_6_records":1590239,"235-b_Monomorium_3_records":1586849,"235-b_Tetramorium_543980":1289275,"235-f_843668":1591419,"264-e_Litani_6_records":1590240,"223_Antilias":1591423,"229c_Beirut":1591424}
rows=[]
for label,eid in events.items():
 try:
  r=s.get(base,params={"method":"getCollectingEvents_queryExecute","collecting_event_id":str(eid),"returnformat":"json"},timeout=(10,45))
  rec={"label":label,"collecting_event_id":eid,"status":r.status_code,"bytes":len(r.content),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(r.content).hexdigest(),"raw":r.text}
  try:rec["parsed"]=r.json()
  except:rec["parse_error"]=True
  (OUT/f"EVENT_{eid}.json").write_bytes(r.content)
  rows.append(rec);print(label,r.status_code,len(r.content),r.text[:250])
 except Exception as e:rows.append({"label":label,"collecting_event_id":eid,"error":repr(e)});print(label,"ERROR",repr(e))
(OUT/"PHASE56_ALL_EVENT_DETAILS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
