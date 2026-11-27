import json,csv
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
j=json.loads((ROOT/"03_RECORD_RESPONSES"/"KENNETH_CHRISTIANSEN_53750.json").read_text(encoding="utf-8"))
fields=["GUID","CAT_NUM_PREFIX","CAT_NUM_INTEGER","CAT_NUM","COLLECTION_CDE","GENUS","SPECIES","SCIENTIFIC_NAME","FAMILY","VERBATIMLOCALITY","VERBATIM_DATE","BEGAN_DATE","ENDED_DATE","DEC_LAT","DEC_LONG","COLLECTORS"]
rows=[]
for rec in j if isinstance(j,list) else []:rows.append({k:rec.get(k,"") for k in fields})
with (ROOT/"04_CROSSWALKS"/"PHASE56_KENNETH_CHRISTIANSEN_FORMICIDAE_RECORDS.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
print("records",len(rows))
for r in rows:
 loc=str(r.get("VERBATIMLOCALITY",""))
 if any(k in loc.casefold() for k in ["bahr","ataib","syria","hermel","orontes","kammouha","jahhnam","lebanon"]):
  print(r.get("GUID"),r.get("SCIENTIFIC_NAME"),"|",loc,"|",r.get("VERBATIM_DATE"),"|",r.get("COLLECTORS"))
