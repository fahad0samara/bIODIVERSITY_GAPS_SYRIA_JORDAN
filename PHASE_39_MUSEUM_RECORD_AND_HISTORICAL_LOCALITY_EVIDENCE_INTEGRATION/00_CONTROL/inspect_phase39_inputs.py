import csv,collections,json
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
files={
"mcz":R/"PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION/03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv",
"rb":R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv",
"url":R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv",
"ntnu":R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv"}
for k,p in files.items():
 with open(p,encoding="utf-8-sig",newline="") as f:
  rd=csv.DictReader(f); rows=list(rd); print("\n",k,"n",len(rows),"fields",rd.fieldnames)
  if k=="mcz":
   m=[x for x in rows if x.get("institutionCode","").upper()=="MCZ"]
   print("mcz rows",len(m))
   for col in ["verbatimLocality","locality","decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","georeferenceProtocol","georeferenceSources","georeferenceRemarks","references","catalogNumber","occurrenceID"]:
    vals=collections.Counter(x.get(col,"") for x in m)
    print(col,"unique",len(vals),"top",vals.most_common(5))
   print("catalog samples",[(x.get("catalogNumber"),x.get("verbatimLocality"),x.get("georeferenceProtocol"),x.get("coordinateUncertaintyInMeters")) for x in m[:4]])
  elif k=="rb":
   print("sample",rows[:2])
  elif k=="url":
   print("fields",rd.fieldnames,"institution statuses",collections.Counter((x.get("institutionCode"),x.get("http_status")) for x in rows))
   print("sample",rows[:2])
  elif k=="ntnu":
   print("fields",rd.fieldnames)
