from pathlib import Path
import hashlib, json, datetime
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase=root/"PHASE_02_GBIF_SYRIA_VALIDATION"
targets=[phase,root/"01_DATA_RAW"/"GBIF"/"GBIF_SY_0018211-261118162104854.zip",root/"01_DATA_RAW"/"GBIF"/"GBIF_SY_0018211-261118162104854_manifest.json",root/"01_DATA_RAW"/"GBIF"/"GBIF_SY_0018211-261118162104854_extraction_manifest.json",root/"01_DATA_RAW"/"BOUNDARIES"/"ne_10m_admin_0_countries_5.1.1.zip",root/"01_DATA_RAW"/"BOUNDARIES"/"NATURAL_EARTH_BOUNDARY_SOURCE_MANIFEST.json"]
out=phase/"00_CONTROL"/"PHASE_02_SHA256_MANIFEST.json"
items=[]
for target in targets:
    files=[target] if target.is_file() else sorted(p for p in target.rglob("*") if p.is_file() and p!=out)
    for p in files:
        h=hashlib.sha256()
        with p.open("rb") as f:
            for chunk in iter(lambda:f.read(4*1024*1024),b""): h.update(chunk)
        items.append({"path":str(p.relative_to(root)),"bytes":p.stat().st_size,"sha256":h.hexdigest()})
manifest={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"scope":"Phase 02 validation deliverables plus immutable source archive, extraction, and Natural Earth boundary source files","files_count":len(items),"files":items}
out.write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"manifest":str(out),"files_count":len(items),"total_bytes":sum(x["bytes"] for x in items),"manifest_sha256":hashlib.sha256(out.read_bytes()).hexdigest()},indent=2))
