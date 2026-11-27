import hashlib,json
from pathlib import Path
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_58_MCZ_COLLECTION_EVENT_EXPANSION")
manifest=[]
for p in sorted(root.rglob("*")):
 if p.is_file() and p.name!="PHASE_58_SHA256_MANIFEST.json":
  b=p.read_bytes();manifest.append({"relative_path":str(p.relative_to(root)),"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(root/"PHASE_58_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
check=[]
for x in manifest:
 p=root/x["relative_path"];check.append(hashlib.sha256(p.read_bytes()).hexdigest()==x["sha256"])
print("manifest entries",len(manifest),"failures",sum(not z for z in check))
