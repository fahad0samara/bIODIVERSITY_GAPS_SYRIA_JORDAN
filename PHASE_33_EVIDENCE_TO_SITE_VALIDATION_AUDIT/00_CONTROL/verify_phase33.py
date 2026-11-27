import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def rows(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
site=rows(O/"01_SITE_EVIDENCE_AUDIT/PHASE33_57_SITE_EVIDENCE_LEDGER.csv")
claims=rows(O/"02_SOURCE_CLAIM_AUDIT/PHASE33_SOURCE_CLAIM_TO_SITE_LINK_AUDIT.csv")
quality=rows(O/"03_GBIF_RECORD_QUALITY/PHASE33_GBIF_OCCURRENCE_QUALITY_FLAGS.csv")
source=rows(R/"PHASE_29_TAXONOMIC_DECISION_INTEGRATION/02_SITE_LINKAGE_REASSESSMENT/PHASE29_TAXON_TO_CANDIDATE_SITE_LINKS.csv")
base=rows(R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv")
g=json.loads((O/"03_GBIF_RECORD_QUALITY/PHASE33_GLOBAL_GBIF_QUALITY_SUMMARY.json").read_text())
up=json.loads((O/"04_REPORTS/PHASE33_UPSTREAM_MANIFEST_AUDIT.json").read_text())
checks={"57_site_rows":len(site)==57,"57_unique_candidate_ids":len({x["candidate_id"] for x in site})==57,
"all_phase13_candidate_ids_preserved":{x["candidate_id"] for x in site}=={x["candidate_id"] for x in base},
"all_32_phase29_links_contextualised":len(claims)>=len(source) and {x["candidate_id"] for x in claims}.issubset({x["candidate_id"] for x in site}),
"8495_occurrence_quality_rows":len(quality)==8495,"gbif_ids_unique_in_link_extract":g["unique_gbif_ids"]==g["phase20_occurrence_link_rows"],
"all_7_upstream_manifests_clean":len(up)==7 and all(not x["failures"] and x["entries"]==x["verified"] for x in up),
"no_site_authorisation_inferred":all(x["phase18_field_authorisation"]=="NOT_APPROVED" for x in site),
"phase32_decisions_remain_pending":g["phase32_taxa_pending_author_decision"]==8}
qa={"phase":33,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "FAIL","checks":checks,
"upstream_manifest_files_verified":sum(x["verified"] for x in up),"phase33_hash_failures":[],"limitations":["No coordinates in Phase20 occurrence extract; spatial linkage not independently recomputed","Source-level claims are contextual, not assumed taxon-specific","No abundance, current occupancy, field permission or safety clearance inferred"]}
(O/"04_REPORTS/PHASE33_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
def manifest():
 es=[]
 for p in sorted(O.rglob("*")):
  if p.is_file() and p.name!="PHASE_33_SHA256_MANIFEST.json":es.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (O/"PHASE_33_SHA256_MANIFEST.json").write_text(json.dumps({"phase":33,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(es),"files":es},indent=2),encoding="utf-8")
 return es
es=manifest();bad=[e["path"] for e in es if sha(O/e["path"])!=e["sha256"]]
qa["phase33_manifest_files"]=len(es);qa["phase33_hash_failures"]=bad
if bad:qa["status"]="FAIL"
(O/"04_REPORTS/PHASE33_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
es=manifest();bad=[e["path"] for e in es if sha(O/e["path"])!=e["sha256"]]
print(json.dumps({"status":qa["status"],"checks":checks,"upstream_verified":qa["upstream_manifest_files_verified"],"manifest_files":len(es),"hash_failures":bad},ensure_ascii=False),flush=True)
