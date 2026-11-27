import json,csv,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");OUT=ROOT/"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION"
PHASES={20:"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE",24:"PHASE_24_REGIONAL_LITERATURE_VERIFICATION",25:"PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION",26:"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION",27:"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION",28:"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION",29:"PHASE_29_TAXONOMIC_DECISION_INTEGRATION"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def readcsv(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
up=[]
for n,folder in PHASES.items():
 base=ROOT/folder; mp=base/f"PHASE_{n}_SHA256_MANIFEST.json";m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));bad=[]
 for e in es:
  p=base/e["path"].replace("\\","/")
  if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=int(e.get("bytes",e.get("size_bytes",p.stat().st_size))):bad.append(e["path"])
 up.append({"phase":n,"manifest_entries":len(es),"failures":bad})
m=json.loads((OUT/"PHASE_30_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
outbad=[]
for e in m["files"]:
 p=OUT/e["path"]
 if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=e["bytes"]:outbad.append(e["path"])
summary=json.loads((OUT/"04_REPORTS/PHASE30_SUMMARY.json").read_text(encoding="utf-8"))
reg=readcsv(OUT/"01_LIVE_MATCHES/PHASE30_COLXR_VS_BACKBONE_REGISTER.csv")
cross=readcsv(OUT/"01_LIVE_MATCHES/PHASE30_SOURCE_SCOPE_CROSSWALK.csv")
review=readcsv(OUT/"03_REVIEW_QUEUE/PHASE30_MANUAL_REVIEW_QUEUE.csv")
raw=list((OUT/"02_RAW_API_RESPONSES").glob("*.json"))
checks={"source_rows_30":len(cross)==30,"unique_taxa_29":len(reg)==29,"api_results_58":len(readcsv(OUT/"01_LIVE_MATCHES/PHASE30_ALL_API_MATCH_RESULTS.csv"))==58,"raw_json_58":len(raw)==58,"review_rows_8":len(review)==8,"output_hashes_clean":len(outbad)==0,"upstream_hashes_clean":all(not x["failures"] for x in up),"upstream_manifest_count_9":len(up)==9,"api_failures_zero":summary["api_failures"]==0}
qa={"phase":30,"qa_completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "FAIL","checks":checks,"output_manifest_entries_verified":len(m["files"]),"output_hash_failures":outbad,"upstream_audits":up,"upstream_manifest_entries_verified":sum(x["manifest_entries"] for x in up)}
(OUT/"04_REPORTS/PHASE30_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
entries=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_30_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_30_SHA256_MANIFEST.json").write_text(json.dumps({"phase":30,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
print(json.dumps({"qa_status":qa["status"],"checks":checks,"upstream_entries":qa["upstream_manifest_entries_verified"],"final_output_files":len(entries),"final_hash_failures":bad},ensure_ascii=False),flush=True)
