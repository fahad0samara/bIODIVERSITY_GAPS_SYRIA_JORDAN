from pathlib import Path
import hashlib,json,datetime
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase=root/"PHASE_07_LANDCOVER_TERRAIN"
maps=[root/"04_MAPS"/"SYRIA_FULL_WORLDCOVER_DOMINANT_CLASS.png",root/"04_MAPS"/"SYRIA_FULL_DEM_MEAN_ELEVATION.png",root/"04_MAPS"/"SYRIA_FULL_DEM_MEAN_SLOPE.png"]
out=phase/"00_CONTROL"/"PHASE_07_SHA256_MANIFEST.json"
files=sorted(p for p in phase.rglob("*") if p.is_file() and p!=out)+maps
items=[]
for p in files:
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(4*1024*1024),b""): h.update(c)
 items.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
m={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Phase 07 full-country WorldCover/DEM source register, derived rasters, hex covariates, QA, report and maps. Partial trial files are retained and included but explicitly superseded.","files_count":len(items),"total_bytes":sum(x["bytes"] for x in items),"files":items}
out.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest":str(out),"files_count":len(items),"total_bytes":m["total_bytes"],"manifest_sha256":hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
