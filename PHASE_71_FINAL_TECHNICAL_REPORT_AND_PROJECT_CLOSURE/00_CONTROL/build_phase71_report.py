from pathlib import Path
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,Image,PageBreak,KeepTogether
from PIL import Image as PILImage
import json,csv,hashlib,datetime,os
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE"
OUT=P/"01_FINAL_REPORT"
CLOSE=P/"02_PROJECT_CLOSURE"
# Final report text
title="Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan"
subtitle="Final Technical Report — Syria Pilot and Project Closure Status"
abstract=("This report consolidates the available project evidence on the geographic distribution and metadata quality of GBIF biodiversity occurrence records in Syria, and the resulting desktop monitoring-design framework. The Syrian analytical subset contains 78,047 records within the Natural Earth country polygon, distributed across 2,289 equal-area hexagons at 10 km scale (EPSG:6933). A total of 1,237 cells contain at least one record and 1,052 contain none. Dataset concentration is substantial: the top ten datasets contribute 81.493% of records. Metadata limitations are also material: 84.409% of records lack reported coordinate uncertainty and 98.733% lack sampling-protocol metadata. Spatially blocked modelling has limited explanatory power and residual spatial structure; a residual correction was tested and rejected. A 57-cell Syria pilot candidate frame (30 primary, 27 reserve) was screened with Sentinel-2 imagery and integrated in Phase 18, but no site is field-approved. The inventory found no corresponding Jordan bulk download or harmonised analysis. The defensible output is therefore a Syria-only observation-coverage pilot, not a completed comparative Syria–Jordan assessment, biodiversity census, species-absence map, or field-authorised priority plan.")
keywords="GBIF; biodiversity occurrence records; observation coverage; sampling bias; environmental representation; Syria; Jordan; monitoring design"
sections=[
("1. Introduction","The project was designed to assess where biodiversity occurrence records have been documented in Syria and Jordan, how record coverage varies in space and time, how strongly the observed pattern is affected by source and accessibility biases, and where additional monitoring may be useful. The analysis treats GBIF occurrences as records of reported events, not as direct measurements of abundance, true species richness, occupancy or ecosystem condition."),
("2. Geographic scope and data acquisition","The established analytical backbone is Syria-only. The GBIF archive is download 0018211-261118162104854 (DOI 10.15468/dl.db66ec) and contains 171,706 archive rows. Of 98,792 coordinate-bearing rows, 78,047 fell within the Natural Earth Admin 0 Syria polygon and 20,745 fell outside. The in-country 78,047-record subset was used for subsequent analysis. Country polygon membership is a scope screen and does not prove positional accuracy. The study grid comprises 2,289 hexagonal cells at 10 km scale in EPSG:6933."),
("3. Data processing and analytical methods","The workflow includes archive QA and point-in-polygon filtering; taxonomic, temporal, coordinate and dataset profiling; record-coverage mapping; source stratification; accessibility and population context; ESA WorldCover 2021 and Copernicus DEM terrain context; five-fold spatially blocked predictive diagnostics using 50 km spatial blocks; source-removal sensitivity; environmental representation metrics across land-cover/elevation strata; record metadata completeness; and a monitoring-design framework. The later candidate workflow selected 30 primary and 27 reserve cells across 23 observed environmental strata, then added Sentinel-2 L2A site-chip screening and Phase 18 integration. The final candidate register is carried forward without altering the source Phase 18 data."),
("4. Results: observation footprint","Across 2,289 cells, 1,237 (54.04%) contain one or more GBIF records and 1,052 (45.96%) contain none. The grid area within cells containing records is 102,294.06 km2; the area within no-record cells is 83,645.54 km2. This binary footprint counts a cell with one occurrence as represented; it does not imply adequate survey effort. No-record cells are observation-coverage gaps, not confirmed absences."),
("5. Results: dataset and spatial bias","The top ten datasets account for 81.493% of the in-country analytical records. The four largest account for 41,591 records (53.29%): crop-wild-relative distribution data, iNaturalist, SINGER and eBird. These sources have different data-generation and sampling processes. In five-fold 50 km spatially blocked validation, the all-record model achieved out-of-fold R2 of 0.059. Residual Moran's I was 0.1162 (499-permutation p=0.002), indicating remaining spatial structure. A residual-kernel correction increased MAE from 32.65 to 39.33 and was rejected. No corrected occurrence surface is used."),
("6. Results: environmental representation","The analysis identified 23 observed combinations of dominant land-cover class and elevation band. Bare/sparse vegetation has 37.53% area coverage by cells with at least one GBIF record, with approximately 62,939 km2 in cells without records. The lower-middle elevation band has the lowest area coverage (48.45%) and approximately 23,984 km2 without records. These are descriptive, raw record-footprint metrics, not effort-corrected estimates. Dominant land-cover labels simplify mixed 10 km cells and environmental layers are temporally mismatched with the multi-decadal occurrence archive."),
("7. Results: record metadata quality","Of 78,047 records, 65,879 (84.409%) lack reported coordinate uncertainty; 22,108 (28.327%) lack event year; 44,313 (56.777%) lack recorder metadata; and 77,058 (98.733%) lack sampling-protocol metadata. Missing coordinate uncertainty means unknown positional precision, not zero uncertainty. The GBIF geospatial-issue flag is not a comprehensive independent coordinate audit. These limitations constrain temporal trend analysis, spatial precision filtering and reconstruction of survey effort."),
("8. Syria pilot monitoring design","Phase 13 created 30 primary and 27 reserve candidate cells across 23 environmental strata. Phases 16–17 added desktop protected-area/imagery screening and extracted usable Sentinel-2 chips for all 57 candidates. Phase 18 integrated all candidates in a CSV and GeoPackage; its QA reports 57 rows and spatial features, all satellite metrics matched, and no manifest hash failures. Nineteen candidates fall in cells with no GBIF records. Satellite NDVI/NDWI and RGB imagery are screening context only, not habitat suitability or ecological validation. All 57 candidates remain NOT_APPROVED; permission and safety are UNKNOWN. No field visits or protocol-based non-detection surveys are documented."),
("9. Taxonomic and historical evidence stream","Subsequent phases conducted taxonomic reconciliation, candidate-level taxon linkage, literature discovery and historical locality/specimen research. These results support evidence triage and provenance review but do not establish current occupancy or comprehensive species ecology. Manual taxonomic decisions and expert ecological validation remain incomplete. The six MCZ Entomology specimens carrying the locality text Bahr Ataibe 135-c remain an unresolved archival matter. Phase 67 records that an enquiry was submitted to the museum contacts; recipient inbox delivery and a reply are not verified. This external response is not required to package the Syria coverage assessment."),
("10. Jordan status and project scope","The Phase 01 GBIF discovery snapshot reported 226,610 Jordan records and 193,440 coordinate-bearing records. These are API discovery counts, not a registered downloaded and validated archive. The project inventory found no Jordan bulk-download DOI, cleaned analytical subset, harmonised 10 km grid, source-bias model, or integrated candidate screening. No Syria–Jordan comparative result is therefore reported. The original two-country scope remains incomplete until Jordan is acquired, validated and analysed using equivalent methods."),
("11. Conclusions","The project has established a reproducible Syria-only assessment of GBIF observation coverage, dataset concentration, spatial-model limitations, environmental representation and metadata quality, together with a 57-cell desktop monitoring candidate frame and satellite screening. It has not established true species richness, abundance, occupancy, confirmed species absence, habitat suitability, a validated ecological priority ranking, or field-approved sites. The Syria pilot is ready for technical reporting and atlas use. The two-country comparison, Jordan analysis, field validation and institutional MCZ response remain open."),
("12. Data availability and reproducibility","The Syrian GBIF archive is identified by DOI 10.15468/dl.db66ec. The final candidate register and synthesis input SHA-256 register are in Phase 69; the 29-figure scientific atlas and figure register are in Phase 70. The Phase 18 GeoPackage remains the canonical integrated spatial layer. Phase 68 contains the full project inventory. Raw inputs and earlier phase outputs were not overwritten. Data source licensing and attribution should be carried forward from the individual source registers before public redistribution.")
]
# DOCX
doc=Document()
sec=doc.sections[0]
sec.top_margin=Inches(.7);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.8);sec.right_margin=Inches(.8)
styles=doc.styles
styles["Normal"].font.name="Arial";styles["Normal"].font.size=Pt(10)
styles["Title"].font.name="Arial";styles["Title"].font.size=Pt(23)
styles["Heading 1"].font.name="Arial";styles["Heading 1"].font.size=Pt(15)
p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=p.add_run(title);run.bold=True;run.font.size=Pt(22)
p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
run=p.add_run(subtitle);run.italic=True;run.font.size=Pt(14)
p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.add_run("26 November 2026").font.size=Pt(11)
doc.add_paragraph("")
doc.add_heading("Abstract",level=1);doc.add_paragraph(abstract)
doc.add_paragraph("Keywords: "+keywords)
doc.add_page_break()
doc.add_heading("Key results at a glance",level=1)
table=doc.add_table(rows=1,cols=3);table.alignment=WD_TABLE_ALIGNMENT.CENTER;table.style="Light Shading Accent 1"
for c,t in zip(table.rows[0].cells,["Indicator","Result","Interpretation"]): c.text=t
for row in [
("Syria analytical subset","78,047 records","Inside Natural Earth Syria polygon"),
("Analysis grid","2,289 hexagons","10 km; EPSG:6933"),
("Cells with records","1,237 (54.04%)","Observation footprint only"),
("Cells without records","1,052 (45.96%)","Not confirmed species absence"),
("Top 10 dataset share","81.493%","Strong source concentration"),
("Coordinate uncertainty missing","84.409%","Unknown precision"),
("Sampling protocol missing","98.733%","Effort reconstruction constrained"),
("Pilot candidates","30 primary + 27 reserve","All NOT_APPROVED"),
("Satellite chips","57 / 57","Screening only"),
("Jordan harmonised analysis","Not found","Two-country comparison pending")]:
 cells=table.add_row().cells
 for c,t in zip(cells,row):c.text=t
