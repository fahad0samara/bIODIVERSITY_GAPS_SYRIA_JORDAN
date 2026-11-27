import json,csv,hashlib
from pathlib import Path
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
src=root/"PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION"/"02_READ_ONLY_ENDPOINT_TESTS"
out=root/"PHASE_58_MCZ_COLLECTION_EVENT_EXPANSION"
files=["PHASE56_AGENT_FORMICIDAE_SEARCH.json","PHASE56_CORRECT_ADDITIONAL_RECORD_DETAILS.json","PHASE56_ALL_EVENT_DETAILS.json"]
data={}
for f in files:
 p=src/f
 try:data[f]=json.loads(p.read_text(encoding="utf-8"))
 except Exception as e:data[f]={"error":str(e)}
# normalize agent search response list records
agent_rows=[]
for fname in files[:1]:
 for rec in data.get(fname,{}).get("results",[]):
  vals=rec.get("parsed",[])
  if isinstance(vals,list):
   for v in vals:
    agent_rows.append({k:v.get(k) for k in ["CAT_NUM","GUID","SCIENTIFIC_NAME","COLLECTORS","VERBATIMLOCALITY","SPEC_LOCALITY","VERBATIM_DATE","BEGAN_DATE","ENDED_DATE","COUNTRY","LOCALITY_REMARKS","COLLECTING_SOURCE"]})
# contextual candidate filtering (retain entire agent sets too)
terms=["bahr","ataibe","atibe","syria","lebanon","litani","beirut","antelias","christians"]
candidates=[]
for row in agent_rows:
 s=" ".join(str(row.get(k) or "") for k in row).lower()
 if any(t in s for t in terms): candidates.append(row)
# Flatten event details to inspect IDs and textual data
event_rows=[]
for rec in data.get(files[2],[]):
 event_rows.append({k:rec.get(k) for k in ["label","collecting_event_id","status","bytes","content_type","sha256","raw","parsed"]})
(out/"01_ANALYSIS"/"agent_records_extracted.json").write_text(json.dumps(agent_rows,ensure_ascii=False,indent=2),encoding="utf-8")
(out/"01_ANALYSIS"/"regional_context_candidates.json").write_text(json.dumps(candidates,ensure_ascii=False,indent=2),encoding="utf-8")
(out/"01_ANALYSIS"/"event_responses_index.json").write_text(json.dumps(event_rows,ensure_ascii=False,indent=2),encoding="utf-8")
with (out/"01_ANALYSIS"/"candidate_register.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["CAT_NUM","GUID","SCIENTIFIC_NAME","COLLECTORS","VERBATIMLOCALITY","SPEC_LOCALITY","VERBATIM_DATE","BEGAN_DATE","ENDED_DATE","COUNTRY","LOCALITY_REMARKS","COLLECTING_SOURCE"]);w.writeheader();w.writerows(candidates)
# audit input source hashes
audit=[]
for f in files:
 p=src/f
 audit.append({"file":f,"exists":p.exists(),"sha256":hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None,"bytes":p.stat().st_size if p.exists() else None})
(out/"01_ANALYSIS"/"input_source_audit.json").write_text(json.dumps(audit,indent=2),encoding="utf-8")
# Report cautious summary
report=f"""# Phase 58 — MCZ Collection Event Expansion\n\n## Scope and method\nRead-only review of previously downloaded MCZbase native collector searches and collecting-event API responses (no new external queries in this phase). Source JSON is indexed and filtered for locality/collector/context terms.\n\n## Results\n- Agent-search records extracted: {len(agent_rows)}\n- Context candidate rows (term filter; not identity or event crosswalk): {len(candidates)}\n- Collecting-event response objects indexed: {len(event_rows)}\n- Source files audited: {len(audit)}\n\n## Interpretation\nThis is a local expansion/reconciliation of available MCZbase outputs, not evidence that candidate records belong to the six 135-c specimens. Candidate records remain separate unless explicit shared event identifiers or specimen-level documentation establishes a linkage. Dates and locality text must not be transferred to the 135-c series. Historical contextual matches and spelling variants are exploratory only. No coordinates, taxonomy, site linkage, priority, or field authorisation changed. No contact was sent.\n\n## Scope limitations\nThis phase reuses Phase56 captured results rather than conducting a fresh search on MCZbase. The collector search datasets are limited to their returned record counts; the filtering terms are intentionally broad and produce contextual candidates.\n\nQA: analysis output files generated; source hashes recorded in input_source_audit.json.\n"""
(out/"02_REPORTS"/"PHASE_58_REPORT.md").write_text(report,encoding="utf-8")
(out/"02_REPORTS"/"PHASE_58_SUMMARY.json").write_text(json.dumps({"phase":58,"status":"PASS_WITH_SCOPE_LIMITATIONS","records_extracted":len(agent_rows),"candidate_rows":len(candidates),"event_response_objects":len(event_rows),"input_audit":audit,"changes_to_project_evidence":False,"contact_sent":False},indent=2),encoding="utf-8")
# manifest of phase outputs excluding manifest itself
manifest=[]
for p in sorted(out.rglob("*")):
 if p.is_file() and p.name!="PHASE_58_SHA256_MANIFEST.json":
  b=p.read_bytes();manifest.append({"relative_path":str(p.relative_to(out)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(out/"PHASE_58_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
print("PHASE58", "records",len(agent_rows),"candidates",len(candidates),"events",len(event_rows),"manifest",len(manifest))
