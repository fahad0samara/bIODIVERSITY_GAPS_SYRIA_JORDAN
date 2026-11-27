import requests,json,hashlib,uuid
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,*/*"})
base="https://mczbase.mcz.harvard.edu"
try:home=s.get(base+"/",timeout=(10,20));home_status=home.status_code
except Exception as e:home_status=repr(e)
results=[]
for label,agent in [("KEITH_CHRISTIANSON_24172",24172),("KENNETH_CHRISTIANSEN_53750",53750)]:
 rid=str(uuid.uuid4())
 data={"method":"executeFixedSearch","returnformat":"json","result_id":rid,"collector_agent_id":str(agent),"family":"Formicidae","returnallrecords":"true","pagesize":"0"}
 try:
  r=s.post(base+"/specimens/component/search.cfc",data=data,timeout=(15,90));b=r.content
  rec={"label":label,"agent_id":agent,"result_id":rid,"status":r.status_code,"bytes":len(b),"content_type":r.headers.get("content-type"),"final_url":r.url,"sha256":hashlib.sha256(b).hexdigest()}
  fn=label+".json";(OUT/fn).write_bytes(b);rec["saved_file"]=str((OUT/fn).relative_to(ROOT))
  try:
   j=r.json();rec["parsed_type"]=type(j).__name__;rec["record_count"]=len(j) if isinstance(j,list) else None
   rec["parsed"]=j
  except Exception as e:rec["parse_error"]=repr(e);rec["text_preview"]=r.text[:4000]
  print(label,r.status_code,len(b),"count",rec.get("record_count"),r.text[:250])
 except Exception as e:rec={"label":label,"agent_id":agent,"error":repr(e)};print(label,"ERROR",repr(e))
 results.append(rec)
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_AGENT_FORMICIDAE_SEARCH.json").write_text(json.dumps({"homepage_status":home_status,"results":results},ensure_ascii=False,indent=2),encoding="utf-8")
