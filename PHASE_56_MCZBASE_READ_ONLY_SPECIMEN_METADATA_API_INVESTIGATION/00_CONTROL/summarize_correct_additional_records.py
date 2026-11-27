import json,csv,re
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
AUD=ROOT/"02_READ_ONLY_ENDPOINT_TESTS";OUT=ROOT/"03_RECORD_RESPONSES"
rows=[]
for rec in json.loads((AUD/"PHASE56_CORRECT_ADDITIONAL_RECORD_DETAILS.json").read_text(encoding="utf-8")):
 cat=rec["catalog_number"];iid=rec["collection_object_id"];loc=next((x for x in rec["details"] if x["method"]=="getLocalityHTML"),{})
 media=next((x for x in rec["details"] if x["method"]=="getMediaCounts"),{})
 txt=loc.get("text","");lines=[x.strip() for x in txt.splitlines() if x.strip()]
 def after(label):
  for i,x in enumerate(lines):
   if x.rstrip(":").casefold()==label.casefold():return lines[i+1] if i+1<len(lines) else ""
  return ""
 anchors=loc.get("anchors",[]);locality_id="";event_id="";agent_id=""
 for a in anchors:
  h=a.get("href","")
  if "same Locality" in a.get("text",""): 
   m=re.search(r"searchId1=(\d+)",h);locality_id=m.group(1) if m else ""
  if "same Collecting Event" in a.get("text",""):
   m=re.search(r"searchId1=(\d+)",h);event_id=m.group(1) if m else ""
  if "/agents/Agent.cfm?agent_id=" in h and a.get("text"):
   if a["text"] not in ["John Mewherter","Jeremy Kisala","Jonathan Polensvaig"]:agent_id=re.search(r"agent_id=(\d+)",h).group(1)
 counts=media.get("parsed",[{}])[0] if media.get("parsed") else {}
 row={"catalog_number":cat,"collection_object_id":iid,"locality_id":locality_id,"collecting_event_id":event_id,"collector_agent_id":agent_id,"specific_locality":after("Specific Locality"),"verbatim_locality":after("Verbatim Locality"),"locality_remarks":after("Locality Remarks"),"georeference":after("Georeference"),"verbatim_date":after("Verbatim Date"),"collected_on":after("Collected On"),"began_date_ended_date":after("Began Date / Ended Date"),"collector":after("Collector"),"collectors":after("Collectors"),"shows":counts.get("shows"),"ledger":counts.get("ledger"),"documents":counts.get("documents")}
 rows.append(row)
with (ROOT/"04_CROSSWALKS"/"PHASE56_ADDITIONAL_RECORD_EVENT_AND_MEDIA_CROSSWALK.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for r in rows:print(r["catalog_number"],"loc",r["locality_id"],"event",r["collecting_event_id"],"agent",r["collector_agent_id"],"date",r["verbatim_date"],"collector",r["collector"],"media",r["shows"],r["ledger"],r["documents"])
