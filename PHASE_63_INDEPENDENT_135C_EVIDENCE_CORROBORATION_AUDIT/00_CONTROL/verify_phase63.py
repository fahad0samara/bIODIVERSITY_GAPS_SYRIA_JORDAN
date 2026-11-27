import json,hashlib
from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_63_INDEPENDENT_135C_EVIDENCE_CORROBORATION_AUDIT")
m=json.loads((p/"PHASE_63_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[]
for rel,x in m["files"].items():
 f=p/rel
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=x["sha256"]:bad.append(rel)
print(json.dumps({"manifest_entries":m["file_count"],"verified":m["file_count"]-len(bad),"failures":len(bad),"failed_files":bad},indent=2))