for h,txt in sections:
 doc.add_heading(h,level=1);doc.add_paragraph(txt)
 if h.startswith("8. Syria"):
  for im,cap in [
   (R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"03_MAPS"/"SYRIA_PILOT_STRATIFIED_CANDIDATES.png","Figure 1. Syria pilot candidate cells (30 primary; 27 reserve); no field approval."),
   (R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"03_DIAGNOSTIC_MAPS"/"PHASE18_GBIF_GAP_FLAG.png","Figure 2. Integrated GBIF record-gap flag; no-record cells do not prove absence.")]:
   if im.exists():
    doc.add_picture(str(im),width=Inches(5.9))
    cp=doc.add_paragraph(cap);cp.alignment=WD_ALIGN_PARAGRAPH.CENTER
# Header/footer
for s in doc.sections:
 s.header.paragraphs[0].text="Biodiversity Observation Coverage — Syria Pilot"
 s.footer.paragraphs[0].text="Final Technical Report | 26 November 2026"
docx=OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.docx"
doc.save(docx)
# Markdown version
md="# "+title+"\n\n## "+subtitle+"\n\n**Date:** 26 November 2026\n\n## Abstract\n\n"+abstract+"\n\n**Keywords:** "+keywords+"\n\n"
md+="## Key results\n\n| Indicator | Result | Interpretation |\n|---|---|---|\n"
for row in [("Syria analytical subset","78,047 records","Inside Natural Earth Syria polygon"),("Analysis grid","2,289 hexagons","10 km; EPSG:6933"),("Cells with records","1,237 (54.04%)","Observation footprint only"),("Cells without records","1,052 (45.96%)","Not confirmed species absence"),("Top 10 dataset share","81.493%","Strong source concentration"),("Coordinate uncertainty missing","84.409%","Unknown precision"),("Sampling protocol missing","98.733%","Effort reconstruction constrained"),("Pilot candidates","30 primary + 27 reserve","All NOT_APPROVED"),("Satellite chips","57 / 57","Screening only"),("Jordan harmonised analysis","Not found","Two-country comparison pending")]:
 md+="| "+" | ".join(row)+" |\n"
