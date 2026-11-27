import requests,json,time
from pathlib import Path
OUT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_45_TARGETED_MCZ_DWCA_ARCHIVE_EXTRACTION")
ids={"843621":"6181874806","843622":"6181874865","843623":"6181874871","843624":"6181874812","843625":"6181874828","843626":"6181874823"}
s=requests.Session();s.headers.update({"User-Agent":"MCZ-record-research/1.0 (public biodiversity metadata review)"})
rows=[]
for cat,gid in ids.items():
 u=f"https://api.gbif.org/v1/occurrence/{gid}"
 try:
  r=s.get(u,timeout=30);r.raise_for_status();d=r.json()
  (OUT/"03_TARGETED_CORE_RECORDS"/f"GBIF_{gid}.json").write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf-8")
  rows.append({"catalogNumber":cat,"gbifID":gid,"status":r.status_code,"scientificName":d.get("scientificName"),"verbatimLocality":d.get("verbatimLocality"),"locality":d.get("locality"),"eventDate":d.get("eventDate"),"recordedBy":d.get("recordedBy"),"catalogNumber_API":d.get("catalogNumber"),"media":d.get("media",[]),"references":d.get("references"),"datasetKey":d.get("datasetKey"),"source_url":d.get("references")})
  print(cat,"OK","media",len(d.get("media",[])),"taxon",d.get("scientificName"),flush=True)
 except Exception as e:rows.append({"catalogNumber":cat,"gbifID":gid,"error":repr(e)});print(cat,"ERROR",repr(e),flush=True)
 time.sleep(.2)
(OUT/"03_TARGETED_CORE_RECORDS/PHASE45_GBIF_RECORD_RECHECK.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf-8")
