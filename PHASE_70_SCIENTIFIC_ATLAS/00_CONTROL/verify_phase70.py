from pathlib import Path
import json,hashlib,csv
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_70_SCIENTIFIC_ATLAS"
q=json.loads((P/"03_REPORTS"/"PHASE_70_QA.json").read_text(encoding="utf-8"))
m=json.loads((P/"PHASE_70_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[e["path"] for e in m["entries"] if not (R/e["path"]).exists() or hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]]
rows=list(csv.DictReader((P/"02_FIGURE_REGISTER"/"ATLAS_FIGURE_REGISTER.csv").open(encoding="utf-8-sig")))
try:
 from pypdf import PdfReader
 pages=len(PdfReader(str(P/"01_ATLAS"/"SYRIA_SCIENTIFIC_MAP_ATLAS.pdf")).pages)
except Exception as e: pages=str(e)
print(json.dumps({"qa":q,"manifest_entries":len(m["entries"]),"hash_failures":bad,"figure_register_rows":len(rows),"pdf_pages":pages,"pdf_size":(P/"01_ATLAS"/"SYRIA_SCIENTIFIC_MAP_ATLAS.pdf").stat().st_size},ensure_ascii=False))
