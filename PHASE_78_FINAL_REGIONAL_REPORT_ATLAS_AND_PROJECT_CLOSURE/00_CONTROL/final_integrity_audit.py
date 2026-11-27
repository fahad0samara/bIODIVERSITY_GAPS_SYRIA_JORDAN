from pathlib import Path
import json,hashlib,gzip,csv,datetime,zipfile
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P78=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def verify_manifest(folder,name):
 p=folder/name
 if not p.exists(): return {"manifest":name,"exists":False,"entries":0,"verified":False,"failures":["manifest missing"]}
 m=json.loads(p.read_text(encoding="utf-8"))
 failures=[]; entries=m.get("files",[])
 for e in entries:
  f=R/e["path"]
  if not f.exists(): failures.append("MISSING "+e["path"]);continue
  if f.stat().st_size!=e["bytes"]: failures.append("SIZE "+e["path"])
  if sha(f)!=e["sha256"]: failures.append("SHA256 "+e["path"])
 return {"manifest":name,"exists":True,"entries":len(entries),"verified":len(failures)==0,"failures":failures}
phases=[
("72","PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION","PHASE_72_SHA256_MANIFEST.json"),
("73","PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID","PHASE_73_SHA256_MANIFEST.json"),
("74","PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS","PHASE_74_SHA256_MANIFEST.json"),
("75","PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS","PHASE_75_SHA256_MANIFEST.json"),
("76","PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION","PHASE_76_SHA256_MANIFEST.json"),
("77","PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN","PHASE_77_SHA256_MANIFEST.json")]
manifest_checks=[]
for num,folder,name in phases: manifest_checks.append({"phase":num,**verify_manifest(R/folder,name)})
qa72=json.loads((R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/03_QA/PHASE_72_QA.json").read_text(encoding="utf-8"))
qa73=json.loads((R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID/04_REPORTS/PHASE_73_QA.json").read_text(encoding="utf-8"))
qa74=json.loads((R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS/04_REPORTS/PHASE_74_QA.json").read_text(encoding="utf-8"))
qa75=json.loads((R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/04_REPORTS/PHASE_75_QA.json").read_text(encoding="utf-8"))
qa76=json.loads((R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/05_REPORTS/PHASE_76_QA.json").read_text(encoding="utf-8"))
qa77=json.loads((R/"PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/04_REPORTS/PHASE_77_QA.json").read_text(encoding="utf-8"))
qa78=json.loads((P78/"04_QA/PHASE_78_QA.json").read_text(encoding="utf-8"))["qa"]
csvp=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"
with gzip.open(csvp,"rt",encoding="utf-8",newline="") as f:
 reader=csv.reader(f); header=next(reader); rows=sum(1 for _ in reader)
old=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
old_rows=None;old_sha=None
if old.exists():
 try:
  with gzip.open(old,"rt",encoding="utf-8",newline="") as f:
   rr=csv.reader(f);next(rr);old_rows=sum(1 for _ in rr)
  old_sha=sha(old)
 except Exception: old_rows="UNREADABLE";old_sha=sha(old)
pdfs=[
P78/"01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.pdf",
P78/"02_REGIONAL_ATLAS/SYRIA_JORDAN_REGIONAL_SCIENTIFIC_ATLAS.pdf"]
pdf_pages={}
try:
 from pypdf import PdfReader
 for p in pdfs:pdf_pages[str(p.relative_to(R))]=len(PdfReader(str(p)).pages)
except Exception:
 try:
  from PyPDF2 import PdfReader
  for p in pdfs:pdf_pages[str(p.relative_to(R))]=len(PdfReader(str(p)).pages)
 except Exception:
  for p in pdfs:pdf_pages[str(p.relative_to(R))]="PAGE_COUNT_TOOL_UNAVAILABLE"
docx=P78/"01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.docx"
with zipfile.ZipFile(docx) as z: docx_valid=z.testzip() is None and "word/document.xml" in z.namelist()
figreg=P78/"02_REGIONAL_ATLAS/REGIONAL_ATLAS_FIGURE_REGISTER.csv"
with figreg.open(encoding="utf-8-sig",newline="") as f: figures=list(csv.DictReader(f))
checks={
"phase72_qa":all(qa72.get("checks",{}).values()),
"phase73_qa":all(qa73.get("checks",{}).values()),
"phase74_qa":all(qa74.get("checks",{}).values()),
"phase75_qa":bool(qa75.get("pass")),
"phase76_qa":bool(qa76.get("pass")),
"phase77_qa":bool(qa77.get("pass")),
"phase78_qa":bool(qa78.get("pass")),
"phase72_csv_rows_equal_summary":rows==qa72["summary"]["records_retrieved"],
"phase72_csv_unique_count_equal_rows":qa72["summary"]["unique_gbif_ids"]==rows,
"docx_valid":docx_valid,
"technical_report_pdf_exists":pdfs[0].exists() and pdfs[0].stat().st_size>0,
"regional_atlas_pdf_exists":pdfs[1].exists() and pdfs[1].stat().st_size>0,
"atlas_figure_register_38":len(figures)==38,
"all_phase72_to77_manifests_verified":all(x["verified"] for x in manifest_checks)
}
checks["all_checks_pass"]=all(checks.values())
audit={
"project":"Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",
"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"status":"FINAL_INTEGRITY_AUDIT_PASS_WITH_SCOPE_LIMITATIONS" if checks["all_checks_pass"] else "FINAL_INTEGRITY_AUDIT_REVIEW_REQUIRED",
"checks":checks,"phase_manifests":manifest_checks,
"jordan_final_csv":{"path":str(csvp.relative_to(R)),"rows_excluding_header":rows,"columns":len(header),"bytes":csvp.stat().st_size,"sha256":sha(csvp)},
"earlier_jordan_csv_snapshot":{"path":str(old.relative_to(R)) if old.exists() else None,"rows_excluding_header":old_rows,"sha256":old_sha,"disposition":"Preserved unchanged; separate earlier snapshot, not used by final Phase73–78 pipeline." if old.exists() else "Not present"},
"final_pdfs_page_counts":pdf_pages,"atlas_figures":len(figures),
"regional_metrics":{"syria_records":78047,"jordan_records_inside_country":188939,"jordan_grid_cells":1136,"jordan_cells_with_records":643,"jordan_cell_coverage_pct":56.60,"jordan_primary_candidates":30,"jordan_reserve_candidates":23},
"scientific_scope":["Observation-record coverage, not abundance or true species richness.","No-record cells are not confirmed species absences.","Jordan acquisition is a public API snapshot, not a registered GBIF bulk download and has no download DOI.","All desktop candidate sites remain unapproved; safety and permissions are unknown.","No field validation is documented.","MCZ email submission is recorded; recipient inbox delivery and institutional reply are not verified."]
}
audit_path=P78/"04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json"
audit_path.write_text(json.dumps(audit,indent=2,ensure_ascii=False),encoding="utf-8")
index=P78/"03_PROJECT_CLOSURE/FINAL_DELIVERABLES_INDEX.md"
with index.open("a",encoding="utf-8") as f:
 f.write("\n## Final integrity audit\n- 04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json — SHA-256 manifest verification for Phases 72–77, final Jordan CSV row-count verification, QA checks and report/atlas file integrity.\n")
closure=P78/"03_PROJECT_CLOSURE/PROJECT_CLOSURE_STATUS.md"
with closure.open("a",encoding="utf-8") as f:
 f.write("\n## Final integrity audit\n")
 f.write("The final audit verified the Phase 72–77 SHA-256 manifests and checked the final Jordan CSV row count against its acquisition QA summary. The final report DOCX/PDF and 38-figure regional atlas were checked. See 04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json for exact results.\n")
# Regenerate final Phase78 manifest after all closure files are final.
files=[]
for f in sorted(P78.rglob("*")):
 if f.is_file() and f.name!="PHASE_78_SHA256_MANIFEST.json" and "__pycache__" not in f.parts and f.suffix!=".pyc":
  files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
manifest_path=P78/"PHASE_78_SHA256_MANIFEST.json"
manifest_path.write_text(json.dumps({"phase":78,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files},indent=2,ensure_ascii=False),encoding="utf-8")
# Verify the just-written final manifest once; no files are changed after this check.
m=json.loads(manifest_path.read_text(encoding="utf-8"))
fail=[]
for e in m["files"]:
 f=R/e["path"]
 if not f.exists() or f.stat().st_size!=e["bytes"] or sha(f)!=e["sha256"]:fail.append(e["path"])
if fail: raise RuntimeError("Final Phase78 manifest verification failed: "+repr(fail))
print(json.dumps({"audit_status":audit["status"],"checks":checks,"phase_manifests":manifest_checks,"phase78_manifest_entries":len(files),"phase78_manifest_verified":True,"final_jordan_rows":rows,"old_snapshot_rows":old_rows,"pdf_pages":pdf_pages,"atlas_figures":len(figures)},ensure_ascii=False))
