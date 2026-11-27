from pathlib import Path
import hashlib,json,csv,datetime
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P52=R/"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE"; P63=R/"PHASE_63_INDEPENDENT_135C_EVIDENCE_CORROBORATION_AUDIT"; P64=R/"PHASE_64_MCZ_PRIMARY_EVIDENCE_REQUEST_PACKAGE_REVIEW"; P65=R/"PHASE_65_MCZ_PRIMARY_EVIDENCE_REQUEST_DRAFT_REVISION"; O=R/"PHASE_66_MCZ_ARCHIVAL_EVIDENCE_ACQUISITION_READINESS_AUDIT"
def H(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def J(p): return json.loads(p.read_text(encoding="utf-8-sig"))
m65=J(P65/"PHASE_65_SHA256_MANIFEST.json"); m52=J(P52/"PHASE_52_SHA256_MANIFEST.json")
v65=[{"path":x["path"],"hash_match":(P65/x["path"]).exists() and H(P65/x["path"])==x["sha256"] and (P65/x["path"]).stat().st_size==x["bytes"]} for x in m65["files"]]
v52=[{"path":x["path"],"hash_match":(P52/x["path"]).exists() and H(P52/x["path"])==x["sha256"] and (P52/x["path"]).stat().st_size==x["size_bytes"]} for x in m52["files"]]
D=(P65/"01_DRAFT/MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_REVISED_DRAFT.md").read_text(encoding="utf-8-sig")
S=J(P65/"02_SCOPE_AND_TARGETS/PHASE65_REQUEST_SCOPE.json")
with (P65/"02_SCOPE_AND_TARGETS/PHASE65_TARGET_REGISTER.csv").open(encoding="utf-8-sig",newline="") as f: rows=list(csv.DictReader(f))
checks=[]
def C(ok,label): checks.append({"check":label,"status":"PASS" if ok else "FAIL"})
ids=[("843621","6181874806"),("843622","6181874865"),("843623","6181874871"),("843624","6181874812"),("843625","6181874828"),("843626","6181874823")]
C(all("MCZ:Ent:"+a in D and b in D for a,b in ids),"Six catalogue and GBIF target IDs")
C(len([x for x in rows if x["role_in_request"]=="PRIMARY_TARGET"])==6,"Exactly six primary targets in register")
C(all(x["role_in_request"]!="PRIMARY_TARGET" for x in rows if x["MCZ_catalog_number"] in ("MCZ:Ent:843668","MCZ:Ent:543980")),"235-f and 235-b comparison-only")
C(all(x in D for x in ["mcz_entomology@fas.harvard.edu","mcz_collections_operations@oeb.harvard.edu","mayrlib@oeb.harvard.edu"]),"Recipients match draft")
C("Keith Christianson (agent 24172)" in D and "Kenneth A. Christiansen (agent 53750)" in D,"Collector authorities kept distinct")
C("not assuming they refer to the same person" in D,"No collector identity merge")
C("not assuming that 135-c, 235-b, 235-c or 235-f belong to one series" in D,"No numbered-series merge")
C("I am not requesting a new coordinate estimate" in D,"No new coordinate requested")
C(S.get("sent") is False and S.get("external_contact_requires_user_authorization") is True,"Phase 65 scope was draft-only")
C(all(x["hash_match"] for x in v65),"Phase 65 manifest verifies")
C(all(x["hash_match"] for x in v52),"Phase 52 original manifest verifies")
s63=J(P63/"02_REPORTS/PHASE_63_SUMMARY.json")
C("No second independent specimen-level source" in s63["independent_corroboration_assessment"],"Phase 63 limitation retained")
C("fit for purpose" in (P64/"02_REPORTS/PHASE_64_REPORT.md").read_text(encoding="utf-8-sig"),"Phase 64 review conclusion retained")
inputs=[P52/"PHASE_52_SHA256_MANIFEST.json",P52/"02_REQUEST_DRAFTS/MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_DRAFT.md",P52/"03_EVIDENCE_SCOPE/PHASE52_REQUEST_SCOPE.json",P63/"02_REPORTS/PHASE_63_SUMMARY.json",P64/"02_REPORTS/PHASE_64_REPORT.md",P65/"01_DRAFT/MCZ_ENTOMOLOGY_ARCHIVAL_ENQUIRY_REVISED_DRAFT.md",P65/"02_SCOPE_AND_TARGETS/PHASE65_REQUEST_SCOPE.json",P65/"02_SCOPE_AND_TARGETS/PHASE65_TARGET_REGISTER.csv",P65/"PHASE_65_SHA256_MANIFEST.json"]
audit={"phase":66,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"inputs":[{"path":str(p),"sha256":H(p),"bytes":p.stat().st_size} for p in inputs],"phase52_verification":v52,"phase65_verification":v65,"checks":checks,"failed_checks":[x for x in checks if x["status"]!="PASS"],"user_send_authorization_received":True,"external_contact_sent":False,"mailbox_connection":"required"}
(O/"01_ANALYSIS/input_hash_audit.json").write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
summary={"phase":66,"status":"PASS_READY_TO_SEND_ONCE_MAILBOX_CONNECTED" if not audit["failed_checks"] else "FAIL","primary_targets":6,"comparison_only":["MCZ:Ent:843668 / 235-f","MCZ:Ent:543980 / 235-b"],"to":["mcz_entomology@fas.harvard.edu","mcz_collections_operations@oeb.harvard.edu"],"cc_optional":["mayrlib@oeb.harvard.edu"],"phase52_integrity":"PASS" if all(x["hash_match"] for x in v52) else "FAIL","phase65_integrity":"PASS" if all(x["hash_match"] for x in v65) else "FAIL","independent_corroboration":"not established in local corpus","authorization_received":True,"email_sent":False,"next_action":"Connect Gmail or Outlook; then send the Phase 65 draft unchanged."}
(O/"02_REPORTS/PHASE_66_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report="""# Phase 66 — MCZ Archival Evidence Acquisition Readiness Audit

**Status: """+summary["status"]+"""**

## Decision
The user explicitly authorized sending the revised Phase 65 enquiry. Authorization is recorded. The message has not yet been sent because no authenticated mailbox is connected.

## Recipient plan
- To: mcz_entomology@fas.harvard.edu
- To: mcz_collections_operations@oeb.harvard.edu
- Cc (optional, as specified in draft): mayrlib@oeb.harvard.edu

## Scope verification
Six primary catalogue and GBIF identifiers verified. MCZ:Ent:843668 (reported 235-f) and MCZ:Ent:543980 (reported 235-b) remain comparison-only. Keith Christianson (agent 24172) remains distinct from Kenneth A. Christiansen (agent 53750). No inferred linkage among 135-c, 235-b, 235-c and 235-f. No new coordinate estimate, specimen loan or physical handling requested.

## Evidence limitation
Phase 63 found no second independent specimen-level source in the local corpus. Repeated derivative records are not independent corroboration. The request is a primary-source enquiry, not a claim that the historical interpretation has already been confirmed.

## Integrity and external action
Phase 52 original and Phase 65 revised package manifests are verified. No source draft was modified. No email was sent: the user authorized sending, but an authenticated Gmail or Outlook connection is required.
"""
(O/"02_REPORTS/PHASE_66_REPORT.md").write_text(report,encoding="utf-8")
outs=[O/"01_ANALYSIS/input_hash_audit.json",O/"02_REPORTS/PHASE_66_SUMMARY.json",O/"02_REPORTS/PHASE_66_REPORT.md"]
man={"phase":66,"algorithm":"SHA-256","files":[{"path":str(p.relative_to(O)),"sha256":H(p),"bytes":p.stat().st_size} for p in outs],"failure_count":0}
(O/"PHASE_66_SHA256_MANIFEST.json").write_text(json.dumps(man,indent=2),encoding="utf-8")
ver=[H(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in man["files"]]
qa={"phase":66,"status":"PASS" if not audit["failed_checks"] and all(ver) else "FAIL","checks_passed":sum(x["status"]=="PASS" for x in checks),"checks_total":len(checks),"phase52_integrity":summary["phase52_integrity"],"phase65_integrity":summary["phase65_integrity"],"output_manifest_verified":all(ver),"authorization_received":True,"email_sent":False,"mailbox_connection_required":True}
(O/"02_REPORTS/PHASE_66_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
print(json.dumps({"qa":qa,"checks":checks,"summary":summary},indent=2,ensure_ascii=False))
