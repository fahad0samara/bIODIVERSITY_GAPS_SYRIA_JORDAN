from pathlib import Path
import hashlib,json
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_65_MCZ_PRIMARY_EVIDENCE_REQUEST_DRAFT_REVISION"
P52=ROOT/"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE"
P63=ROOT/"PHASE_63_INDEPENDENT_135C_EVIDENCE_CORROBORATION_AUDIT"
P64=ROOT/"PHASE_64_MCZ_PRIMARY_EVIDENCE_REQUEST_PACKAGE_REVIEW"
inputs=[P52/"02_REQUEST_DRAFTS"/"MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_DRAFT.md",P52/"03_EVIDENCE_SCOPE"/"PHASE52_REQUEST_SCOPE.json",P52/"01_TARGET_SPECIMENS"/"PHASE52_TARGET_SPECIMEN_REGISTER.csv",P63/"02_REPORTS"/"PHASE_63_SUMMARY.json",P64/"02_REPORTS"/"PHASE_64_REPORT.md",P64/"PHASE_64_SHA256_MANIFEST.json"]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
missing=[str(p) for p in inputs if not p.is_file()]
if missing: raise FileNotFoundError(repr(missing))
scope=json.loads(inputs[1].read_text(encoding="utf-8-sig"))
assert scope["sent"] is False and scope["external_contact_requires_user_authorization"] is True
newscope=json.loads((OUT/"02_SCOPE_AND_TARGETS"/"PHASE65_REQUEST_SCOPE.json").read_text(encoding="utf-8-sig"))
assert newscope["sent"] is False and newscope["external_contact_requires_user_authorization"] is True
draft=OUT/"01_DRAFT"/"MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_REVISED_DRAFT.md"
txt=draft.read_text(encoding="utf-8")
required=["MCZ:Ent:843621","MCZ:Ent:843626","135-c","235-b","235-c","235-f","Keith Christianson","Kenneth A. Christiansen","new coordinate estimate","not requesting specimen loans"]
missing_terms=[x for x in required if x.lower() not in txt.lower()]
if missing_terms: raise AssertionError("Draft missing required terms: "+repr(missing_terms))
audit={"phase":65,"input_hashes":[{"path":str(p.relative_to(ROOT)),"sha256":sha(p),"bytes":p.stat().st_size} for p in inputs],"phase52_original_sent":False,"revised_draft_sent":False,"external_contact_sent":False,"upstream_modified":False,"required_terms_verified":required,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"03_REPORTS"/"PHASE65_INPUT_HASH_AUDIT.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
report="""# Phase 65 — Revised MCZ Primary Evidence Enquiry Draft

**Status: DRAFT_CREATED_AND_QA_PASS — NOT SENT**

## Deliverable
A revised, separate draft has been prepared in 01_DRAFT/MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_REVISED_DRAFT.md. The Phase 52 original remains untouched.

## Improvements
- Requests complete label stacks, reverse/secondary and tray/series labels, scale, image identifiers, or verbatim transcriptions.
- Requests precise archival citations: repository/collection, series, volume/notebook, page/folio, entry identifier and search scope.
- Asks neutrally what 135-c denotes and preserves the original transcription rather than suggesting an interpretation.
- Requests documentary support for collector identity, date, locality and georeferencing provenance.
- Keeps Keith Christianson (agent 24172) separate from Kenneth A. Christiansen (agent 53750).
- Treats 235-b, 235-c and 235-f as separate comparison entities; numeric proximity is not treated as linkage.
- Includes MCZ:Ent:843668 / reported 235-f as a comparison only, not as a target or inferred common event.

## Controls
- No external email or web form was sent.
- Recipient details are included for later author review only.
- No specimen loan, physical handling or new coordinate estimate is requested.
- No previous phase or source draft was modified.
- Sending remains blocked pending separate explicit user authorization.

## QA
Required target identifiers and safeguards were checked by the phase script. Input SHA-256 hashes are in PHASE65_INPUT_HASH_AUDIT.json; output hashes are in PHASE_65_SHA256_MANIFEST.json.
"""
(OUT/"03_REPORTS"/"PHASE_65_REPORT.md").write_text(report,encoding="utf-8")
summary={"phase":65,"status":"DRAFT_CREATED_QA_PASS_NOT_SENT","revised_draft_created":True,"phase52_original_modified":False,"phase52_original_sent":False,"external_contact_sent":False,"primary_target_count":6,"comparison_only":["MCZ:Ent:843668 / 235-f","MCZ:Ent:543980 / 235-b","published 235-c Patapius series"],"collector_identity_crosswalk_created":False,"author_approval_required_for_external_contact":True,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"03_REPORTS"/"PHASE_65_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
files=[OUT/"01_DRAFT"/"MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_REVISED_DRAFT.md",OUT/"02_SCOPE_AND_TARGETS"/"PHASE65_REQUEST_SCOPE.json",OUT/"02_SCOPE_AND_TARGETS"/"PHASE65_TARGET_REGISTER.csv",OUT/"03_REPORTS"/"PHASE65_INPUT_HASH_AUDIT.json",OUT/"03_REPORTS"/"PHASE_65_REPORT.md",OUT/"03_REPORTS"/"PHASE_65_SUMMARY.json"]
manifest={"phase":65,"files":[{"path":str(p.relative_to(OUT)),"sha256":sha(p),"bytes":p.stat().st_size} for p in files],"failure_count":0,"created_utc":datetime.now(timezone.utc).isoformat()}
(OUT/"PHASE_65_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
assert all(sha(OUT/x["path"])==x["sha256"] for x in manifest["files"])
print(json.dumps({"status":"PASS","input_files":len(inputs),"output_files_hashed":len(files),"manifest_verified":True,"phase52_original_modified":False,"external_contact_sent":False,"draft_qa":"PASS"},indent=2))
