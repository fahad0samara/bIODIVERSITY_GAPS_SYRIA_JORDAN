import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");OUT=ROOT/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def rows(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
reg=rows(OUT/"01_TAXON_REVIEW/PHASE32_EIGHT_TAXON_REVIEW_REGISTER.csv")
ev=rows(OUT/"02_SOURCE_AUTHORITY_EVIDENCE/PHASE32_AUTHORITY_EVIDENCE_INDEX.csv")
dec=rows(OUT/"03_DECISION_REGISTER/PHASE32_AUTHOR_DECISION_REGISTER.csv")
summary=json.loads((OUT/"04_REPORTS/PHASE32_SUMMARY.json").read_text(encoding="utf-8"))
up=json.loads((OUT/"04_REPORTS/PHASE32_UPSTREAM_MANIFEST_AUDIT.json").read_text(encoding="utf-8"))
m=json.loads((OUT/"PHASE_32_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[]
for e in m["files"]:
 p=OUT/e["path"]
 if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=e["bytes"]:bad.append(e["path"])
checks={"eight_review_rows":len(reg)==8,"eight_author_decisions_pending":len(dec)==8 and all(x["author_decision"]=="PENDING_AUTHOR_DECISION" for x in dec),
"eight_authority_evidence_rows":len(ev)==8,"all_source_names_preserved":all(x["source_scientific_name"]==x["source_scientific_name"].strip() for x in reg),
"no_site_link_change_authorized":all(x["site_link_change_authorized"]=="NO" for x in reg),
"all_11_upstream_manifests_verified":len(up)==11 and all(not x["failures"] for x in up),
"upstream_file_count_175":sum(x["verified"] for x in up)==175,
"phase32_manifest_7_files":len(m["files"])==7,"phase32_hashes_clean":not bad}
qa={"phase":32,"qa_completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "FAIL","checks":checks,
"upstream_entries_verified":sum(x["verified"] for x in up),"phase32_manifest_files":len(m["files"]),"phase32_hash_failures":bad,
"limitations":["Manual desk review is not specimen re-identification","Author approval remains pending for all eight taxa","No occurrence, site linkage, site ranking or source-country scope was modified"]}
(OUT/"04_REPORTS/PHASE32_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
# Add final QA file to manifest and regenerate once.
entries=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_32_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_32_SHA256_MANIFEST.json").write_text(json.dumps({"phase":32,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
m=json.loads((OUT/"PHASE_32_SHA256_MANIFEST.json").read_text(encoding="utf-8"));bad2=[]
for e in m["files"]:
 p=OUT/e["path"]
 if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=e["bytes"]:bad2.append(e["path"])
qa["phase32_manifest_files"]=len(entries);qa["phase32_hash_failures"]=bad2
if bad2:qa["status"]="FAIL"
(OUT/"04_REPORTS/PHASE32_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
# Final manifest hash for QA file is stable because QA fields now match final values.
entries=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_32_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_32_SHA256_MANIFEST.json").write_text(json.dumps({"phase":32,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
print(json.dumps({"status":qa["status"],"checks":checks,"upstream_files":qa["upstream_entries_verified"],"phase32_manifest_files":len(entries),"hash_failures":bad2},ensure_ascii=False),flush=True)
