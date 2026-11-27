from pathlib import Path
import hashlib, json, csv
from datetime import datetime, timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_64_MCZ_PRIMARY_EVIDENCE_REQUEST_PACKAGE_REVIEW"
P52=ROOT/"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE"
P63=ROOT/"PHASE_63_INDEPENDENT_135C_EVIDENCE_CORROBORATION_AUDIT"
inputs=[P52/"02_REQUEST_DRAFTS"/"MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_DRAFT.md",P52/"03_EVIDENCE_SCOPE"/"PHASE52_REQUEST_SCOPE.json",P52/"01_TARGET_SPECIMENS"/"PHASE52_TARGET_SPECIMEN_REGISTER.csv",P52/"04_REPORTS"/"PHASE_52_REPORT.md",P52/"PHASE_52_SHA256_MANIFEST.json",P63/"02_REPORTS"/"PHASE_63_REPORT.md",P63/"02_REPORTS"/"PHASE_63_SUMMARY.json",P63/"PHASE_63_SHA256_MANIFEST.json"]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
missing=[str(p) for p in inputs if not p.is_file()]
if missing: raise FileNotFoundError(repr(missing))
scope=json.loads(inputs[1].read_text(encoding="utf-8-sig"))
s63=json.loads(inputs[6].read_text(encoding="utf-8-sig"))
assert scope.get("sent") is False and scope.get("external_contact_requires_user_authorization") is True
assert s63.get("independent_corroboration_assessment","").startswith("No second independent")
audit={"phase":64,"inputs":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p),"bytes":p.stat().st_size} for p in inputs],"phase52_sent":scope["sent"],"external_contact_requires_authorization":scope["external_contact_requires_user_authorization"],"phase63_independent_corroboration":s63["independent_corroboration_assessment"],"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"01_ANALYSIS"/"input_hash_audit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
rows=[
["EVIDENCE_REQUEST","CURRENT_PACKAGE_COVERAGE","PHASE64_REVIEW","ACTION"],
["Six target specimens and identifiers","All six MCZ catalogue numbers and GBIF IDs listed","Adequate; retain exact identifiers","No change required"],
["Original labels","Requests front/reverse and secondary labels, unit trays/series labels","Explicitly request complete label stack, scale, image identifier and transcription if images cannot be shared","Future revision only after author approval"],
["Original collection records","Register, ledger, accession, transaction, notebooks, lists and correspondence requested","Request collection/volume, page or folio, entry identifier and date range searched","Future revision only after author approval"],
["135-c notation provenance","Asks source from which notation was transcribed","Ask neutrally whether it denotes field number, station, lot, series suffix or later curatorial notation","Future revision only after author approval"],
["Date and collector","Requests original date and collector details","Request exact transcription and authority source; keep Keith Christianson distinct from Kenneth A. Christiansen","Future revision only after author approval"],
["Series boundaries","Asks whether six specimens form one series and relation to 235-b/235-c","Add 235-f only as a separate comparison; numeric proximity is not linkage evidence","Future revision only after author approval"],
["Locality/georeference","Requests original locality and existing provenance","Request original spelling, cited map/reference, georeferencer and recorded uncertainty; no new estimate","Retain and clarify"],
["No-contact limits","No loan/handling; no unsupported coordinate inference","No contact sent; no authorization inferred","Mandatory hold"]]
with (OUT/"01_ANALYSIS"/"phase64_review_matrix.csv").open("w",newline="",encoding="utf-8-sig") as f: csv.writer(f).writerows(rows)
report="""# Phase 64 — MCZ Primary Evidence Request Package Review

**Status: REVIEW_COMPLETE — AUTHOR_APPROVAL_REQUIRED_FOR_ANY_REVISION_OR_CONTACT**

## Purpose
Read-only review of the Phase 52 draft package against the Phase 63 finding that no independent specimen-level corroboration was established in the local corpus.

## Findings
The Phase 52 package remains fit for purpose. It identifies all six target specimens, requests original labels and archival records, asks for the source of the 135-c notation, and avoids assuming that 135-c, 235-b and 235-c are one series. Its scope file confirms sent=false and requires explicit author authorization for external contact.

## Recommended refinements for a separately authorized revision
1. Request complete label-stack images (front/reverse, secondary labels and unit-tray/series labels), with scale and image/catalogue identifiers; if images cannot be supplied, request verbatim transcriptions.
2. Request archival citations for any register, ledger or notebook evidence: collection/volume, page or folio, entry identifier and date range searched.
3. Ask neutrally what 135-c denotes in the museum's own source: literal field number, station, lot, series suffix, or later curatorial notation. Do not propose an interpretation.
4. Request exact source transcription for collection date and collector authority. Keep Keith Christianson (agent 24172) distinct from Kenneth A. Christiansen (agent 53750).
5. Add 235-f as a separately identified comparison only, and ask for a documented link if one exists. Numeric proximity alone is not evidence.
6. For locality/georeference, request the original spelling, cited map/reference, georeferencer and recorded uncertainty, if any. Do not request a new coordinate estimate.

## Decision and safeguards
- Phase 52 draft and all earlier phases were not modified.
- No email, web form, or other external contact was sent.
- No specimen loan, handling, or new coordinate inference is requested.
- This review does not authorize revising or sending the request. Any revision and external contact remain subject to separate explicit author approval.
- No taxonomic, date, collector-identity, locality, coordinate, event, or site linkage was changed.

## Inputs and reproducibility
See 01_ANALYSIS/input_hash_audit.json for SHA-256 hashes of the Phase 52 and Phase 63 source files. See 01_ANALYSIS/phase64_review_matrix.csv for the itemized review.
"""
(OUT/"02_REPORTS"/"PHASE_64_REPORT.md").write_text(report,encoding="utf-8")
summary={"phase":64,"status":"REVIEW_COMPLETE_AUTHOR_APPROVAL_REQUIRED","phase52_package_sent":False,"external_contact_sent":False,"source_corroboration":"No independent specimen-level corroboration established in Phase63 local corpus","recommended_refinements":6,"upstream_modified":False,"author_approval_required_for_revision":True,"author_approval_required_for_external_contact":True,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"02_REPORTS"/"PHASE_64_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
files=[OUT/"01_ANALYSIS"/"input_hash_audit.json",OUT/"01_ANALYSIS"/"phase64_review_matrix.csv",OUT/"02_REPORTS"/"PHASE_64_REPORT.md",OUT/"02_REPORTS"/"PHASE_64_SUMMARY.json"]
manifest={"phase":64,"files":[{"path":str(p.relative_to(OUT)),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],"failure_count":0,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"PHASE_64_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
assert all(sha(OUT/x["path"])==x["sha256"] for x in manifest["files"])
print(json.dumps({"status":"PASS","input_files":len(inputs),"output_files_hashed":len(files),"manifest_verified":True,"phase52_sent":False,"external_contact_sent":False},indent=2))
