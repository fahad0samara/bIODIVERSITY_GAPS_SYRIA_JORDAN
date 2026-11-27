from pathlib import Path
import json,hashlib,datetime,gzip
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P76=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"
P78=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
# Remove misleading tile-read counters: the audit independently checks remote HEAD status and local raster cell coverage.
s=P76/"05_REPORTS/PHASE_76_SUMMARY.json"
j=json.loads(s.read_text(encoding="utf-8"))
j.pop("worldcover_tiles_read_ok",None)
j.pop("dem_tiles_read_ok",None)
j["tile_validation_note"]="HTTP HEAD checks establish URL availability only; local environmental raster coverage was independently checked and valid values were present in all 1,136 Jordan grid cells for both WorldCover and DEM."
s.write_text(json.dumps(j,indent=2,ensure_ascii=False),encoding="utf-8")
# Refresh Phase 76 manifest after its final summary is corrected.
def manifest(folder,name,phase):
 files=[]
 for f in sorted(folder.rglob("*")):
  if f.is_file() and f.name!=name and "__pycache__" not in f.parts and f.suffix!=".pyc":
   files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
 obj={"phase":phase,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files}
 (folder/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding="utf-8")
 failures=[]
 for e in files:
  f=R/e["path"]
  if not f.exists() or f.stat().st_size!=e["bytes"] or sha(f)!=e["sha256"]:failures.append(e["path"])
 return {"phase":phase,"files":len(files),"verified":not failures,"failures":failures}
m76=manifest(P76,"PHASE_76_SHA256_MANIFEST.json",76)
# Diagnose preserved older snapshot without changing it.
old=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS.csv.gz"
err=None
try:
 with gzip.open(old,"rt",encoding="utf-8",newline="") as f:
  f.readline()
  sum(1 for _ in f)
except Exception as e:err=type(e).__name__+": "+str(e)
ap=P78/"04_QA/PROJECT_FINAL_INTEGRITY_AUDIT.json"
a=json.loads(ap.read_text(encoding="utf-8"))
a["earlier_jordan_csv_snapshot"]["read_error"]=err
a["earlier_jordan_csv_snapshot"]["disposition"]="Preserved unchanged and excluded from final Phase 73–78 pipeline; the final partitioned CSV is the validated source used for the final analysis."
ap.write_text(json.dumps(a,indent=2,ensure_ascii=False),encoding="utf-8")
# Final Phase 78 manifest, now including corrected closure docs and audit note.
m78=manifest(P78,"PHASE_78_SHA256_MANIFEST.json",78)
print(json.dumps({"phase76_manifest":m76,"phase78_manifest":m78,"earlier_snapshot_error":err},ensure_ascii=False))
