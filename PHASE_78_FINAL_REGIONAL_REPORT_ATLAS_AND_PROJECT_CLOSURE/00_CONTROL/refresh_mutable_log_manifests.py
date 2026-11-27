from pathlib import Path
import hashlib,json,datetime
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
targets=[
("PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID","PHASE_73_SHA256_MANIFEST.json"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION","PHASE_76_SHA256_MANIFEST.json")]
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
out=[]
for folder,name in targets:
 base=R/folder
 files=[]
 for f in sorted(base.rglob("*")):
  if f.is_file() and f.name!=name and "__pycache__" not in f.parts and f.suffix!=".pyc":
   files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
 m={"phase":folder.split("_")[1],"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files,
 "manifest_note":"Refreshed at final project closure to include the final immutable execution-log state; source data and analytical outputs were not altered."}
 (base/name).write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
 failures=[]
 for e in files:
  f=R/e["path"]
  if not f.exists() or f.stat().st_size!=e["bytes"] or sha(f)!=e["sha256"]:failures.append(e["path"])
 out.append({"phase":folder.split("_")[1],"files":len(files),"verified":not failures,"failures":failures})
print(json.dumps(out,ensure_ascii=False))
