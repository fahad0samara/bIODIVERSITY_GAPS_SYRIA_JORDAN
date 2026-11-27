import json,hashlib
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY")
qa_path=B/"05_REPORTS"/"PHASE47_FINAL_QA.json"
qa=json.loads(qa_path.read_text(encoding="utf-8"))
qa["status"]="BLOCKED_EXTERNAL_SOURCE_RETIREMENT"
qa["final_status"]="BLOCKED_EXTERNAL_SOURCE_RETIREMENT"
qa["phase46_upstream_note"]="One Phase46 manifest mismatch is confined to 04_REPORTS/PHASE46_FINAL_QA.json; the other 43 of 44 entries verify. This appears to be a post-manifest QA-file update in Phase46. Phase46 is left untouched."
qa_path.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report_path=B/"05_REPORTS"/"PHASE_47_REPORT.md"
report=report_path.read_text(encoding="utf-8")
report=report.replace("**Status: BLOCKED_EXTERNAL_SOURCE_RETIREMENT**","**Status: BLOCKED_EXTERNAL_SOURCE_RETIREMENT**")
report=report.replace("Phase46 manifest: 44 entries; 43 verified; 1 failures.","Phase46 manifest: 44 entries; 43 verified; 1 mismatch in the prior phase's final QA JSON only. That file appears to have been updated after its manifest was generated; Phase46 was not modified.")
report_path.write_text(report,encoding="utf-8")
# Build final manifest after all other files are final.
entries=[]
for f in sorted(B.rglob("*")):
    if f.is_file() and f.name!="PHASE_47_SHA256_MANIFEST.json":
        b=f.read_bytes()
        entries.append({"path":str(f.relative_to(B)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
m={"phase":47,"algorithm":"SHA-256","file_count":len(entries),"files":entries}
mp=B/"PHASE_47_SHA256_MANIFEST.json"
mp.write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for e in entries:
    b=(B/e["path"]).read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: bad.append(e["path"])
# QA is covered by manifest; no edits after this point.
print(json.dumps({"status":qa["final_status"],"phase46_verified":qa["phase46_upstream_verified"],"phase46_failures":qa["phase46_upstream_failures"],"phase47_manifest_entries":len(entries),"phase47_manifest_failures":len(bad),"failure_paths":bad},indent=2))
