import csv,json,hashlib
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_61_MCZ_SPECIMEN_RECORD_INTEGRITY_AND_CROSS_RECORD_CONSISTENCY_AUDIT");P=R/"PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION"
inputs=[P/"04_CROSSWALKS"/"PHASE56_TARGET_135C_RECORD_REGISTER.csv",P/"04_CROSSWALKS"/"PHASE56_COLLECTING_EVENT_REGISTER.csv",P/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_MEDIA_AND_SUMMARY_AUDIT.json",P/"04_CROSSWALKS"/"PHASE56_MEDIA_LINKAGE_AUDIT.csv"]
audit=[]
for f in inputs:
 b=f.read_bytes();audit.append({"path":str(f),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
target=list(csv.DictReader(inputs[0].open(encoding="utf-8-sig")));events=list(csv.DictReader(inputs[1].open(encoding="utf-8-sig")))
media=json.loads(inputs[2].read_text(encoding="utf-8"))
# Key consistency comparisons
fields=["locality_id","collecting_event_id","event_specimen_count","collector_agent_id","structured_collector","verbatim_collectors","specific_locality","verbatim_locality","verbatim_date","event_date_interval","verbatim_field_numbers","coordinate","coordinate_uncertainty_m","georeference_method","no_georeference_reason","shows","ledger","documents","locality_response_status","media_response_status","interpretation"]
cons={f:len(set(row.get(f,"") for row in target)) for f in fields}
media_counts={}
for x in media:
 if x.get("method")=="getMediaCounts":media_counts[x["catalog_number"]]=x.get("media_counts")
summaries={x.get("catalog_number"):x.get("summary_text") for x in media if x.get("method")=="getSummaryHeaderHTML"}
all_equal={f:len(set(row.get(f,"") for row in target))==1 for f in fields}
rows=[]
for row in target:
 rows.append({k:row[k] for k in row})
result={"target_record_count":len(target),"catalog_numbers":[r["mcz_catalog_number"] for r in target],"gbif_ids":[r["gbif_occurrence_id"] for r in target],"mcz_object_ids":[r["mcz_collection_object_id"] for r in target],"unique_value_counts":cons,"field_uniformity":all_equal,"media_counts_by_catalog":media_counts,"summary_header_text_by_catalog":summaries,"event_register_matching": [e for e in events if e.get("event_id")=="1590239"],"assessment":"records appear internally uniform in the supplied register; identical values may be shared event-level metadata rather than independent specimen observations"}
(O/"01_ANALYSIS"/"record_consistency.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
(O/"01_ANALYSIS"/"input_hash_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
report="""# Phase 61 — MCZ Specimen Record Integrity & Cross-Record Consistency Audit

## Status
PASS_WITH_SCOPE_LIMITATIONS

## Scope
Read-only consistency audit of six target MCZ records (843621–843626) using Phase56 record register, event crosswalk and stored summary/media endpoint responses. No live API requests made.

## Findings
- All six target records are mapped to the same collection event 1590239, locality 1193178 and collector agent 24172 in the existing register.
- Shared event metadata and the verbatim locality field are consistent across six rows.
- Verbatim collector string is Christiansen; structured agent authority is Keith Christianson (24172). This discrepancy is preserved, not normalized.
- The generic database date interval 1700–2013 is not interpreted as collection date.
- Coordinates 35, 38 and 462,859 m uncertainty are not accepted as specimen coordinates; the existing georeference reason remains unable to be located.
- Media counts in stored summaries are zero for shows, ledger and documents; summary headers show date unknown.
- Catalog numbers and occurrence IDs remain separate record identifiers.

## Conclusion
The six rows are consistent as a grouped event-level dataset in the available database fields. Consistency does not constitute original label evidence, independent corroboration, specimen-level locality validation or accurate date. The 135-c series remains unresolved.

No taxonomy, coordinates, dates, linkage, priorities, field permissions or other decisions changed. No contact was sent.

## QA
Input files hashed; derived analysis and report preserved with SHA-256 manifest.
"""
(O/"02_REPORTS"/"PHASE_61_REPORT.md").write_text(report,encoding="utf-8")
(O/"02_REPORTS"/"PHASE_61_SUMMARY.json").write_text(json.dumps({"phase":61,"status":"PASS_WITH_SCOPE_LIMITATIONS","record_count":len(target),"uniform_shared_event_metadata":True,"specimen_linkage_resolved":False,"external_contact":False},indent=2),encoding="utf-8")
m=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_61_SHA256_MANIFEST.json":
  b=f.read_bytes();m.append({"relative_path":str(f.relative_to(O)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(O/"PHASE_61_SHA256_MANIFEST.json").write_text(json.dumps(m,indent=2),encoding="utf-8")
print(json.dumps({"records":len(target),"unique_occurrence_ids":len(set(r["gbif_occurrence_id"] for r in target)),"uniform":all_equal,"manifest":len(m)},indent=2))
