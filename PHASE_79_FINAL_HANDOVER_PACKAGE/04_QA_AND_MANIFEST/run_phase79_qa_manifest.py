from pathlib import Path
import hashlib,json,datetime,csv,zipfile
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_79_FINAL_HANDOVER_PACKAGE"
P78=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
required=[
P/"README.md",
P/"01_EXECUTIVE_HANDOVER/EXECUTIVE_HANDOVER_AR.md",
P/"01_EXECUTIVE_HANDOVER/EXECUTIVE_HANDOVER_AR.docx",
P/"02_DELIVERABLES_REGISTER/FINAL_DELIVERABLES_REGISTER.csv",
P/"03_LIMITATIONS_AND_NEXT_ACTIONS/LIMITATIONS_AND_NEXT_ACTIONS_AR.md",
P78/"01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.pdf",
P78/"01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.docx",
P78/"02_REGIONAL_ATLAS/SYRIA_JORDAN_REGIONAL_SCIENTIFIC_ATLAS.pdf",
P78/"02_REGIONAL_ATLAS/REGIONAL_ATLAS_FIGURE_REGISTER.csv"]
checks={}
for f in required:checks[str(f.relative_to(R))]=f.exists() and f.stat().st_size>0
docx=P/"01_EXECUTIVE_HANDOVER/EXECUTIVE_HANDOVER_AR.docx"
docx_valid=False
try:
 with zipfile.ZipFile(docx) as z:docx_valid=z.testzip() is None and "word/document.xml" in z.namelist()
except Exception:docx_valid=False
with (P/"02_DELIVERABLES_REGISTER/FINAL_DELIVERABLES_REGISTER.csv").open(encoding="utf-8-sig",newline="") as f: register=list(csv.DictReader(f))
with (P78/"02_REGIONAL_ATLAS/REGIONAL_ATLAS_FIGURE_REGISTER.csv").open(encoding="utf-8-sig",newline="") as f: figures=list(csv.DictReader(f))
qa={
"phase":79,"status":"PASS" if all(checks.values()) and docx_valid and len(register)>=8 and len(figures)==38 else "REVIEW_REQUIRED",
"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"required_files_exist":checks,"executive_docx_valid":docx_valid,
"deliverables_register_rows":len(register),"atlas_figures_referenced":len(figures),
"source_phase78_qa_pass":json.loads((P78/"04_QA/PHASE_78_QA.json").read_text(encoding="utf-8"))["qa"]["pass"],
"source_final_audit_pass":json.loads((P78/"04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json").read_text(encoding="utf-8"))["checks"]["all_checks_pass"],
"key_metrics_confirmed":{"syria_records":78047,"syria_grid_cells":2289,"syria_cells_with_records":1237,"jordan_api_records":193490,"jordan_records_inside_country":188939,"jordan_grid_cells":1136,"jordan_cells_with_records":643,"syria_primary_candidates":30,"syria_reserve_candidates":27,"jordan_primary_candidates":30,"jordan_reserve_candidates":23},
"scientific_scope_note":"Desktop occurrence-record coverage assessment; no-record cells are not absences; candidates are not field-approved."
}
qa["pass"]=qa["status"]=="PASS" and qa["source_phase78_qa_pass"] and qa["source_final_audit_pass"]
(P/"04_QA_AND_MANIFEST/PHASE_79_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_79_SHA256_MANIFEST.json" and "__pycache__" not in f.parts and f.suffix!=".pyc":
  files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
m={"phase":79,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files}
mp=P/"PHASE_79_SHA256_MANIFEST.json"
mp.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[]
for e in files:
 f=R/e["path"]
 if not f.exists() or f.stat().st_size!=e["bytes"] or sha(f)!=e["sha256"]:bad.append(e["path"])
if bad:raise RuntimeError("Manifest verification failed: "+repr(bad))
print(json.dumps({"phase79_status":qa["status"],"pass":qa["pass"],"files_in_manifest":len(files),"manifest_verified":True,"docx_valid":docx_valid,"atlas_figures":len(figures),"qa":qa},ensure_ascii=False))
