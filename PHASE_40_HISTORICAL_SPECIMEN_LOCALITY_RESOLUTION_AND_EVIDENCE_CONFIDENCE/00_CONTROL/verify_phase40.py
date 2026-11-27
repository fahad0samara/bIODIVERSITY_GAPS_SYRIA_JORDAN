import json,hashlib,csv,os
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_40_HISTORICAL_SPECIMEN_LOCALITY_RESOLUTION_AND_EVIDENCE_CONFIDENCE"
def h(p):
 x=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):x.update(b)
 return x.hexdigest()
audit=[]
pdirs=sorted(p for p in R.glob("PHASE_*") if p.is_dir() and (p.name.startswith(("PHASE_13_","PHASE_18_","PHASE_20_")) or any(p.name.startswith("PHASE_%02d_"%i) for i in range(32,40))))
for pd in pdirs:
 ms=[m for m in pd.rglob("*MANIFEST*.json") if "SHA256" in m.name.upper()]
 if not ms:audit.append({"phase_folder":pd.name,"manifest":"","declared_files":0,"verified_files":0,"missing_or_mismatch":1,"status":"MISSING_MANIFEST"});continue
 for mp in ms:
  try:
   z=json.load(open(mp,encoding="utf-8-sig"));es=z.get("files",z.get("entries",[]));ok=bad=0
   for e in es:
    rel=e.get("path") or e.get("file") or e.get("relative_path");ex=e.get("sha256") or e.get("hash")
    if not rel:bad+=1;continue
    rel=rel.replace("/",os.sep);c=[pd/rel,mp.parent/rel,R/rel];f=next((q for q in c if q.is_file()),None)
    if f is None or (ex and h(f).lower()!=str(ex).lower()):bad+=1
    else:ok+=1
   audit.append({"phase_folder":pd.name,"manifest":str(mp.relative_to(pd)),"declared_files":len(es),"verified_files":ok,"missing_or_mismatch":bad,"status":"PASS" if bad==0 else "FAIL"})
  except Exception:audit.append({"phase_folder":pd.name,"manifest":str(mp.relative_to(pd)),"declared_files":0,"verified_files":0,"missing_or_mismatch":1,"status":"ERROR"})
p=O/"00_CONTROL/PHASE40_UPSTREAM_MANIFEST_REAUDIT.csv"
with open(p,"w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
sp=O/"05_REPORTS/PHASE40_SUMMARY.json";sm=json.load(open(sp,encoding="utf-8"))
sm.update({"upstream_manifests":len(audit),"upstream_declared_files":sum(x["declared_files"] for x in audit),"upstream_verified_files":sum(x["verified_files"] for x in audit),"upstream_failures":sum(x["missing_or_mismatch"] for x in audit)})
json.dump(sm,open(sp,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
qp=O/"05_REPORTS/PHASE40_FINAL_QA.json";qa=json.load(open(qp,encoding="utf-8"));qa["checks"]["upstream_manifest_reaudit_no_failures"]=sm["upstream_failures"]==0;qa["checks"]["phase13_manifest_found"]=any(x["phase_folder"].startswith("PHASE_13_") and x["status"]=="PASS" for x in audit);qa["counts"]=sm
json.dump(qa,open(qp,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
fs=sorted(x for x in O.rglob("*") if x.is_file() and x.name!="PHASE_40_SHA256_MANIFEST.json")
man={"phase":40,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(fs),"files":[{"path":x.relative_to(O).as_posix(),"bytes":x.stat().st_size,"sha256":h(x)} for x in fs]}
json.dump(man,open(O/"PHASE_40_SHA256_MANIFEST.json","w",encoding="utf-8"),ensure_ascii=False,indent=2)
bad=[x["path"] for x in man["files"] if h(O/x["path"])!=x["sha256"]]
print(json.dumps({"audit":audit,"verified":sm["upstream_verified_files"],"failures":sm["upstream_failures"],"manifest_files":len(fs),"output_hash_failures":len(bad)},indent=2))
