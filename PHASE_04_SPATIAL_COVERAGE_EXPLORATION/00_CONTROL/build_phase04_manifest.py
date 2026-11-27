from pathlib import Path
import hashlib,json,datetime
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase=root/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"
targets=[phase,root/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"]
out=phase/"00_CONTROL"/"PHASE_04_SHA256_MANIFEST.json"
items=[]
for t in targets:
    files=[t] if t.is_file() else sorted(p for p in t.rglob("*") if p.is_file() and p!=out)
    for p in files:
        h=hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda:f.read(4*1024*1024),b""): h.update(chunk)
        items.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
m={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Phase 04 spatial coverage deliverables and exact Phase 02 input","files_count":len(items),"files":items}
out.write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest":str(out),"files_count":len(items),"total_bytes":sum(x["bytes"] for x in items),"manifest_sha256":hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
