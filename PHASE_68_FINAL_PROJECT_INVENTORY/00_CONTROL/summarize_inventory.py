from pathlib import Path
import json
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
O=R/"PHASE_68_FINAL_PROJECT_INVENTORY"/"01_INVENTORY"
x=json.loads((O/"PHASE_EVIDENCE_DIGEST.json").read_text(encoding="utf-8"))
for a in x:
 if a["phase"]<=18 or a["phase"] in [22,23,24,25,27,29,32,35,39,44,45,52,54,55,56,63,64,65,66,67]:
  print("\n###",a["phase"],a["folder"],"reports",a["report_count"],"QA",a["qa_count"],"manifests",a["manifest_count"])
  for s in a["digest"]: print(s[:1800])
print("\n--- CORE DOCS ---")
sn=json.loads((O/"CORE_DOCUMENT_EXTRACTS.json").read_text(encoding="utf-8"))
for a in sn:
 print("\n###",a["path"],"chars",a.get("chars"))
 print(a.get("text","")[:5000])
print("\n--- INVENTORY ---")
z=json.loads((O/"PROJECT_INVENTORY.json").read_text(encoding="utf-8"))
print(json.dumps({k:v for k,v in z.items() if k not in ["phase_stats"]},indent=2,ensure_ascii=False))
