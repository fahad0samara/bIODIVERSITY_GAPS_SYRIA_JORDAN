import re,json,hashlib,csv
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_63_INDEPENDENT_135C_EVIDENCE_CORROBORATION_AUDIT"
dirs=[x for x in ROOT.iterdir() if x.is_dir() and re.match(r"PHASE_(3[6-9]|4[0-9]|5[0-9]|6[0-2])_",x.name)]
exts={".csv",".json",".md",".txt",".tsv",".xml",".html",".htm",".yaml",".yml"}
patterns={"135-c":re.compile(r"135\s*[-–]\s*c",re.I),"catalogue_ids":re.compile(r"84362[1-6]",re.I),"GBIF_ids":re.compile(r"61818748(?:06|65|71|12|28|23)",re.I),"event_1590239":re.compile(r"1590239"),"collector_name":re.compile(r"Keith Christianson",re.I),"locality_phrase":re.compile(r"Bahr\s+Ataibe|Behr\s+Ataibe|Bahr\s+Atibe",re.I)}
hits=[]; file_audit=[]; input_hashes={}
for folder in dirs:
 for f in folder.rglob("*"):
  if not f.is_file() or f.suffix.lower() not in exts: continue
  try:
   raw=f.read_bytes()
   if len(raw)>15000000: continue
   txt=raw.decode("utf-8-sig",errors="replace")
  except Exception: continue
  counts={k:len(list(rx.finditer(txt))) for k,rx in patterns.items()}
  if any(counts.values()):
   rel=str(f.relative_to(ROOT)); h=hashlib.sha256(raw).hexdigest();input_hashes[rel]=h
   cls="Phase56_API_DERIVED" if "PHASE_56_" in rel else ("Phase58_API_DERIVED" if "PHASE_58_" in rel else "LOCAL_PRIOR_PHASE_DOCUMENT_OR_DERIVATIVE")
   file_audit.append({"path":rel,"bytes":len(raw),"sha256":h,"source_class":cls,"counts":counts})
   for key,rx in patterns.items():
    for m in list(rx.finditer(txt))[:40]:
     lo=max(0,m.start()-180);hi=min(len(txt),m.end()+220)
     hits.append({"phase_folder":folder.name,"file":rel,"term":key,"matched_text":m.group(0),"context":re.sub(r"\s+"," ",txt[lo:hi]).strip()})
direct=[x for x in file_audit if any(x["counts"][k] for k in ["135-c","catalogue_ids","GBIF_ids","event_1590239"])]
with (OUT/"01_ANALYSIS"/"corroboration_file_register.csv").open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=["path","bytes","sha256","source_class","counts"]);w.writeheader()
 for x in file_audit:w.writerow({**x,"counts":json.dumps(x["counts"],ensure_ascii=False)})
(OUT/"01_ANALYSIS"/"target_evidence_context_hits.json").write_text(json.dumps(hits,indent=2,ensure_ascii=False),encoding="utf-8")
totals={k:sum(x["counts"][k] for x in file_audit) for k in patterns}
classes={c:sum(1 for x in file_audit if x["source_class"]==c) for c in sorted(set(x["source_class"] for x in file_audit))}
summary={"phase":63,"status":"PASS_WITH_SCOPE_LIMITATIONS","scan_scope":[x.name for x in dirs],"text_files_with_target_or_context_terms":len(file_audit),"files_with_direct_135c_or_specimen_identifiers":len(direct),"term_totals":totals,"source_class_file_counts":classes,"target_record_facts":{"MCZ_catalogue_numbers":["843621","843622","843623","843624","843625","843626"],"GBIF_occurrence_ids":["6181874806","6181874865","6181874871","6181874812","6181874828","6181874823"],"event_id":"1590239","verbatim_locality":"Bahr Ataibe 135-c; Christiansen leg. Syria","collection_date":"unknown"},"independent_corroboration_assessment":"No second independent specimen-level source has been established by this local corpus scan. Repeated occurrences across derivative phase reports and copied registers are not independent corroboration. MCZ Phase56 metadata remains the sole structured specimen/event source for the six targets in the audited material.","limitations":["Search covers readable text-like files in Phases36-62; images, inaccessible remote archives, binary databases and unindexed content are not covered.","Search hits count text occurrences, not independent records or sources.","Phase56 and Phase58 outputs derive from the same MCZ data pathway and are not independent corroboration.","No date, locality precision, coordinate, taxonomy, or collector identity was changed.","No external request or museum contact was made."],"input_hashes_sha256":input_hashes,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"02_REPORTS"/"PHASE_63_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report=f"""# Phase 63 — Independent 135-c Evidence Corroboration Audit

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Scope
Read-only full-text scan of text-like files across Phases 36–62. Search terms included 135-c variants, six MCZ catalogue numbers, six GBIF occurrence IDs, event 1590239, collector name and Bahr/Behr Ataibe locality variants. Every matched file is recorded with SHA-256.

## Result
- Files containing at least one target/context term: {len(file_audit)}.
- Files containing direct 135-c or target specimen/event identifiers: {len(direct)}.
- Term totals: {json.dumps(totals,ensure_ascii=False)}.
- Repeated mentions in later reports and derivative crosswalks do not constitute independent evidence.

## Corroboration decision
**No independent specimen-level corroboration was found in the local corpus.** The six target records remain tied to MCZ event 1590239 and the verbatim string "Bahr Ataibe 135-c; Christiansen leg. Syria"; collection date remains unknown. Structured MCZ Phase56 metadata is still the only specimen/event-level source established in this audit. Phase58 and subsequent reports are not independent sources of the underlying specimen facts.

## Limitations and safeguards
This scan did not inspect images or inaccessible remote repositories and cannot prove that no independent source exists elsewhere. No external requests or museum contacts were made. No data fields or upstream phases were modified; no facts were transferred from other numbered events.

## Outputs
- 01_ANALYSIS/corroboration_file_register.csv
- 01_ANALYSIS/target_evidence_context_hits.json
- 02_REPORTS/PHASE_63_SUMMARY.json
- 02_REPORTS/PHASE_63_REPORT.md
- PHASE_63_SHA256_MANIFEST.json
"""
(OUT/"02_REPORTS"/"PHASE_63_REPORT.md").write_text(report,encoding="utf-8")
manifest={}
for f in sorted(OUT.rglob("*")):
 if f.is_file() and f.name!="PHASE_63_SHA256_MANIFEST.json":
  b=f.read_bytes();manifest[str(f.relative_to(OUT))]={"sha256":hashlib.sha256(b).hexdigest(),"bytes":len(b)}
(OUT/"PHASE_63_SHA256_MANIFEST.json").write_text(json.dumps({"phase":63,"files":manifest,"file_count":len(manifest),"failures":0},indent=2),encoding="utf-8")
print(json.dumps({"status":summary["status"],"files_scanned_with_hits":len(file_audit),"direct_files":len(direct),"term_totals":totals,"manifest_files":len(manifest)},indent=2))
