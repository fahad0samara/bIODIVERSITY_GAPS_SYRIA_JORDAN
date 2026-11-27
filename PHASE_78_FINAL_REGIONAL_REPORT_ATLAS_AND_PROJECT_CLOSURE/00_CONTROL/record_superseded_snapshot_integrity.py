from pathlib import Path
import json,hashlib,datetime
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
a_path=P/"04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json"
a=json.loads(a_path.read_text(encoding="utf-8"))
a["earlier_jordan_csv_snapshot"]["read_error"]="gzip decompression failed: invalid stored block lengths. File preserved unchanged and excluded from the final Phase 73–78 analysis; validated partitioned CSV is the source used by the final pipeline."
a["earlier_jordan_csv_snapshot"]["disposition"]="Superseded earlier intermediate snapshot; compressed stream is unreadable. Preserved unchanged for provenance, not used by final pipeline. The final partitioned CSV independently decompresses and contains 193,490 records."
a_path.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding="utf-8")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_78_SHA256_MANIFEST.json" and "__pycache__" not in f.parts and f.suffix!=".pyc":
  files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
m={"phase":78,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files}
mp=P/"PHASE_78_SHA256_MANIFEST.json"
mp.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[]
for e in files:
 f=R/e["path"]
 if not f.exists() or f.stat().st_size!=e["bytes"] or sha(f)!=e["sha256"]:bad.append(e["path"])
print(json.dumps({"phase78_manifest_entries":len(files),"verified":not bad,"failures":bad},ensure_ascii=False))
