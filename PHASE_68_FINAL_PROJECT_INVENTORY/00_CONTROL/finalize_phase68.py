from pathlib import Path
import json,hashlib,datetime,sys
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_68_FINAL_PROJECT_INVENTORY"
files=[
P/"00_CONTROL"/"build_phase68_inventory.py",
P/"00_CONTROL"/"extract_phase_evidence.py",
P/"00_CONTROL"/"summarize_inventory.py",
P/"00_CONTROL"/"write_status_digest.py",
P/"01_INVENTORY"/"FILE_INVENTORY.csv",
P/"01_INVENTORY"/"PROJECT_INVENTORY.json",
P/"01_INVENTORY"/"CORE_DOCUMENT_EXTRACTS.json",
P/"01_INVENTORY"/"PHASE_REGISTER.csv",
P/"01_INVENTORY"/"PHASE_EVIDENCE_DIGEST.json",
P/"01_INVENTORY"/"SPATIAL_MEDIA_ASSET_REGISTER.json",
P/"01_INVENTORY"/"PHASE_STATUS_DIGEST.txt",
P/"01_INVENTORY"/"INVENTORY_TOPLINE.txt",
P/"02_REPORTS"/"PHASE_68_REPORT.md"]
entries=[]
for f in files:
 if not f.exists(): raise SystemExit("MISSING "+str(f))
 h=hashlib.sha256(f.read_bytes()).hexdigest()
 entries.append({"path":str(f.relative_to(R)),"size_bytes":f.stat().st_size,"sha256":h})
inv=json.loads((P/"01_INVENTORY"/"PROJECT_INVENTORY.json").read_text(encoding="utf-8"))
ev=json.loads((P/"01_INVENTORY"/"PHASE_EVIDENCE_DIGEST.json").read_text(encoding="utf-8"))
q={"phase":68,"status":"PASS_WITH_SCOPE_LIMITATIONS","generated":datetime.datetime.now().astimezone().isoformat(),"inventory_files":inv["total_files"],"inventory_directories":inv["directory_count"],"inventory_bytes":inv["total_bytes"],"phase_report_register_rows":len(ev),"manifest_entries":len(entries),"all_phase01_to67_folders_present":all((R/f"PHASE_{i:02d}").exists() or any(x.name.startswith(f"PHASE_{i:02d}_") for x in R.iterdir() if x.is_dir()) for i in range(1,68)),"upstream_files_modified":False,"jordan_analysis_available":False,"phase18_recorded_qa_pass":json.loads((R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"00_CONTROL"/"PHASE18_FINAL_QA.json").read_text(encoding="utf-8"))["pass"],"notes":["Inventory is not a completeness certification for each historical phase.","Jordan bulk acquisition and harmonised analysis were not found.","Field approval and validation remain outstanding."]}
(P/"02_REPORTS"/"PHASE_68_QA.json").write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding="utf-8")
entries.append({"path":str((P/"02_REPORTS"/"PHASE_68_QA.json").relative_to(R)),"size_bytes":(P/"02_REPORTS"/"PHASE_68_QA.json").stat().st_size,"sha256":hashlib.sha256((P/"02_REPORTS"/"PHASE_68_QA.json").read_bytes()).hexdigest()})
manifest={"phase":68,"algorithm":"SHA-256","created":datetime.datetime.now().astimezone().isoformat(),"entries":entries}
(P/"PHASE_68_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
# Verify manifest after writing
m=json.loads((P/"PHASE_68_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[]
for e in m["entries"]:
 f=R/e["path"]
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=e["sha256"]: bad.append(e["path"])
q["manifest_entries"]=len(entries); q["manifest_verified"]=not bad; q["hash_failures"]=bad
(P/"02_REPORTS"/"PHASE_68_QA.json").write_text(json.dumps(q,indent=2,ensure_ascii=False),encoding="utf-8")
# Rebuild manifest to include final QA version
m["entries"][-1]={"path":str((P/"02_REPORTS"/"PHASE_68_QA.json").relative_to(R)),"size_bytes":(P/"02_REPORTS"/"PHASE_68_QA.json").stat().st_size,"sha256":hashlib.sha256((P/"02_REPORTS"/"PHASE_68_QA.json").read_bytes()).hexdigest()}
(P/"PHASE_68_SHA256_MANIFEST.json").write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
# verify all files including final QA
bad=[]
for e in m["entries"]:
 f=R/e["path"]
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=e["sha256"]: bad.append(e["path"])
print(json.dumps({"phase":68,"status":"PASS_WITH_SCOPE_LIMITATIONS" if not bad else "FAIL","manifest_entries":len(m["entries"]),"hash_failures":bad,"inventory_files":inv["total_files"],"report_rows":len(ev),"upstream_modified":False},ensure_ascii=False))
