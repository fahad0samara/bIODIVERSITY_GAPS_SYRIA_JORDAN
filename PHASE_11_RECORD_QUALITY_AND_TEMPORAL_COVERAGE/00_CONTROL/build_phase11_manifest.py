from pathlib import Path
import hashlib,json,datetime
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase=root/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"
out=phase/"00_CONTROL"/"PHASE_11_SHA256_MANIFEST.json"
files=sorted(p for p in phase.rglob("*") if p.is_file() and p!=out)
items=[]
for p in files:
 h=hashlib.sha256()
 with p.open("rb") as f:
  for c in iter(lambda:f.read(4*1024*1024),b""): h.update(c)
 items.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
m={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Phase 11 GBIF record metadata quality, temporal coverage, per-hex diagnostics, maps, QA and report","files_count":len(items),"total_bytes":sum(x["bytes"] for x in items),"files":items}
out.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest":str(out),"files_count":len(items),"total_bytes":m["total_bytes"],"manifest_sha256":hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
