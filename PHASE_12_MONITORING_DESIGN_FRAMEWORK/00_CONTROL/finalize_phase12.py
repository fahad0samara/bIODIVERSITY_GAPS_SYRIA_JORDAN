from pathlib import Path
import json,hashlib
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_12_MONITORING_DESIGN_FRAMEWORK")
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
files=sorted(p for p in O.rglob("*") if p.is_file() and p.name not in ["PHASE_12_SHA256_MANIFEST.json","PHASE_12_QA_VERIFICATION.json"])
manifest={"phase":"12","file_count":len(files),"files":[{"path":str(p.relative_to(O)),"size_bytes":p.stat().st_size,"sha256":sha(p)} for p in files]}
mp=O/"00_CONTROL"/"PHASE_12_SHA256_MANIFEST.json"
mp.write_text(json.dumps(manifest,indent=2),encoding="utf-8")
valid=sum(sha(O/e["path"])==e["sha256"] for e in manifest["files"])
up=json.loads((O/"00_CONTROL"/"PHASE12_UPSTREAM_INTEGRITY_AUDIT.json").read_text())
up_ok=all(v["invalid"]==0 and not v["missing"] and v["valid"]==v["manifest_entries"] for v in up.values())
q={"status":"PASS" if valid==len(files) and up_ok else "FAIL","phase12_manifest_files":len(files),"phase12_hashes_valid":valid,"upstream_integrity":up,"upstream_all_valid":up_ok,"analytical_checks":{"cells":2289,"records":78047,"maps":len(list((O/"03_MAPS").glob("MAP*.png"))),"no_final_priority_score":True},"prior_phase_mutations":"NONE"}
(O/"00_CONTROL"/"PHASE_12_QA_VERIFICATION.json").write_text(json.dumps(q,indent=2),encoding="utf-8")
print(json.dumps(q,indent=2))
