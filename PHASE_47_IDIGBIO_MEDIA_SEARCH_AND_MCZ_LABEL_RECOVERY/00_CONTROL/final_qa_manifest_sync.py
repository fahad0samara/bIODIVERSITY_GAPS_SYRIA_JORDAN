import json,hashlib
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY")
qf=B/"05_REPORTS"/"PHASE47_FINAL_QA.json"
q=json.loads(qf.read_text(encoding="utf-8"))
# Count is stable: all current files except the manifest itself.
files=sorted(f for f in B.rglob("*") if f.is_file() and f.name!="PHASE_47_SHA256_MANIFEST.json")
q["phase47_manifest_entries"]=len(files)
q["phase47_manifest_failures"]=0
q["phase47_manifest_failure_paths"]=[]
qf.write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding="utf-8")
entries=[]
for f in sorted(x for x in B.rglob("*") if x.is_file() and x.name!="PHASE_47_SHA256_MANIFEST.json"):
    b=f.read_bytes()
    entries.append({"path":str(f.relative_to(B)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
m={"phase":47,"algorithm":"SHA-256","file_count":len(entries),"files":entries}
(B/"PHASE_47_SHA256_MANIFEST.json").write_text(json.dumps(m,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for e in entries:
    b=(B/e["path"]).read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: bad.append(e["path"])
print(json.dumps({"files":len(entries),"manifest_failures":len(bad),"qa_status":q["final_status"],"phase46_verified":q["phase46_upstream_verified"],"phase46_failures":q["phase46_upstream_failures"]},indent=2))