for h,t in sections:md+="\n## "+h+"\n\n"+t+"\n"
(OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.md").write_text(md,encoding="utf-8")
# PDF using Platypus
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="RptTitle",parent=styles["Title"],fontSize=20,leading=25,alignment=TA_CENTER,spaceAfter=10))
styles.add(ParagraphStyle(name="RptSub",parent=styles["Normal"],fontSize=13,leading=18,alignment=TA_CENTER,spaceAfter=10))
styles.add(ParagraphStyle(name="RptBody",parent=styles["BodyText"],fontSize=9,leading=13,spaceAfter=7))
styles.add(ParagraphStyle(name="RptH",parent=styles["Heading2"],fontSize=13,leading=16,spaceBefore=9,spaceAfter=5))
styles.add(ParagraphStyle(name="RptSmall",parent=styles["BodyText"],fontSize=8,leading=10))
story=[Spacer(1,25*mm),Paragraph(title,styles["RptTitle"]),Paragraph(subtitle,styles["RptSub"]),Paragraph("26 November 2026",styles["RptSub"]),Spacer(1,12*mm),Paragraph("<b>Abstract</b>",styles["RptH"]),Paragraph(abstract,styles["RptBody"]),Paragraph("<b>Keywords:</b> "+keywords,styles["RptBody"]),PageBreak(),Paragraph("Key results at a glance",styles["RptH"])]
data=[["Indicator","Result","Interpretation"],["Syria analytical subset","78,047 records","Inside Natural Earth Syria polygon"],["Analysis grid","2,289 hexagons","10 km; EPSG:6933"],["Cells with records","1,237 (54.04%)","Observation footprint only"],["Cells without records","1,052 (45.96%)","Not confirmed species absence"],["Top 10 dataset share","81.493%","Strong source concentration"],["Coordinate uncertainty missing","84.409%","Unknown precision"],["Sampling protocol missing","98.733%","Effort reconstruction constrained"],["Pilot candidates","30 primary + 27 reserve","All NOT_APPROVED"],["Satellite chips","57 / 57","Screening only"],["Jordan harmonised analysis","Not found","Two-country comparison pending"]]
t=Table(data,colWidths=[48*mm,43*mm,84*mm],repeatRows=1)
t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#D9E2F3")),("GRID",(0,0),(-1,-1),.35,colors.grey),("VALIGN",(0,0),(-1,-1),"TOP"),("FONTSIZE",(0,0),(-1,-1),8),("LEFTPADDING",(0,0),(-1,-1),5),("RIGHTPADDING",(0,0),(-1,-1),5),("TOPPADDING",(0,0),(-1,-1),4),("BOTTOMPADDING",(0,0),(-1,-1),4)]))
story += [t,Spacer(1,7*mm)]
for h,txt in sections:
 story.append(Paragraph(h,styles["RptH"]));story.append(Paragraph(txt,styles["RptBody"]))
 if h.startswith("8. Syria"):
  for im,cap in [
   (R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"03_MAPS"/"SYRIA_PILOT_STRATIFIED_CANDIDATES.png","Figure 1. Syria pilot candidate cells; all remain NOT_APPROVED."),
   (R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"03_DIAGNOSTIC_MAPS"/"PHASE18_GBIF_GAP_FLAG.png","Figure 2. Integrated GBIF gap flag; not a species absence map.")]:
   with PILImage.open(im) as pic: iw,ih=pic.size
   scale=min((170*mm)/iw,(95*mm)/ih)
   story.append(Image(str(im),width=iw*scale,height=ih*scale))
   story.append(Paragraph(cap,styles["RptSmall"]))
