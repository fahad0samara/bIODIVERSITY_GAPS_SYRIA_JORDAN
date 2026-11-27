import requests,json
from pathlib import Path
ids=["1065317768","1065317791","6181874806","6181874812","863118734","863123654","863123735"]
out=[]
for k in ids:
 try:
  url=f"https://api.gbif.org/v1/occurrence/{k}";r=requests.get(url,timeout=25);j=r.json()
  out.append({"gbifID":k,"status":r.status_code,"key":j.get("key"),"catalogNumber":j.get("catalogNumber"),"institutionCode":j.get("institutionCode"),"datasetKey":j.get("datasetKey"),"media":j.get("media",[]),"references":j.get("references"),"occurrenceID":j.get("occurrenceID"),"verbatimLocality":j.get("verbatimLocality"),"recordedBy":j.get("recordedBy")})
 except Exception as e:out.append({"gbifID":k,"error":str(e)})
Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION\01_MCZ_CATALOGUE_RECHECK\PHASE41_GBIF_OCCURRENCE_MEDIA_RECHECK.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{"gbifID":x.get("gbifID"),"status":x.get("status"),"catalogNumber":x.get("catalogNumber"),"media_count":len(x.get("media",[])),"media_types":[m.get("type") for m in x.get("media",[])],"errors":x.get("error")} for x in out],indent=2))
