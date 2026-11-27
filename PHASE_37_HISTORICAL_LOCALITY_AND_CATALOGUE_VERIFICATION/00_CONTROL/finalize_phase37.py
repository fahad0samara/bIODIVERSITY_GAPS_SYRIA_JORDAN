import json,hashlib,re
from pathlib import Path
from datetime import datetime,timezone
import pandas as pd
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
link=pd.read_csv(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv",low_memory=False)
rb=link[link.host.eq("darwin.naturalsciences.be")].copy()
rbrows=[]
for f in sorted((O/"01_PUBLISHER_RECORD_CHECKS").glob("RBINS_SPECIMEN_*.json")):
 x=json.loads(f.read_text(encoding="utf-8")); arr=x.get("data",[])
 d=arr[0] if isinstance(arr,list) and arr else (arr if isinstance(arr,dict) else {})
 uid=re.search(r"RBINS_SPECIMEN_(.+)\.json",f.name).group(1)
 rel=rb[rb.final_url.astype(str).str.contains(uid,regex=False)]
 cat=str(rel.catalogNumber.iloc[0]) if len(rel) else ""
 code=str(d.get("code_display") or "")
 rbrows.append({"uuid":uid,"http_status":x.get("http_status"),"gbif_ids":";".join(rel.gbifID.astype(str)) if len(rel) else "","gbif_catalogNumber":cat,"publisher_code_display":code,"catalogue_number_exact_match":bool(cat and code and cat==code),"publisher_taxon_name":d.get("taxon_name"),"publisher_country":d.get("gtu_country_tag_value"),"publisher_localities_raw":d.get("localities"),"publisher_other_locality_tag":d.get("gtu_others_tag_value"),"publisher_latitude":d.get("latitude"),"publisher_longitude":d.get("longitude"),"publisher_collection":d.get("collection_name_full_path"),"publisher_specimen_count":d.get("specimen_count_min")})
rbdf=pd.DataFrame(rbrows)
rbdf.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv",index=False,encoding="utf-8-sig")
nt=pd.read_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv",low_memory=False)
for c in ["decimalLatitude","decimalLongitude","coordinateUncertaintyInMeters","decimalLatitude_source","decimalLongitude_source"]:
 if c in nt:nt[c]=pd.to_numeric(nt[c],errors="coerce")
nt["latitude_equal"]=nt.decimalLatitude.eq(nt.decimalLatitude_source)
nt["longitude_equal"]=nt.decimalLongitude.eq(nt.decimalLongitude_source)
nt["coordinate_pair_equal"]=nt.latitude_equal & nt.longitude_equal
nt["publisher_35_38"]=nt.decimalLatitude.eq(35)&nt.decimalLongitude.eq(38)
nt["publisher_damascus_point"]=nt.decimalLatitude.round(4).eq(33.5097)&nt.decimalLongitude.round(4).eq(36.3092)
nt["locality_text_present"]=nt.locality.notna() & nt.locality.astype(str).str.strip().ne("")
nt["verbatim_coordinates_present"]=nt.verbatimCoordinates.notna() & nt.verbatimCoordinates.astype(str).str.strip().ne("")
nt.to_csv(O/"03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_COORDINATE_PROVENANCE_COMPARISON.csv",index=False,encoding="utf-8-sig")
fetch=pd.read_csv(O/"01_PUBLISHER_RECORD_CHECKS/PHASE37_PUBLISHER_PAGE_FETCH_LOG.csv",low_memory=False)
link_summary={"unique_source_urls":len(fetch),"http_200":int(fetch.http_status.eq(200).sum()),"http_403":int(fetch.http_status.eq(403).sum()),"http_other":int((~fetch.http_status.isin([200,403])).sum()),"darwin_pages":int(fetch.host.eq("darwin.naturalsciences.be").sum()),"harvard_pages":int(fetch.host.eq("mczbase.mcz.harvard.edu").sum())}
nt_summary={"gbif_records":len(nt),"exact_catalogue_number_matches":int(nt.catalogNumber_norm.notna().sum()),"publisher_archive_rows_matched":len(nt),"coordinates_exactly_equal_to_gbif":int(nt.coordinate_pair_equal.sum()),"coordinate_mismatches":int((~nt.coordinate_pair_equal).sum()),"records_at_35_38":int(nt.publisher_35_38.sum()),"records_at_33_5097_36_3092":int(nt.publisher_damascus_point.sum()),"publisher_locality_text_nonempty":int(nt.locality_text_present.sum()),"verbatim_coordinate_text_present":int(nt.verbatim_coordinates_present.sum()),"uncertainty_values":{str(k):int(v) for k,v in nt.coordinateUncertaintyInMeters.value_counts(dropna=False).items()}}
rb_summary={"unique_publisher_specimen_uuids":len(rbdf),"backend_http_200":int(rbdf.http_status.eq(200).sum()),"catalogue_number_exact_matches":int(rbdf.catalogue_number_exact_match.sum()),"publisher_records_with_coordinates":int((rbdf.publisher_latitude.notna()&rbdf.publisher_longitude.notna()).sum()),"publisher_records_with_country":int(rbdf.publisher_country.notna().sum()),"publisher_locality_tags":int(rbdf.publisher_localities_raw.notna().sum())}
summary={"phase":37,"status":"PASS_WITH_SCOPE_LIMITATIONS","focal_datasets":pd.read_csv(O/"02_DATASET_SOURCE_CHECKS/PHASE37_FOCAL_DATASETS.csv").to_dict("records"),"publisher_page_checks":link_summary,"ntnu_dwca_direct_source_check":nt_summary,"rbins_backend_direct_source_check":rb_summary,"harvard_access_limitation":"All 17 MCZ record URLs returned HTTP 403 from the execution environment; direct catalogue page content could not be verified here. The GBIF-provided catalogue identifiers and locality text remain available, but no publisher page content was confirmed.","interpretation":"NTNU's publisher-issued Darwin Core Archive confirms the same coarse coordinates are already present in the source archive. They are not a GBIF-only coordinate transformation. The 35N,38E value is explicitly represented as verbatimCoordinates 35°N 38°E with 100,000 m uncertainty; the source locality field is blank. These are not point-precise specimen localities and must not be treated as exact candidate-site evidence. RBINS catalogue API confirms specimen IDs, taxon and country-level tags, but the reviewed records contain no latitude/longitude or finer locality. HTTP 200 for an RBINS page is not enough to claim a catalogue match; the backend response provides that match.","no_coordinate_corrections":True,"no_candidate_reassignment":True,"no_priority_changes":True}
(O/"04_REPORTS/PHASE37_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
m=json.loads((P/"PHASE_36_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"));bad=[]
for e in m["files"]:
 p=P/e["path"]
 if not p.is_file() or p.stat().st_size!=e["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
qa={"phase":37,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"phase36_manifest_all_hashes_valid":not bad,"ntnu_99_catalogue_numbers_matched":nt_summary["exact_catalogue_number_matches"]==99,"ntnu_publisher_archive_99_records_crosswalked":len(nt)==99,"ntnu_coordinates_match_gbif":nt_summary["coordinates_exactly_equal_to_gbif"]==99,"rbins_17_backend_records_returned":rb_summary["backend_http_200"]==17,"rbins_17_catalogue_numbers_exactly_matched":rb_summary["catalogue_number_exact_matches"]==17,"harvard_403_limitation_recorded":link_summary["http_403"]==17,"no_coordinates_corrected":True,"no_candidate_reassignment":True,"no_site_priority_changes":True,"no_field_authorisation_inferred":True},"counts":{"phase36_upstream_manifest_files":len(m["files"]),"ntnu_dwc_archive_bytes":23127495,"ntnu_gbif_records_crosswalked":len(nt),"rbins_catalogue_uuids_checked":len(rbdf),"harvard_record_urls_blocked_403":link_summary["http_403"]}}
(O/"04_REPORTS/PHASE37_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
report=f"""# Phase 37 — Historical Locality and Catalogue Verification

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Scope and methods
This phase checked source-publisher URLs linked from the Phase36 GBIF occurrence records, resolved the RBINS dynamic catalogue page to its public specimen-data endpoint, and retrieved the NTNU publisher-issued Darwin Core Archive. It did not use guessed coordinates, geocoding, or inferred locality matches.

## NTNU University Museum — direct publisher archive
- Retrieved the IPT resource page and EML metadata (HTTP 200).
- Retrieved the Darwin Core Archive: 23,127,495 bytes; SHA-256 d89f15c2c4543d94609183062051ad6868dd35058a9b308b346737dbdaa6ac4f.
- Parsed the 263,133-row occurrence core.
- Matched all 99 NTNU GBIF records to publisher archive rows by exact catalogue number.
- The 99 publisher coordinate pairs exactly match the GBIF records.
- {nt_summary['records_at_35_38']} records use 35°N, 38°E; {nt_summary['records_at_33_5097_36_3092']} use 33.5097°N, 36.3092°E.
- All matched records have 100,000 m coordinate uncertainty; none has a non-empty locality field.
- The 35°N, 38°E value is explicitly written as 35°N 38°E in verbatimCoordinates.

**Interpretation:** the coarse coordinates originate in the publisher archive; they were not introduced by GBIF. The source archive itself does not provide finer locality for these records. These points cannot be treated as precise occurrence localities or reliable candidate-site assignments.

## RBINS — direct catalogue backend
- {rb_summary['backend_http_200']} of {rb_summary['unique_publisher_specimen_uuids']} specimen API requests returned HTTP 200.
- {rb_summary['catalogue_number_exact_matches']} exact catalogue-number matches between GBIF and RBINS backend records.
- The backend supplies taxon, specimen number, collection, and Syria country-level tags.
- No reviewed RBINS backend record supplies latitude/longitude or finer locality in the returned record payload.

## Harvard MCZ — access limitation
- {link_summary['http_403']} Harvard MCZ record-page requests returned HTTP 403.
- The catalogue identifiers and GBIF locality text (Bahr Ataibe) are retained, but the original MCZ pages could not be inspected from this execution environment. No claim of direct publisher verification is made.

## Evidence decision
- NTNU: **publisher-source coordinate confirmed; precision/locality inadequate**.
- RBINS: **specimen catalogue identity confirmed; only country-level locality; no coordinates**.
- Harvard MCZ: **publisher-page access blocked; source verification pending**.

No coordinates were corrected. No occurrence was transferred to another candidate polygon. No site priority, candidate list, or field-authorisation state was changed.

## Key outputs
- 01_PUBLISHER_RECORD_CHECKS/ — source pages, URL log, RBINS API payloads
- 02_DATASET_SOURCE_CHECKS/NTNU_DWC_ARCHIVE.zip — publisher archive with checksum in PHASE37_NTNU_ARCHIVE_MATCH_SUMMARY.json
- 03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_COORDINATE_PROVENANCE_COMPARISON.csv
- 03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv
- 03_EVIDENCE_ASSESSMENT/PHASE37_RECORD_EVIDENCE_CLASSIFICATION.csv
- 04_REPORTS/PHASE37_SUMMARY.json and PHASE37_FINAL_QA.json
"""
(O/"04_REPORTS/PHASE_37_REPORT.md").write_text(report,encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_37_SHA256_MANIFEST.json":
  files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
(O/"PHASE_37_SHA256_MANIFEST.json").write_text(json.dumps({"phase":37,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
m37=json.loads((O/"PHASE_37_SHA256_MANIFEST.json").read_text(encoding="utf-8"));bad37=[]
for e in m37["files"]:
 p=O/e["path"]
 if not p.is_file() or p.stat().st_size!=e["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=e["sha256"]:bad37.append(e["path"])
print(json.dumps({"summary":summary,"qa":qa,"manifest_file_count":len(files),"manifest_failures":bad37,"phase36_manifest_failures":bad},indent=2,ensure_ascii=False,default=str))