pdf=OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.pdf"
def footer(c,d):
 c.saveState();c.setFont("Helvetica",8);c.drawString(15*mm,8*mm,"Syria Pilot — Final Technical Report");c.drawRightString(195*mm,8*mm,str(d.page));c.restoreState()
SimpleDocTemplate(str(pdf),pagesize=A4,rightMargin=15*mm,leftMargin=15*mm,topMargin=15*mm,bottomMargin=15*mm,title=title,author="Project research team").build(story,onFirstPage=footer,onLaterPages=footer)
# Closure status and deliverable register
closure="""# Project Closure Status

**Overall status: DELIVERABLES_PACKAGED_WITH_SCOPE_LIMITATIONS — ORIGINAL TWO-COUNTRY SCOPE NOT YET COMPLETE**

## Completed and packaged
- Phase 68: complete inventory of 3,337 project files and SHA-256 evidence register.
- Phase 69: Syria pilot final evidence synthesis, final 57-candidate register, input provenance and evidence status matrix.
- Phase 70: 31-page scientific atlas with 29 figures.
- Phase 71: final technical report in Markdown, DOCX and PDF; closure register and QA.

## Completed scientific work
- Syria GBIF download and spatial country-scope screening.
- Syria 78,047-record analytical subset and 2,289-cell 10-km grid.
- Source, spatial, environmental, temporal and metadata diagnostics.
- Monitoring design framework and 57 desktop candidate sites.
- Sentinel-2 site-chip screening and Phase 18 integrated candidate layer.
- Taxonomic/literature/historical specimen evidence investigations; MCZ enquiry submitted.

## Open items that cannot be honestly marked complete
1. Jordan bulk GBIF acquisition and harmonised analysis.
2. Expert taxonomic/ecological validation and manual decisions.
3. Site-level safety, legal access, permissions and field approval.
4. Actual field deployment and protocol-based survey observations.
5. MCZ reply and any primary archival evidence.

## Final scientific wording
The work currently supports a Syria-only, source-aware assessment of GBIF observation coverage and a desktop monitoring-design pilot. It does not support a completed comparative Syria–Jordan assessment, a biodiversity census, true species-richness/abundance/occupancy estimates, confirmed absence, habitat suitability, a validated ecological priority ranking, or field-approved sites.

## Recommended next phase if the two-country scope is retained
Acquire a reproducible Jordan GBIF archive with DOI and citation; perform the same country polygon and record-quality checks; harmonise grid and covariates; repeat Phases 03–18 for Jordan; then produce the regional comparison. This is new analytical work, not another audit of the already completed Syria outputs.
"""
(CLOSE/"PROJECT_CLOSURE_STATUS.md").write_text(closure,encoding="utf-8")
deliverables=[
["Phase 68","Project inventory","PHASE_68_FINAL_PROJECT_INVENTORY/02_REPORTS/PHASE_68_REPORT.md","PASS_WITH_SCOPE_LIMITATIONS"],
["Phase 69","Syria evidence synthesis","PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS/03_REPORTS/SYRIA_FINAL_EVIDENCE_SYNTHESIS.md","PASS_WITH_SCOPE_LIMITATIONS"],
["Phase 69","Final candidate register","PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS/01_FINAL_TABLES/SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv","57 rows; 30 primary; 27 reserve"],
["Phase 70","Scientific map atlas","PHASE_70_SCIENTIFIC_ATLAS/01_ATLAS/SYRIA_SCIENTIFIC_MAP_ATLAS.pdf","31 pages; 29 figures"],
["Phase 70","Figure register","PHASE_70_SCIENTIFIC_ATLAS/02_FIGURE_REGISTER/ATLAS_FIGURE_REGISTER.csv","29 figures"],
["Phase 71","Final technical report PDF","PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE/01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_PILOT.pdf","Created"],
["Phase 71","Final technical report DOCX","PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE/01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_PILOT.docx","Created"],
["Phase 71","Final technical report Markdown","PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE/01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_PILOT.md","Created"],
["Phase 71","Project closure status","PHASE_71_FINAL_TECHNICAL_REPORT_AND_PROJECT_CLOSURE/02_PROJECT_CLOSURE/PROJECT_CLOSURE_STATUS.md","Two-country scope pending"]]
with (CLOSE/"FINAL_DELIVERABLE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f);w.writerow(["phase","deliverable","path","status"]);w.writerows(deliverables)
print(json.dumps({"docx_exists":docx.exists(),"docx_bytes":docx.stat().st_size,"pdf_exists":pdf.exists(),"pdf_bytes":pdf.stat().st_size,"markdown_exists":(OUT/"FINAL_TECHNICAL_REPORT_SYRIA_PILOT.md").exists(),"closure_exists":(CLOSE/"PROJECT_CLOSURE_STATUS.md").exists(),"deliverables":len(deliverables)},ensure_ascii=False))
