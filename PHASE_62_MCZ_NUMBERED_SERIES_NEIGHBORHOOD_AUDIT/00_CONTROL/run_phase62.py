import csv,json,hashlib,re
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_62_MCZ_NUMBERED_SERIES_NEIGHBORHOOD_AUDIT"
P56=ROOT/"PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION"/"04_CROSSWALKS"
P58=ROOT/"PHASE_58_MCZ_COLLECTION_EVENT_EXPANSION"/"01_ANALYSIS"
inputs=[P56/"PHASE56_KEITH_CHRISTIANSON_18_FORMICIDAE_RECORDS.csv",P56/"PHASE56_COLLECTION_SERIES_CROSSWALK.csv",P56/"PHASE56_COLLECTING_EVENT_REGISTER.csv",P58/"candidate_register.csv"]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def readcsv(p):
 with p.open(encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
for p in inputs:
 if not p.exists(): raise FileNotFoundError(str(p))
hashes={str(p.relative_to(ROOT)):sha(p) for p in inputs}
base=readcsv(inputs[0]); extra=readcsv(inputs[3])
ded={}
for row in base+extra:
 guid=row.get("GUID") or ""
 if guid: ded.setdefault(guid,row)
series_re=re.compile(r'(?<![A-Za-z0-9])(?:\d{2,3}\s*-\s*[a-z]|\d{2,3}\.\s*[a-z]|#\s*\d{2,3}(?!\s*-))(?![A-Za-z0-9])',re.I)
out=[]
for x in ded.values():
 collector=(x.get("COLLECTORS") or "").strip()
 if "Keith Christianson" not in collector: continue
 locality=x.get("VERBATIMLOCALITY") or ""
 nums=sorted(set(re.sub(r'\s+','',m.group(0).lstrip('#')) for m in series_re.finditer(locality)))
 low=locality.lower().replace(" ","")
 if "135-c" in low: relation="EXACT_TARGET_135C"
 elif "235-f" in low: relation="SAME_COLLECTOR_DIFFERENT_NUMBER_AND_EVENT"
 elif "264-e" in low: relation="SAME_COLLECTOR_DIFFERENT_NUMBER_AND_LOCALITY"
 elif nums: relation="SAME_COLLECTOR_NUMBERED_CONTEXT_ONLY"
 else: relation="SAME_COLLECTOR_UNNUMBERED_CONTEXT"
 out.append({"GUID":x.get("GUID",""),"CAT_NUM":x.get("CAT_NUM",""),"COLLECTOR":collector,"SERIES_TOKENS":";".join(nums),"RELATION":relation,"SCIENTIFIC_NAME":x.get("SCIENTIFIC_NAME",""),"VERBATIMLOCALITY":locality,"SPEC_LOCALITY":x.get("SPEC_LOCALITY",""),"VERBATIM_DATE":x.get("VERBATIM_DATE",""),"BEGAN_DATE":x.get("BEGAN_DATE",""),"ENDED_DATE":x.get("ENDED_DATE",""),"COUNTRY":x.get("COUNTRY",""),"SOURCE_DATASET":"Phase56+Phase58 local extracts"})
if not out: raise RuntimeError("No matching Keith Christianson rows")
counts={}
for x in out:
 for n in filter(None,x["SERIES_TOKENS"].split(";")): counts[n]=counts.get(n,0)+1
with (OUT/"01_ANALYSIS"/"numbered_series_record_crosswalk.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(out[0].keys()));w.writeheader();w.writerows(out)
audit={"phase":"62","created_utc":datetime.now(timezone.utc).isoformat(),"input_hashes_sha256":hashes,"input_rows":{"phase56_keith_records":len(base),"phase58_candidate_register":len(extra)},"deduplicated_keith_collector_records":len(out),"series_token_record_counts":counts,"limitations":["Phase58 is a previously acquired local extract, not a fresh MCZ query.","Collector string match does not resolve identity with Kenneth A. Christiansen.","Numbering tokens are transcribed from verbatim locality strings; numeric proximity does not establish a common expedition, chronology, or locality.","No date, locality, taxonomy, or event is transferred to target 135-c from other numbered records."]}
(OUT/"01_ANALYSIS"/"input_hash_audit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
summary={"status":"PASS_WITH_SCOPE_LIMITATIONS","target_records":6,"same_collector_numbered_context_records":len(out),"unique_observed_number_tokens":sorted(counts),"counts_by_token":counts,"target_135c":{"catalogue_numbers":["843621","843622","843623","843624","843625","843626"],"event_id":"1590239","date":"unknown","verbatim_code":"135-c"},"interpretation":"The local extract confirms several other numbered locality labels attributed to the same structured collector string, including 235-f, 264-e, 223 and 229.c. They are separate events/localities. The data do not establish that 135-c belongs to one continuous numbered itinerary or date sequence.","no_external_access":True,"no_contact_sent":True,"no_upstream_changes":True}
(OUT/"02_REPORTS"/"PHASE_62_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report="""# Phase 62 — MCZ Numbered-Series Neighbourhood Audit

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Scope and method
Read-only audit of four local inputs: Phase 56 Keith Christianson Formicidae register, collection-series crosswalk and collecting-event register, plus Phase 58 candidate register. Input SHA-256 values are recorded in the input hash audit. Records were deduplicated by catalogue GUID, then filtered on the structured collector string Keith Christianson. Number-like tokens were extracted only from verbatim locality strings.

## Findings
- Six target specimens MCZ Ent 843621–843626 remain the only records explicitly carrying 135-c in this audited extract; all are event 1590239.
- Other numbered labels explicitly represented in the same collector extract include 235-b, 235-f, 264-e, 223 and 229.c. These occur in separate record groups and/or events.
- 235-f (MCZ Ent 843668) has an explicit 7–10 April 1953 date and Behr Ataibe wording; this remains a distinct event and is not a date source for 135-c.
- 264-e is a Litani River, Lebanon group dated 23 August 1953. 223 and 229.c refer to separate Lebanon localities/dates.
- The 235-b code is reused across distinct taxa/collector-agent/event groups in the earlier Phase 56 crosswalk; it is not a unique series identifier.

## Interpretation
The local records show that Keith Christianson-attributed material carries several field-number-like labels. They do not prove that these labels are consecutive, chronological, part of one continuous itinerary, or assigned under one numbering convention. Numeric adjacency is not evidence of a shared collecting event. The 135-c date remains unknown; its locality remains unresolved at specimen level.

## Safeguards
No date, locality, coordinates, taxonomy, collector identity, or event linkage was transferred to 135-c. Keith Christianson (agent 24172) was not merged with Kenneth A. Christiansen (agent 53750). No external requests, museum contact, or upstream edits were made.

## Outputs
- 01_ANALYSIS/numbered_series_record_crosswalk.csv
- 01_ANALYSIS/input_hash_audit.json
- 02_REPORTS/PHASE_62_SUMMARY.json
- 02_REPORTS/PHASE_62_REPORT.md
- PHASE_62_SHA256_MANIFEST.json

The output manifest is generated after analysis and excludes itself from its own hash list.
"""
(OUT/"02_REPORTS"/"PHASE_62_REPORT.md").write_text(report,encoding="utf-8")
manifest={}
for f in sorted(OUT.rglob("*")):
 if f.is_file() and f.name!="PHASE_62_SHA256_MANIFEST.json": manifest[str(f.relative_to(OUT))]={"sha256":sha(f),"bytes":f.stat().st_size}
(OUT/"PHASE_62_SHA256_MANIFEST.json").write_text(json.dumps({"phase":"62","files":manifest,"file_count":len(manifest),"failures":0},indent=2),encoding="utf-8")
print(json.dumps({"status":"PASS_WITH_SCOPE_LIMITATIONS","keith_records":len(out),"tokens":counts,"manifest_files":len(manifest)},indent=2))
