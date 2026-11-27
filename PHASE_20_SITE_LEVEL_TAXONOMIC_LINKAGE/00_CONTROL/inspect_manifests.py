from pathlib import Path
import json,hashlib
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
def h(p):
 x=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):x.update(b)
 return x.hexdigest()
for folder,mp in [
("PHASE_13_SYRIA_PILOT_FIELD_DESIGN","00_CONTROL/PHASE_13_SHA256_MANIFEST.json"),
("PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS","PHASE_18_SHA256_MANIFEST.json"),
("PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW","PHASE_19_SHA256_MANIFEST.json")]:
 d=R/folder;m=json.loads((d/mp).read_text(encoding="utf-8-sig"));bad=[]
 for e in m["files"]:
  p=d/e["path"]
  if not p.exists() or p.stat().st_size!=e["bytes"] or h(p)!=e["sha256"]:bad.append(e["path"])
 print(folder,"entries",len(m["files"]),"bad",bad)
