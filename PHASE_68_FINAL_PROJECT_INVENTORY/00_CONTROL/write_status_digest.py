from pathlib import Path
import json
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
O=R/"PHASE_68_FINAL_PROJECT_INVENTORY"/"01_INVENTORY"
x=json.loads((O/"PHASE_EVIDENCE_DIGEST.json").read_text(encoding="utf-8"))
out=[]
for a in x:
 if a["phase"] in list(range(12,24))+[27,29,32,35,39,44,45,52,54,55,56,63,64,65,66,67]:
  out.append(f'\n### PHASE {a["phase"]} {a["folder"]} | reports={a["report_count"]} QA={a["qa_count"]} manifests={a["manifest_count"]}')
  for s in a["digest"]: out.append(s[:1400])
sn=json.loads((O/"CORE_DOCUMENT_EXTRACTS.json").read_text(encoding="utf-8"))
for a in sn:
 if a["path"].endswith("README.md") or a["path"].endswith("PROJECT_FILE_INVENTORY.txt"):
  out.append("\n### "+a["path"]+"\n"+a.get("text","")[:5000])
(O/"PHASE_STATUS_DIGEST.txt").write_text("\n".join(out),encoding="utf-8")
z=json.loads((O/"PROJECT_INVENTORY.json").read_text(encoding="utf-8"))
(O/"INVENTORY_TOPLINE.txt").write_text(json.dumps({k:v for k,v in z.items() if k!="phase_stats"},indent=2,ensure_ascii=False),encoding="utf-8")
print("WROTE",len(out),"digest blocks")
