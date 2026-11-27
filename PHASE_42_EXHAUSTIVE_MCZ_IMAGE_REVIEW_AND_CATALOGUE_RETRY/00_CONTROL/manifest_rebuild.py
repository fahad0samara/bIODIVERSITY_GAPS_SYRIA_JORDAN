from pathlib import Path
import json,hashlib
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
q=R/"04_REPORTS"/"PHASE42_FINAL_QA.json";x=json.loads(q.read_text(encoding="utf-8"))
x["limitations"]=[v for v in x["limitations"] if "543980 media image not confirmed" not in v]
if not any("staging-board images" in v for v in x["limitations"]):
 x["limitations"].append("The 543977–543987 staging-board images were reviewed at contact-sheet scale; small locality labels remain unreadable at that scale except for 543980, which was inspected at full resolution.")
def build():
 fs=[]
 for f in sorted(R.rglob("*")):
  if f.is_file() and f.name!="PHASE_42_SHA256_MANIFEST.json":
   b=f.read_bytes();fs.append({"path":str(f.relative_to(R)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
 (R/"PHASE_42_SHA256_MANIFEST.json").write_text(json.dumps({"phase":42,"algorithm":"SHA-256","file_count":len(fs),"files":fs},indent=2),encoding="utf-8")
 return fs
fs=build();m=json.loads((R/"PHASE_42_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[v["path"] for v in m["files"] if not (R/v["path"]).exists() or hashlib.sha256((R/v["path"]).read_bytes()).hexdigest()!=v["sha256"]]
x["output_manifest_entries"]=len(fs);x["output_manifest_hash_failures"]=len(bad);x["output_manifest_verified"]=not bad
q.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding="utf-8");fs=build()
print(json.dumps({"manifest_entries":len(fs),"hash_failures":len(bad),"limitations":x["limitations"]},indent=2))
