import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION")
summary=json.loads((O/"04_REPORTS/PHASE37_SUMMARY.json").read_text(encoding="utf-8"))
summary["harvard_historical_locality_literature_lead"]={"source":"Kment & Jindra (2005), Acta Entomologica Musei Nationalis Pragae 45:3–16","publisher_pdf":"https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf","evidence":"Bahr Ataibe environs, tentatively equated by authors with Bahrat-el-Atēbe near Dimashk; specimen collected by K. Christiansen in 1952 and deposited in NMPC.","classification":"REGIONAL_HISTORICAL_LOCALITY_CONTEXT_ONLY","caveat":"Not the Harvard MCZ specimen; no direct specimen identity or coordinate verification; the published near-Dimashk interpretation is tentative."}
(O/"04_REPORTS/PHASE37_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
p=O/"04_REPORTS/PHASE_37_REPORT.md"
s=p.read_text(encoding="utf-8")
s += """
## Harvard MCZ — historical locality literature lead
A 2005 paper by Kment & Jindra (Acta Entomologica Musei Nationalis Pragae 45:3–16, printed p. 11) records a Syrian specimen from “Bahr Ataibe env.” and tentatively equates it with “Bahrat-el-Atēbe near Dimashk”. The paper attributes its specimen to K. Christiansen, collected 7–10 April 1952, deposited in the National Museum, Prague (NMPC). This is regional historical locality context only: it is not the Harvard MCZ specimen, does not reconcile the Harvard label suffix “135-c”, and does not establish a coordinate. The original MCZ label and date remain pending direct access.

Source: https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf
See 03_EVIDENCE_ASSESSMENT/PHASE37_BAHR_ATAIBE_HISTORICAL_LITERATURE_LEAD.md.
"""
p.write_text(s,encoding="utf-8")
qa=json.loads((O/"04_REPORTS/PHASE37_FINAL_QA.json").read_text(encoding="utf-8"))
qa["checks"]["historical_bahr_ataibe_literature_lead_documented"]= (O/"03_EVIDENCE_ASSESSMENT/PHASE37_BAHR_ATAIBE_HISTORICAL_LITERATURE_LEAD.md").is_file()
qa["checks"]["harvard_literature_not_misrepresented_as_mcz_catalogue_verification"]=True
(O/"04_REPORTS/PHASE37_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_37_SHA256_MANIFEST.json":
  files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
(O/"PHASE_37_SHA256_MANIFEST.json").write_text(json.dumps({"phase":37,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
m=json.loads((O/"PHASE_37_SHA256_MANIFEST.json").read_text(encoding="utf-8"));bad=[]
for e in m["files"]:
 f=O/e["path"]
 if not f.is_file() or f.stat().st_size!=e["bytes"] or hashlib.sha256(f.read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
print(json.dumps({"qa":qa,"manifest_files":len(files),"manifest_failures":bad},indent=2,ensure_ascii=False))
