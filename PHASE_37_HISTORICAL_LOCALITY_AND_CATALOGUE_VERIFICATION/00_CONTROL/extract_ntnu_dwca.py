import hashlib,zipfile,xml.etree.ElementTree as ET,json
from pathlib import Path
import pandas as pd
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
target=O/"02_DATASET_SOURCE_CHECKS/NTNU_DWC_ARCHIVE.zip"
h=hashlib.sha256(target.read_bytes()).hexdigest();total=target.stat().st_size
with zipfile.ZipFile(target) as z:
 names=z.namelist();root=ET.fromstring(z.read("meta.xml"));ns="{http://rs.tdwg.org/dwc/text/}"
 core=root.find(ns+"core");corefile=core.find(ns+"files/"+ns+"location").text
 fields=[(int(f.attrib["index"]),f.attrib.get("term","").split("/")[-1]) for f in core.findall(ns+"field")]
 delim=core.attrib.get("fieldsTerminatedBy","\t");delim="\t" if delim=="\\t" else delim;enc=core.attrib.get("encoding","UTF-8")
 df=pd.read_csv(z.open(corefile),sep=delim,header=None,dtype=str,encoding=enc,engine="python")
 df.columns=[next((name for ix,name in fields if ix==i),f"field_{i}") for i in range(df.shape[1])]
 gb=pd.read_csv(P/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv",engine="python")
 nt=gb[gb.datasetKey_phase35.eq("1bec5de3-758c-4ed2-ab13-1597601ad07a")].copy()
 nt["catalogNumber_norm"]=nt.catalogNumber.astype(str).str.strip().str.casefold()
 df["catalogNumber_norm"]=df.catalogNumber.astype(str).str.strip().str.casefold()
 matched=df[df.catalogNumber_norm.isin(set(nt.catalogNumber_norm))]
 matched.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_MATCHED_SOURCE_RECORDS.csv",index=False,encoding="utf-8-sig")
 cross=matched.merge(nt[["gbifID","catalogNumber_norm","phase20_candidate_id","scientificName_phase35","decimalLatitude_source","decimalLongitude_source"]],on="catalogNumber_norm",how="left",suffixes=("_dwca","_gbif"))
 cross.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv",index=False,encoding="utf-8-sig")
 summary={"archive_url":"https://ipt.gbif.no/archive.do?r=trh_terrestrial_limnic_invertebrates","archive_bytes":total,"archive_sha256":h,"archive_entries":len(names),"core_file":corefile,"core_fields":list(df.columns),"core_rows":len(df),"gbif_ntnu_records":len(nt),"gbif_records_with_catalogue_numbers":int(nt.catalogNumber.notna().sum()),"archive_rows_matching_gbif_catalog_numbers":len(matched),"distinct_gbif_ids_matched":int(cross.gbifID.nunique()),"matched_catalogue_numbers":int(cross.catalogNumber_norm.nunique()),"dwca_has_locality":"locality" in df.columns,"dwca_has_decimal_latitude":"decimalLatitude" in df.columns,"dwca_has_decimal_longitude":"decimalLongitude" in df.columns,"matched_rows_with_locality":int(matched.locality.notna().sum()) if "locality" in matched else 0,"matched_rows_with_coordinates":int((matched.decimalLatitude.notna()&matched.decimalLongitude.notna()).sum()) if "decimalLatitude" in matched else 0,"retrieved_utc":datetime.now(timezone.utc).isoformat()}
 (O/"02_DATASET_SOURCE_CHECKS/PHASE37_NTNU_ARCHIVE_MATCH_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps(summary,indent=2,ensure_ascii=False))
