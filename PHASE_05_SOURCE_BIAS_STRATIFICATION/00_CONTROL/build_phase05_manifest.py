from pathlib import Path
import hashlib,json,datetime
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase=root/"PHASE_05_SOURCE_BIAS_STRATIFICATION"
targets=[phase,root/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"]
out=phase/"00_CONTROL"/"PHASE_05_SHA256_MANIFEST.json"
items=[]
for t in targets:
    files=[t] if t.is_file() else sorted(p for p in t.rglob("*") if p.is_file() and p!=out)
    for p in files:
        h=hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda:f.read(4*1024*1024),b""): h.update(chunk)
        items.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
m={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Phase 05 source stratification deliverables and exact Phase 04 spatial grid input","files_count":len(items),"files":items}
out.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest":str(out),"files_count":len(items),"total_bytes":sum(x["bytes"] for x in items),"manifest_sha256":hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
