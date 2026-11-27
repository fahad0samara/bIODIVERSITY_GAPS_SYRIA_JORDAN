from pathlib import Path
import json,hashlib,gzip,csv,datetime
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P78=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def verify(folder,name):
 m=json.loads((R/folder/name).read_text(encoding="utf-8"))
 failures=[]
 for e in m["files"]:
  p=R/e["path"]
  if not p.exists():failures.append("MISSING "+e["path"]);continue
  if p.stat().st_size!=e["bytes"] or sha(p)!=e["sha256"]:failures.append("HASH_OR_SIZE "+e["path"])
 return {"phase":folder.split("_")[1],"entries":len(m["files"]),"pass":not failures,"failures":failures}
folders=[
("PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION","PHASE_72_SHA256_MANIFEST.json"),
("PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID","PHASE_73_SHA256_MANIFEST.json"),
("PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS","PHASE_74_SHA256_MANIFEST.json"),
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS","PHASE_75_SHA256_MANIFEST.json"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION","PHASE_76_SHA256_MANIFEST.json"),
("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN","PHASE_77_SHA256_MANIFEST.json")]
checks=[verify(*x) for x in folders]
m78=verify("PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE","PHASE_78_SHA256_MANIFEST.json")
# Full decompression and tolerant CSV row count of the superseded, preserved earlier snapshot.
old=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
oldcheck={"exists":old.exists(),"bytes":old.stat().st_size if old.exists() else None}
if old.exists():
 try:
  with gzip.open(old,"rt",encoding="utf-8",errors="replace",newline="") as f:
   reader=csv.reader(f); header=next(reader); rows=sum(1 for _ in reader)
  oldcheck.update({"gzip_decompression":"PASS","rows":rows,"columns":len(header),"replacement_character_in_header":"�" in ",".join(header)})
 except Exception as e:oldcheck.update({"gzip_decompression":"FAIL","error":repr(e)})
# Final source file check.
final=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"
with gzip.open(final,"rt",encoding="utf-8",newline="") as f:
 reader=csv.reader(f); header=next(reader); finalrows=sum(1 for _ in reader)
qa=json.loads((P78/"04_QA/PHASE_78_QA.json").read_text(encoding="utf-8"))["qa"]
audit=json.loads((P78/"04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json").read_text(encoding="utf-8"))
result={"status":"FINAL_CLOSURE_VERIFICATION_PASS" if all(x["pass"] for x in checks) and m78["pass"] and qa["pass"] and finalrows==193490 else "REVIEW_REQUIRED",
"phase72_77_manifests":checks,"phase78_manifest":m78,"phase78_qa_pass":qa["pass"],
"final_jordan_partitioned_csv_rows":finalrows,"final_jordan_csv_sha256":audit["jordan_final_csv"]["sha256"],
"earlier_snapshot":oldcheck,"report_and_atlas_pages":audit["final_pdfs_page_counts"],"atlas_figures":audit["atlas_figures"]}
print(json.dumps(result,ensure_ascii=False))
