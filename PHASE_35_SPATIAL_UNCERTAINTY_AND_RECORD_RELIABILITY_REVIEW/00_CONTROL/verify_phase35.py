import json,hashlib
from pathlib import Path
import pandas as pd
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_35_SPATIAL_UNCERTAINTY_AND_RECORD_RELIABILITY_REVIEW")
m=json.loads((O/"PHASE_35_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"))
bad=[]
for e in m["files"]:
 p=O/e["path"]
 if not p.is_file() or p.stat().st_size!=e["bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
q=json.loads((O/"04_REPORTS/PHASE35_FINAL_QA.json").read_text(encoding="utf-8"))
s=json.loads((O/"04_REPORTS/PHASE35_SUMMARY.json").read_text(encoding="utf-8"))
sites=pd.read_csv(O/"02_SITE_RELIABILITY/PHASE35_57_SITE_RELIABILITY_LEDGER.csv")
records=pd.read_csv(O/"01_RECORD_RELIABILITY/PHASE35_RECORD_LEVEL_RELIABILITY.csv",dtype={"gbifID":"string"})
checks={"manifest_hashes_all_valid":len(bad)==0,"manifest_count_matches":len(m["files"])==m["file_count"],"record_rows_8491":len(records)==8491,"unique_gbif_ids":records.gbifID.nunique()==8491,"site_rows_57":len(sites)==57,"site_ids_unique":sites.candidate_id.nunique()==57,"four_unreturned_ids":len(pd.read_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_FOUR_UNRETURNED_ID_REGISTER.csv"))==4,"special_queue_matches_summary":len(pd.read_csv(O/"03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv"))==s["special_spatial_review_records"],"no_composite_score":q["checks"]["no_composite_score_created"],"no_priority_recalculation":q["checks"]["no_priority_recalculation"]}
print(json.dumps({"checks":checks,"manifest_files":len(m["files"]),"manifest_failures":bad,"record_rows":len(records),"site_rows":len(sites),"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "QA_FAILED"},indent=2))
