import json,hashlib
from pathlib import Path
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
p=root/"PHASE_15_FIELD_SITE_VALIDATION_RECONNAISSANCE"
m=json.loads((p/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json").read_text())
bad=[]
for x in m["files"]:
 f=root/x["path"]
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=x["sha256"]: bad.append(x["path"])
q=json.loads((p/"00_CONTROL/PHASE15_QA_VERIFICATION.json").read_text())
print("OUTPUT_HASHES",len(m["files"]),"FAILED",len(bad))
print("QA",q["status"],"P13",q["phase13_manifest_unchanged"],"P14",q["phase14_manifest_unchanged"],"CANDIDATES",q["candidate_rows"],"INVALID_GPKG",q["gpkg_invalid_geometries"])
print("FAILURES",bad)
