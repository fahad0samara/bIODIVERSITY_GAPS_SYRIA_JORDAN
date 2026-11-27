import requests,hashlib,zipfile,xml.etree.ElementTree as ET,json
from pathlib import Path
import pandas as pd
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
u="https://gbif.vm.ntnu.no/archive.do?r=bird_collection_ntnu_vm"
target=O/"02_DATASET_SOURCE_CHECKS/NTNU_BIRD_DWC_ARCHIVE.zip"
h=hashlib.sha256();total=0
with requests.get(u,stream=True,timeout=45) as r:
 r.raise_for_status()
 with open(target,"wb") as f:
  for ch in r.iter_content(1024*1024):
   if ch:
    total+=len(ch)
    if total>100*1024*1024:raise RuntimeError("NTNU bird archive exceeds 100 MiB limit")
    f.write(ch);h.update(ch)
ns="{http://rs.tdwg.org/dwc/text/}"
with zipfile.ZipFile(target) as z:
 root=ET.fromstring(z.read("meta.xml"));core=root.find(ns+"core");corefile=core.find(ns+"files/"+ns+"location").text
 fields=[(int(f.attrib["index"]),f.attrib.get("term","").split("/")[-1]) for f in core.findall(ns+"field")]
 delim=core.attrib.get("fieldsTerminatedBy","\t");delim="\t" if delim=="\\t" else delim
 df=pd.read_csv(z.open(corefile),sep=delim,header=None,dtype=str,encoding=core.attrib.get("encoding","UTF-8"),engine="python")
 df.columns=[next((n for i,n in fields if i==j),f"field_{j}") for j in range(df.shape[1])]
 gb=pd.read_csv(P/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",low_memory=False)
 nt=gb[gb.datasetKey_phase35.eq("c6a2ecf7-f9d2-4443-91b6-199f00aa01a2")].copy()
 nt["catalog_norm"]=nt.catalogNumber.astype(str).str.strip().str.casefold();df["catalog_norm"]=df.catalogNumber.astype(str).str.strip().str.casefold()
 m=df[df.catalog_norm.isin(set(nt.catalog_norm))]
 cross=m.merge(nt[["gbifID","catalog_norm","decimalLatitude_source","decimalLongitude_source","phase20_candidate_id"]],on="catalog_norm",how="left")
 m.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_DWC_MATCHED_SOURCE_RECORDS.csv",index=False,encoding="utf-8-sig")
 cross.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_DWC_CROSSWALK.csv",index=False,encoding="utf-8-sig")
 summary={"archive_bytes":total,"archive_sha256":h.hexdigest(),"archive_core_rows":len(df),"gbif_records":len(nt),"matched_catalogue_rows":len(m),"crosswalk_gbif_ids":int(cross.gbifID.nunique()) if len(cross) else 0,"matched_fields":list(m.columns),"publisher_records":m.to_dict("records")}
 (O/"02_DATASET_SOURCE_CHECKS/PHASE37_NTNU_BIRD_ARCHIVE_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
 print(json.dumps(summary,indent=2,ensure_ascii=False,default=str))
