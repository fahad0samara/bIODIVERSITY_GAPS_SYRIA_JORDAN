import json
from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION\03_RECORD_RESPONSES\KENNETH_CHRISTIANSEN_53750.json")
j=json.loads(p.read_text(encoding="utf-8"))
print("keys",list(j[0].keys()))
for r in j:
 c=str(r.get("CAT_NUM",""))
 if c in [str(x) for x in range(543977,543988)]:
  print(c,r.get("COLLECTION_OBJECT_ID"),r.get("GUID"),r.get("SCIENTIFIC_NAME"),r.get("VERBATIMLOCALITY"))
