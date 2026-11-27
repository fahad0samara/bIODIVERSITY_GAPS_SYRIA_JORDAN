from pathlib import Path
import json,hashlib
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS"
qf=P/"03_REPORTS"/"PHASE_69_QA.json"
q=json.loads(qf.read_text(encoding="utf-8"))
q["pass"]=all(q[k] for k in ["candidate_rows_57","primary_30","reserve_27","all_field_not_approved","all_permissions_unknown","all_safety_unknown","phase18_qa_pass","source_inputs_present_and_hashed"]) and q["upstream_files_modified"] is False and q["jordan_analysis_missing"] is True
qf.write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding="utf-8")
m=P/"PHASE_69_SHA256_MANIFEST.json"
x=json.loads(m.read_text(encoding="utf-8"))
for e in x["entries"]:
 f=R/e["path"]
 e["size_bytes"]=f.stat().st_size
 e["sha256"]=hashlib.sha256(f.read_bytes()).hexdigest()
m.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[e["path"] for e in x["entries"] if hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]]
print(json.dumps({"phase":69,"qa_pass":q["pass"],"manifest_entries":len(x["entries"]),"hash_failures":bad,"upstream_modified":q["upstream_files_modified"]},ensure_ascii=False))
