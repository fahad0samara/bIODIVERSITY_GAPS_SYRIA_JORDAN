import json,csv
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
j=json.loads((ROOT/"03_RECORD_RESPONSES"/"KEITH_CHRISTIANSON_24172.json").read_text(encoding="utf-8"))
fields=["GUID","CAT_NUM_PREFIX","CAT_NUM_INTEGER","CAT_NUM","COLLECTION_CDE","COLLECTION","GENUS","SPECIES","SCIENTIFIC_NAME","SCI_NAME_WITH_AUTH","FAMILY","VERBATIMLOCALITY","SPEC_LOCALITY","LOCALITY_REMARKS","VERBATIM_DATE","DATE_COLLECTED","BEGAN_DATE","ENDED_DATE","ISO_BEGAN_DATE","ISO_ENDED_DATE","DEC_LAT","DEC_LONG","COORDINATEUNCERTAINTYINMETERS","COLLECTORS","COLLECTING_SOURCE","COLLECTING_METHOD","MEDIA","RELATEDCATALOGEDITEMS"]
rows=[]
for rec in j if isinstance(j,list) else []:
 rows.append({k:rec.get(k,"") for k in fields})
with (ROOT/"04_CROSSWALKS"/"PHASE56_KEITH_CHRISTIANSON_18_FORMICIDAE_RECORDS.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
for i,rec in enumerate(j if isinstance(j,list) else []):
 print(i+1,rec.get("GUID"),rec.get("CAT_NUM"),rec.get("SCIENTIFIC_NAME"),"|",rec.get("VERBATIMLOCALITY"),"|",rec.get("VERBATIM_DATE"),"|",rec.get("DATE_COLLECTED"))
