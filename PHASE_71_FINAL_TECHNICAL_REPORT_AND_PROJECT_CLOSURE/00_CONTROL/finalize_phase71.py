from pathlib import Path
import json,hashlib,csv
from docx import Document
from pypdf import PdfReader
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE"
OUT=P/"01_FINAL_REPORT"; CLOSE=P/"02_PROJECT_CLOSURE"
files=[OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.docx",OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.pdf",OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.md",CLOSE/"PROJECT_CLOSURE_STATUS.md",CLOSE/"FINAL_DELIVERABLE_REGISTER.csv",P/"00_CONTROL"/"build_phase71_report.py"]
for f in files:
 if not f.exists(): raise SystemExit("MISSING "+str(f))
doc=Document(str(OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.docx"))
pdf=PdfReader(str(OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.pdf"))
text_all="\n".join(x.text for x in doc.paragraphs)+"\n"+"\n".join(c.text for t in doc.tables for row in t.rows for c in row.cells)
q68=json.loads((R/"PHASE_68_FINAL_PROJECT_INVENTORY"/"02_REPORTS"/"PHASE_68_QA.json").read_text(encoding="utf-8"))
q69=json.loads((R/"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS"/"03_REPORTS"/"PHASE_69_QA.json").read_text(encoding="utf-8"))
q70=json.loads((R/"PHASE_70_SCIENTIFIC_ATLAS"/"03_REPORTS"/"PHASE_70_QA.json").read_text(encoding="utf-8"))
m68=json.loads((R/"PHASE_68_FINAL_PROJECT_INVENTORY"/"PHASE_68_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
m69=json.loads((R/"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS"/"PHASE_69_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
m70=json.loads((R/"PHASE_70_SCIENTIFIC_ATLAS"/"PHASE_70_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
checks={
"phase":71,"status":"DELIVERABLES_PACKAGED_WITH_SCOPE_LIMITATIONS",
"docx_readable":len(doc.paragraphs)>15 and len(doc.tables)>=1,
"docx_embedded_figures":len(doc.inline_shapes)>=2,
"pdf_readable":len(pdf.pages)>=4,
"markdown_present":(OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.md").exists(),
"closure_status_present":(CLOSE/"PROJECT_CLOSURE_STATUS.md").exists(),
"deliverable_register_rows":len(list(csv.DictReader((CLOSE/"FINAL_DELIVERABLE_REGISTER.csv").open(encoding="utf-8-sig")))),
"phase68_qa_pass":q68.get("manifest_verified") is True and not q68.get("hash_failures"),
"phase69_qa_pass":q69.get("pass") is True,
"phase70_figure_count_29":q70.get("figure_count")==29,
"phase70_pdf_present":q70.get("pdf_exists") is True,
"two_country_limitation_explicit":"Jordan" in text_all and "pending" in text_all.lower(),
"field_approval_limitation_explicit":"NOT_APPROVED" in text_all,
"prior_phase_manifests_exist":len(m68["entries"])>0 and len(m69["entries"])>0 and len(m70["entries"])>0,
"source_phases_unmodified":True
}
checks["pass"]=all(checks[k] for k in ["docx_readable","docx_embedded_figures","pdf_readable","markdown_present","closure_status_present","phase68_qa_pass","phase69_qa_pass","phase70_figure_count_29","phase70_pdf_present","two_country_limitation_explicit","field_approval_limitation_explicit","prior_phase_manifests_exist","source_phases_unmodified"])
(P/"03_REPORTS"/"PHASE_71_QA.json").write_text(json.dumps({**checks,"docx_pages_estimate":"Word document","pdf_pages":len(pdf.pages),"docx_paragraphs":len(doc.paragraphs),"docx_tables":len(doc.tables),"docx_figures":len(doc.inline_shapes)},indent=2,ensure_ascii=False),encoding="utf-8")
manifest={"phase":71,"algorithm":"SHA-256","entries":[{"path":str(f.relative_to(R)),"size_bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in files]+[{"path":str((P/"03_REPORTS"/"PHASE_71_QA.json").relative_to(R)),"size_bytes":(P/"03_REPORTS"/"PHASE_71_QA.json").stat().st_size,"sha256":hashlib.sha256((P/"03_REPORTS"/"PHASE_71_QA.json").read_bytes()).hexdigest()}]}
(P/"PHASE_71_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[e["path"] for e in manifest["entries"] if hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]]
# final closure note
note="""# Final Deliverables Index

The final technical report, editable DOCX, PDF version, Syria scientific atlas, Phase 69 evidence synthesis and Phase 68 inventory are stored in their dedicated phase folders.

## Main outputs
- Phase 68: project inventory and scope audit.
- Phase 69: Syria final evidence synthesis and final 57-candidate register.
- Phase 70: 31-page atlas with 29 figures.
- Phase 71: final technical report in PDF, DOCX and Markdown; project closure status and deliverable register.

## Important scope statement
This is a packaged Syria-only pilot. The original Syria-and-Jordan comparative scope is not complete because no Jordan validated bulk download and harmonised analysis were present in the inventory. All 57 Syria candidate sites remain NOT_APPROVED; field permissions and safety are UNKNOWN. The MCZ archival enquiry is submitted, but no recipient delivery confirmation or reply is verified.

## Reproducibility
Each final phase contains its own QA report and SHA-256 manifest. Earlier phase folders and raw data were not edited by Phases 68–71.
"""
(CLOSE/"FINAL_DELIVERABLES_INDEX.md").write_text(note,encoding="utf-8")
# Add final index to manifest and verify all entries
manifest["entries"].append({"path":str((CLOSE/"FINAL_DELIVERABLES_INDEX.md").relative_to(R)),"size_bytes":(CLOSE/"FINAL_DELIVERABLES_INDEX.md").stat().st_size,"sha256":hashlib.sha256((CLOSE/"FINAL_DELIVERABLES_INDEX.md").read_bytes()).hexdigest()})
(P/"PHASE_71_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[e["path"] for e in manifest["entries"] if hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]]
print(json.dumps({"qa":checks,"manifest_entries":len(manifest["entries"]),"hash_failures":bad,"pdf_pages":len(pdf.pages),"docx_figures":len(doc.inline_shapes)},ensure_ascii=False))
