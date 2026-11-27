from pathlib import Path
import csv,collections
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS\01_FINAL_TABLES\SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv")
r=list(csv.DictReader(p.open(encoding="utf-8-sig")))
for k in ["candidate_role","field_status","permission_status","safety_status"]:
 print(k,dict(collections.Counter(x[k] for x in r)))
