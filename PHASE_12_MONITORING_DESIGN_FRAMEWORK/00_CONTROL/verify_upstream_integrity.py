from pathlib import Path
import json,hashlib
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
results={}
for n in [6,7,9,10,11]:
 folder=next(R.glob(f"PHASE_{n:02d}_*"))
 mf=next((folder/"00_CONTROL").glob(f"PHASE_{n:02d}_SHA256_MANIFEST.json"))
 m=json.loads(mf.read_text(encoding="utf-8-sig"))
 ok=[]; missing=[]
 for e in m.get("files",[]):
  p=R/e["path"]
  if not p.exists(): missing.append(e["path"])
  else: ok.append(sha(p)==e["sha256"])
 results[f"PHASE_{n:02d}"]={"manifest_entries":len(ok)+len(missing),"valid":sum(ok),"invalid":len(ok)-sum(ok),"missing":missing}
out=R/"PHASE_12_MONITORING_DESIGN_FRAMEWORK"/"00_CONTROL"/"PHASE12_UPSTREAM_INTEGRITY_AUDIT.json"
out.write_text(json.dumps(results,indent=2),encoding="utf-8")
print(json.dumps(results,indent=2))
