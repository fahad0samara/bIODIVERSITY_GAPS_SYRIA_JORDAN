import requests,hashlib,zipfile,io,json,xml.etree.ElementTree as ET
from pathlib import Path
import pandas as pd
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
u="https://ipt.gbif.no/archive.do?r=trh_terrestrial_limnic_invertebrates"
target=O/"02_DATASET_SOURCE_CHECKS/NTNU_DWC_ARCHIVE.zip"
h=hashlib.sha256();total=0;limit=150*1024*1024
with requests.get(u,stream=True,timeout=60) as r:
 r.raise_for_status()
 with open(target,"wb") as f:
  for chunk in r.iter_content(1024*1024):
   if not chunk:continue
   total+=len(chunk)
   if total>limit:
    raise RuntimeError("Archive exceeded 150 MiB safety limit; partial download retained only for diagnostic and must not be used")
   f.write(chunk);h.update(chunk)
print("archive_bytes",total,"sha256",h.hexdigest())
with zipfile.ZipFile(target) as z:
 names=z.namelist()
 meta=z.read("meta.xml")
 root=ET.fromstring(meta)
 ns={"dwc":"http://rs.tdwg.org/dwc/text/"}
 core=root.find("{http://rs.tdwg.org/dwc/text/}core")
 loc=core.attrib.get("rowType","")
 files=[x for x in names if x.lower().endswith((".txt",".csv"))]
 print("archive_entries",len(names),"core_rowType",loc,"text_files",files)
 # Parse the Darwin Core Archive descriptor and core file.
 corefile=core.find("{http://rs.tdwg.org/dwc/text/}files/{http://rs.tdwg.org/dwc/text/}location").text
 fields=[]
 for f in core.findall("{http://rs.tdwg.org/dwc/text/}field"):
  fields.append((int(f.attrib["index"]),f.attrib.get("term","").split("/")[-1]))
 delim=core.attrib.get("fieldsTerminatedBy","\t")
 enc=core.attrib.get("encoding","UTF-8")
 df=pd.read_csv(z.open(corefile),sep=delim,header=None,dtype=str,encoding=enc,low_memory=False)
 df.columns=[next((name for ix,name in fields if ix==i),f"field_{i}") for i in range(df.shape[1])]
 gb=pd.read_csv(P/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",low_memory=False)
 nt=gb[gb.datasetKey_phase35.eq("1bec5de3-758c-4ed2-ab13-1597601ad07a")].copy()
 # Match by catalogNumber against source archive core; retain all matching catalogue entries.
 nt["catalogNumber_norm"]=nt.catalogNumber.astype(str).str.strip().str.casefold()
 if "catalogNumber" in df:
  df["catalogNumber_norm"]=df.catalogNumber.astype(str).str.strip().str.casefold()
  matched=df[df.catalogNumber_norm.isin(set(nt.catalogNumber_norm))]
  # Export source archive rows with selected evidence fields, preserve original fields.
  matched.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_MATCHED_SOURCE_RECORDS.csv",index=False,encoding="utf-8-sig")
  matches=matched.merge(nt[["gbifID","catalogNumber_norm","phase20_candidate_id","scientificName_phase35","decimalLatitude_source","decimalLongitude_source"]],on="catalogNumber_norm",how="left",suffixes=("_dwca","_gbif"))
 else:
  matches=pd.DataFrame();matched=pd.DataFrame()
 matches.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv",index=False,encoding="utf-8-sig")
 summary={"archive_url":u,"archive_bytes":total,"archive_sha256":h.hexdigest(),"archive_entries":len(names),"core_file":corefile,"core_fields":list(df.columns),"core_rows":len(df),"gbif_ntnu_records":len(nt),"gbif_records_with_catalogue_numbers":int(nt.catalogNumber.notna().sum()),"archive_rows_matching_gbif_catalog_numbers":len(matched),"distinct_gbif_ids_matched":int(matches.gbifID.nunique()) if len(matches) else 0,"matched_catalogue_numbers":int(matches.catalogNumber_norm.nunique()) if len(matches) else 0,"dwca_fields_locality_present":"locality" in df.columns,"dwca_fields_coordinates_present":("decimalLatitude" in df.columns and "decimalLongitude" in df.columns),"retrieved_utc":datetime.now(timezone.utc).isoformat()}
 (O/"02_DATASET_SOURCE_CHECKS/PHASE37_NTNU_ARCHIVE_MATCH_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps(summary,indent=2,ensure_ascii=False))
