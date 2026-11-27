from pathlib import Path
import json,csv,hashlib,datetime,zipfile,os
from xml.sax.saxutils import escape
import pandas as pd
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A3,landscape,A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image,PageBreak,Table,TableStyle,KeepTogether

R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE"
def readj(rel): return json.loads((R/rel).read_text(encoding="utf-8"))
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def fmt(x,d=2):
 try:return f"{float(x):,.{d}f}"
 except:return "Not available"

S=readj("PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS/03_REPORTS/SYRIA_FINAL_EVIDENCE_SUMMARY.json")["syria"]
J72=readj("PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/03_QA/GBIF_JORDAN_API_ACQUISITION_SUMMARY.json")
J72Q=readj("PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/03_QA/PHASE_72_QA.json")
J73=readj("PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID/04_REPORTS/PHASE_73_SUMMARY.json")
J74=readj("PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS/04_REPORTS/PHASE_74_SUMMARY.json")["profile"]
J76=readj("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/05_REPORTS/PHASE_76_SUMMARY.json")
J77=readj("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/04_REPORTS/PHASE_77_SUMMARY.json")
J77Q=readj("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/04_REPORTS/PHASE_77_QA.json")
J75=readj("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/04_REPORTS/SYRIA_JORDAN_COMPARATIVE_SUMMARY.json")
J75Q=readj("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/04_REPORTS/PHASE_75_QA.json")
if not all(J72Q.get("checks",{}).values()): raise RuntimeError("Phase72 QA is not fully passing")
if not J77Q.get("pass"): raise RuntimeError("Phase77 candidate QA is not passing")
if not J75Q.get("pass"): raise RuntimeError("Phase75 comparative QA is not passing")

s_records=int(S["in_country_analytical_records"])
s_cells=int(S["grid_cells"]); s_with=int(S["cells_with_records"]); s_without=int(S["cells_without_records"])
s_cov=float(S["cells_with_records_pct"])
j_records=int(J73["inside_jordan_polygon"]); j_cells=int(J73["grid_cells"])
j_with=int(J73["cells_with_records"]); j_without=int(J73["cells_without_records"])
j_cov=100*j_with/j_cells if j_cells else 0
s_primary=30; s_reserve=27
j_primary=int(J77["primary_candidates"]); j_reserve=int(J77["reserve_candidates"])
retrieval_date="26 November 2026"
metrics=[
("In-country coordinate records",s_records,j_records,"Country polygon screen; API/bulk snapshot counts"),
("10-km hexagonal grid cells",s_cells,j_cells,"EPSG:6933; clipped to Natural Earth country boundary"),
("Cells with >=1 record",s_with,j_with,"Binary observation footprint only"),
("Cells with no records",s_without,j_without,"Observation-coverage gap; not confirmed species absence"),
("Cells with records (%)",s_cov,j_cov,"Share of grid cells with >=1 record"),
("Top-four dataset share (%)",S["top4_dataset_share_pct"],J74["top4_dataset_share_pct"],"Source concentration"),
("Top-ten dataset share (%)",S["top10_dataset_share_pct"],J74["top10_dataset_share_pct"],"Source concentration"),
("Missing coordinate uncertainty (%)",S["coordinate_uncertainty_missing_pct"],J74["coordinate_uncertainty_missing_pct"],"Unknown positional precision"),
("Missing event year (%)",S["event_year_missing_pct"],J74["missing_year_pct"],"Temporal metadata completeness"),
("Missing recorder (%)",S["recorder_missing_pct"],100*J74["missing_recordedBy"]/J74["records"],"Recorder metadata completeness"),
("Missing sampling protocol (%)",S["sampling_protocol_missing_pct"],100*J74["missing_samplingProtocol"]/J74["records"],"Effort metadata completeness"),
("Environmental strata used for candidate design",23,J77["environmental_strata"],"Valid dominant land-cover × elevation strata used for stratified candidates"),
("Primary desktop candidates",s_primary,j_primary,"Planning candidates only; not field-approved"),
("Reserve desktop candidates",s_reserve,j_reserve,"Alternative planning cells; not field-approved")
]
# Markdown report
report=P/"01_FINAL_REPORT"/"FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.md"
lines=[]
lines += ["# Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",
"",
"**Final regional technical report**",
"",
"**Status:** REGIONAL_DESKTOP_ASSESSMENT_COMPLETE_WITH_SCOPE_LIMITATIONS",
"",
"**Assessment date:** 26 November 2026",
"",
"## Abstract",
"",
f"This study assesses the spatial footprint, source concentration and metadata completeness of georeferenced GBIF occurrence records in Syria and Jordan using a common 10-km equal-area hexagonal framework. The established Syria analytical subset contains {s_records:,} in-country records across {s_cells:,} grid cells, of which {s_with:,} ({fmt(s_cov)}%) contain at least one record. The Jordan public API snapshot yielded {int(J72['records_retrieved']):,} coordinate-bearing records; {j_records:,} fall inside the Natural Earth Jordan polygon and were assigned to a {j_cells:,}-cell grid, of which {j_with:,} ({fmt(j_cov)}%) contain records. Dataset concentration and missing metadata are substantial and differ between countries. ESA WorldCover and Copernicus DEM covariates support a Jordan environmental representation screen and a stratified desktop candidate frame. The two country datasets have different acquisition provenance: Syria uses a registered GBIF bulk download (DOI 10.15468/dl.db66ec), while Jordan uses a dated public occurrence-search API snapshot without a download DOI. Results therefore describe documented observation coverage, not abundance, true species richness, occupancy, ecological condition or confirmed species absence. Candidate sites are not field-approved; field safety, permissions and ecological validation remain outstanding.",
"",
"## 1. Study purpose and scope",
"",
"The project evaluates where biodiversity occurrence records are documented, how unevenly records are distributed across space, how strongly the record footprint is dominated by particular datasets, and where future standardised monitoring may improve geographic and environmental representation. The final regional assessment covers Syria and Jordan, while explicitly retaining country-specific acquisition and data-quality limitations.",
"",
"## 2. Data sources and acquisition provenance",
"",
f"- **Syria:** GBIF registered occurrence download 0018211-261118162104854; DOI https://doi.org/10.15468/dl.db66ec. The established analytical subset contains {s_records:,} coordinate-bearing records inside the Natural Earth Syria polygon.",
f"- **Jordan:** GBIF public occurrence-search API query country=JO AND hasCoordinate=true. Initial and final API count: {int(J72['initial_count']):,} and {int(J72['final_count']):,}; rows retrieved: {int(J72['records_retrieved']):,}. The raw response pages, query partitions, page-level SHA-256 values and selected-field CSV are retained in Phase 72. This is not a registered GBIF bulk download and has no GBIF download DOI.",
"- **Country boundaries:** Natural Earth Admin 0 Countries 1:10m v5.1.1; point-in-polygon country screening was applied independently for each country.",
"- **Environmental context:** ESA WorldCover 2021 v200 (DOI 10.5281/zenodo.7254221; CC BY 4.0) and Copernicus DEM GLO-30 (DOI 10.5270/ESA-c5d3d65). WorldCover was aggregated to a 100-m equal-area processing grid; Copernicus DEM was resampled to 100 m.",
"",
"## 3. Harmonised spatial framework",
"",
"Both countries use 10-km across-flats hexagons in EPSG:6933, clipped to their respective Natural Earth national polygons. Each cell is assigned a count of coordinate-bearing GBIF records and related source/metadata diagnostics. A cell with one record is classed as represented for the binary footprint; this does not mean the cell has been adequately surveyed.",
"",
"## 4. Comparative results",
"",
"| Metric | Syria | Jordan | Interpretation |",
"|---|---:|---:|---|"]
for name,sv,jv,interp in metrics:
    lines.append(f"| {name} | {fmt(sv,2)} | {fmt(jv,2)} | {interp} |")
lines += ["",
"### 4.1 Observation footprint",
"",
f"Syria has {s_with:,} grid cells with at least one record and {s_without:,} without records. Jordan has {j_with:,} cells with records and {j_without:,} without records. These are record-footprint metrics. The no-record cells identify geographic coverage gaps in the available occurrence database; they do not establish that species are absent. Conversely, a cell with records may still have low taxonomic, seasonal or methodological coverage.",
"",
"### 4.2 Source concentration and metadata",
"",
f"The top four datasets contribute {fmt(S['top4_dataset_share_pct'])}% of Syria's analytical records and {fmt(J74['top4_dataset_share_pct'])}% of Jordan's in-country records. Missing coordinate-uncertainty metadata affects {fmt(S['coordinate_uncertainty_missing_pct'])}% of Syria records and {fmt(J74['coordinate_uncertainty_missing_pct'])}% of Jordan records. Missing event-year and sampling-protocol information limits temporal interpretation and reconstruction of survey effort. Missing coordinate uncertainty must be interpreted as unknown precision, not zero uncertainty.",
"",
"### 4.3 Environmental representation",
"",
f"Jordan's environmental screen produced {int(J76['joint_strata_count'])} joint land-cover × elevation combinations, including any explicit no-data class; {int(J77['environmental_strata'])} valid strata with complete covariates were used for candidate design. WorldCover tile URLs returning HTTP 200: {int(J76['worldcover_tiles_url_ok'])}; Copernicus DEM tile URLs returning HTTP 200: {int(J76['dem_tiles_url_ok'])}. Any failed remote tiles are explicitly recorded in the Phase 76 source register. The Syria candidate design used 23 observed land-cover/elevation strata. These are descriptive groupings, not ecological zones or habitat-suitability classes.",
"",
"### 4.4 Desktop monitoring candidates",
"",
f"The Syria pilot retains 30 primary and 27 reserve candidate cells. Jordan's Phase 77 design produced {j_primary} primary and {j_reserve} reserve candidates across {int(J77['environmental_strata'])} observed environmental strata (eligible cells with complete WorldCover and DEM covariates: {int(J77['cells_with_complete_environmental_covariates']):,}). The method allocates one primary cell per stratum, distributes remaining allocations approximately in proportion to stratum size, and uses deterministic maximin spacing within strata. Candidate centroids are planning coordinates only.",
"",
"## 5. Scientific interpretation",
"",
"The comparison is an assessment of documented occurrence-record coverage and data characteristics. It is not a biodiversity census and does not estimate abundance, true species richness, occupancy, population trends or ecosystem condition. Dataset concentration reflects the composition of available sources and their collection processes; it is not by itself evidence that a dataset is invalid. Differences in the proportions of cells with records should not be interpreted as differences in biodiversity between countries.",
"",
"## 6. Limitations and unresolved work",
"",
"1. **Acquisition asymmetry:** Syria is based on a registered GBIF bulk download; Jordan is based on a public API snapshot. The snapshots are not perfectly synchronised and the Jordan API result can change over time. No Jordan download DOI is available for this acquisition.",
"2. **Coordinate precision:** A large fraction of records lack reported coordinate uncertainty. Point-in-polygon checks validate national assignment against the chosen boundary but do not establish positional accuracy at the collection site.",
"3. **Taxonomy and source bias:** Taxonomic reconciliation and literature evidence work are retained in earlier phases, but expert/manual taxonomic and ecological decisions remain incomplete. Dataset concentration and occurrence counts are not effort-corrected.",
"4. **Environmental layers:** WorldCover and DEM products are temporally and semantically different from multi-decadal occurrence records. Dominant land cover simplifies mixed 10-km cells; the Copernicus DEM is a digital surface model, not a bare-earth terrain model. Remote tile failures are documented.",
"5. **Field validation:** No site has field approval. Safety, access, legal permissions, target taxa, methods, seasons, replication, budget and expert review remain unresolved. No field deployment or protocol-completed non-detection surveys are documented.",
"6. **Historical MCZ evidence:** The archival enquiry concerning six MCZ Entomology records labelled “Bahr Ataibe 135-c” was submitted on 26 November 2026 and recorded in Phase 67. Gmail Sent verifies submission to Gmail, not delivery to recipient inboxes; no museum reply or primary archival evidence is yet verified.",
"",
"## 7. Recommendations",
"",
"- Treat the present outputs as a regional desktop observation-coverage baseline and preserve the acquisition date and provenance of the Jordan API snapshot.",
"- If a fully DOI-citable Jordan dataset is required, acquire a registered GBIF bulk download and rerun the Jordan validation and harmonised summaries against that frozen archive.",
"- Prioritise expert review of target taxa and sampling methods before any field deployment.",
"- Complete independent safety, access and permit checks for all candidate cells; verify exact habitat and field coordinates on the ground.",
"- Implement standardised repeat surveys with recorded effort, observer, method, date, weather and detection/non-detection outcomes.",
"- Update the MCZ historical evidence stream only if a museum reply or genuinely independent primary source becomes available; do not repeat already exhausted locality searches without new evidence.",
"",
"## 8. Reproducibility and data availability",
"",
"All phase outputs are retained in the project root with phase-specific QA and SHA-256 manifests. Phase 72 preserves Jordan API page responses and page hashes; Phases 73–77 preserve country validation, grids, metadata/source diagnostics, environmental covariates, maps and candidate registers. The final atlas figure register records each figure's source path, dimensions, file size and SHA-256 hash.",
"",
"**Syria data:** GBIF download DOI 10.15468/dl.db66ec.  ",
"**Jordan data:** Public GBIF occurrence-search API snapshot, query country=JO AND hasCoordinate=true, acquired 26 November 2026; raw page archive and checksums retained locally; no download DOI.  ",
"**Environmental data:** ESA WorldCover 2021 v200, DOI 10.5281/zenodo.7254221; Copernicus DEM GLO-30, DOI 10.5270/ESA-c5d3d65.",
"",
"## Overall conclusion",
"",
f"The project now supports a source-aware, two-country desktop assessment of where GBIF occurrence records are documented across Syria and Jordan, how that record footprint is distributed across a common 10-km equal-area grid, how concentrated the records are by dataset, and how metadata gaps constrain interpretation. The study also provides descriptive environmental representation outputs and stratified desktop candidate frames for both countries. It does not establish true biodiversity absence or richness, and it does not authorise fieldwork. The original regional desktop-analysis scope is packaged with explicit data-provenance and validation limitations; field and expert validation remain future work.",
""]
report.write_text("\n".join(lines),encoding="utf-8")

# Comparison CSV and machine-readable summary
with (P/"01_FINAL_REPORT"/"FINAL_SYRIA_JORDAN_COMPARATIVE_METRICS.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["metric","Syria","Jordan","interpretation"]);w.writeheader()
    for name,sv,jv,interp in metrics:w.writerow({"metric":name,"Syria":sv,"Jordan":jv,"interpretation":interp})
summary={"status":"REGIONAL_DESKTOP_ASSESSMENT_COMPLETE_WITH_SCOPE_LIMITATIONS","assessment_date":retrieval_date,"syria":{"records":s_records,"grid_cells":s_cells,"cells_with_records":s_with,"cells_without_records":s_without,"cell_coverage_pct":s_cov,"primary_candidates":s_primary,"reserve_candidates":s_reserve},"jordan":{"api_initial_count":J72["initial_count"],"api_final_count":J72["final_count"],"records_retrieved":J72["records_retrieved"],"records_inside_country":j_records,"grid_cells":j_cells,"cells_with_records":j_with,"cells_without_records":j_without,"cell_coverage_pct":j_cov,"primary_candidates":j_primary,"reserve_candidates":j_reserve,"environmental_strata":J77["environmental_strata"]},"acquisition_asymmetry":{"syria":"Registered GBIF bulk download DOI 10.15468/dl.db66ec","jordan":"Public occurrence-search API snapshot; no GBIF download DOI"},"field_approved_sites":0,"mcz_reply_received":False,"limitations":["Occurrence records are not abundance, true richness, occupancy or ecosystem condition.","No-record cells do not prove species absence.","Jordan API snapshot is not a registered bulk download and is time-dependent.","All candidate sites remain unapproved; safety and permissions are unknown.","Expert taxonomic/ecological review and field validation remain outstanding."]}
(P/"01_FINAL_REPORT"/"FINAL_REGIONAL_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")

# Regional atlas: reuse Phase70 source register, then append Jordan and regional maps.
reg70=R/"PHASE_70_SCIENTIFIC_ATLAS"/"02_FIGURE_REGISTER"/"ATLAS_FIGURE_REGISTER.csv"
assets=[]
with reg70.open(encoding="utf-8-sig",newline="") as f:
    for x in csv.DictReader(f):
        assets.append((R/x["source_path"],x["title"],x["caption"],x["group"]))
new_assets=[
("PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID/03_MAPS/JORDAN_GBIF_10KM_HEX_RECORD_COVERAGE.png","Jordan GBIF record coverage","Distribution of Jordan coordinate-bearing GBIF records across the 10-km grid; no-record cells are observation-coverage gaps, not species absence.","Jordan observation coverage"),
("PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS/03_HEX_DIAGNOSTICS/JORDAN_HEX_SOURCE_DOMINANCE.png","Jordan source dominance","Dominant GBIF dataset share per Jordan grid cell; source concentration reflects data provenance and collection processes.","Jordan source bias"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/04_MAPS/JORDAN_DOMINANT_LANDCOVER.png","Jordan dominant land cover","ESA WorldCover 2021 dominant class aggregated to the 10-km grid; mixed classes are simplified.","Jordan environment"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/04_MAPS/JORDAN_MEAN_ELEVATION.png","Jordan mean elevation","Mean Copernicus DEM GLO-30 elevation per grid cell; the product is a digital surface model.","Jordan environment"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/04_MAPS/JORDAN_ENVIRONMENTAL_RECORD_COVERAGE.png","Jordan environmental record coverage","Occurrence-record counts displayed with the environmental grid; this is not habitat suitability.","Jordan environment"),
("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png","Jordan stratified desktop candidates","Primary and reserve planning cells across observed environmental strata; all remain NOT_APPROVED.","Jordan pilot design"),
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png","Regional GBIF record coverage","Syria and Jordan occurrence-record counts on the combined 10-km equal-area grid; acquisition provenance differs by country.","Regional comparison"),
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_BINARY_OBSERVATION_FOOTPRINT.png","Regional binary observation footprint","Cells with and without at least one GBIF record; no-record cells are not confirmed absences.","Regional comparison"),
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/03_REGIONAL_MAPS/SYRIA_JORDAN_CELL_COVERAGE_COMPARISON.png","Country grid-cell coverage comparison","Share of 10-km grid cells containing at least one GBIF record in each country.","Regional comparison")
]
for rel,title,cap,group in new_assets: assets.append((R/rel,title,cap,group))
missing=[str(f) for f,_,_,_ in assets if not f.exists()]
if missing: raise RuntimeError("Missing atlas image assets: "+repr(missing))
register=[]
for i,(f,title,cap,group) in enumerate(assets,1):
    with PILImage.open(f) as im:w,h=im.size
    register.append({"figure":i,"title":title,"group":group,"source_path":str(f.relative_to(R)),"width_px":w,"height_px":h,"size_bytes":f.stat().st_size,"sha256":sha(f),"caption":cap})
with (P/"02_REGIONAL_ATLAS"/"REGIONAL_ATLAS_FIGURE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=list(register[0].keys()));w.writeheader();w.writerows(register)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="RegCover",parent=styles["Title"],fontSize=27,leading=33,alignment=TA_CENTER,spaceAfter=16))
styles.add(ParagraphStyle(name="RegSub",parent=styles["Normal"],fontSize=14,leading=20,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name="RegMapTitle",parent=styles["Heading1"],fontSize=17,leading=21,spaceAfter=7))
styles.add(ParagraphStyle(name="RegCaption",parent=styles["BodyText"],fontSize=9,leading=13,spaceBefore=8))
styles.add(ParagraphStyle(name="RegNote",parent=styles["BodyText"],fontSize=10,leading=15,spaceAfter=8))
W,H=landscape(A3)
atlas=P/"02_REGIONAL_ATLAS"/"SYRIA_JORDAN_REGIONAL_SCIENTIFIC_ATLAS.pdf"
doc=SimpleDocTemplate(str(atlas),pagesize=(W,H),rightMargin=18*mm,leftMargin=18*mm,topMargin=15*mm,bottomMargin=15*mm,title="Syria and Jordan Regional Scientific Atlas",author="Biodiversity Observation Coverage Project")
story=[Spacer(1,34*mm),Paragraph("BIODIVERSITY OBSERVATION COVERAGE",styles["RegCover"]),Paragraph("Scientific Map Atlas — Syria and Jordan",styles["RegSub"]),Spacer(1,12*mm),Paragraph("Spatial record footprint • Dataset/source bias • Metadata completeness • Environmental representation • Desktop monitoring candidates",styles["RegSub"]),Spacer(1,18*mm),Paragraph(f"Syria: {s_records:,} analytical records • {s_cells:,} grid cells<br/>Jordan: {j_records:,} in-country API-snapshot records • {j_cells:,} grid cells<br/>Common grid: 10 km across-flats hexagons • EPSG:6933",styles["RegSub"]),Spacer(1,18*mm),Paragraph("Important: Syria uses a registered GBIF bulk download; Jordan uses a dated public API snapshot without a download DOI. This atlas presents observation-record coverage, not true biodiversity richness or abundance. All candidate cells remain unapproved for fieldwork.",styles["RegNote"]),PageBreak()]
story += [Paragraph("How to read the maps — scientific safeguards",styles["Heading1"]),Paragraph("GBIF occurrence records represent documented observations/specimens, not abundance, occupancy, true species richness or ecosystem condition. A cell without records is an observation-coverage gap, not confirmed species absence. A cell with records is not necessarily adequately surveyed.",styles["RegNote"]),Paragraph("The country datasets have different acquisition provenance and are not perfectly synchronised. Missing coordinate uncertainty is unknown positional precision. Environmental covariates are descriptive and temporally mismatched with the occurrence archive. Candidate centroids are planning locations only; field safety, access, permits, target taxa, methods and expert review remain outstanding.",styles["RegNote"]),PageBreak()]
for i,(f,title,cap,group) in enumerate(assets,1):
    with PILImage.open(f) as im: iw,ih=im.size
    scale=min((W-40*mm)/iw,(H-75*mm)/ih)
    story.append(Paragraph(f"Figure {i:02d} — {escape(title)}",styles["RegMapTitle"]))
    story.append(Paragraph("Section: "+escape(group),styles["RegNote"]))
    story.append(Image(str(f),width=iw*scale,height=ih*scale))
    story.append(Paragraph(escape(cap),styles["RegCaption"]))
    story.append(Paragraph("Source: "+escape(str(f.relative_to(R))),styles["RegNote"]))
    if i<len(assets):story.append(PageBreak())
def footer(canvas,doc):
    canvas.saveState();canvas.setFont("Helvetica",8);canvas.setFillColor(colors.HexColor("#555555"))
    canvas.drawString(18*mm,8*mm,"Biodiversity Observation Coverage — Syria and Jordan | Regional Atlas")
    canvas.drawRightString(W-18*mm,8*mm,f"Page {doc.page}");canvas.restoreState()
doc.build(story,onFirstPage=footer,onLaterPages=footer)

# DOCX and PDF technical report
mdtext=report.read_text(encoding="utf-8")
docx_path=P/"01_FINAL_REPORT"/"FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.docx"
from docx import Document
from docx.shared import Inches,Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT,WD_CELL_VERTICAL_ALIGNMENT
D=Document()
sec=D.sections[0];sec.top_margin=Inches(.65);sec.bottom_margin=Inches(.65);sec.left_margin=Inches(.75);sec.right_margin=Inches(.75)
D.add_heading("Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",0)
p=D.add_paragraph("Final Regional Technical Report");p.alignment=WD_ALIGN_PARAGRAPH.CENTER
D.add_paragraph("Assessment date: 26 November 2026")
D.add_heading("Abstract",1)
abstract=next(x for x in lines if x.startswith("This study assesses"))
D.add_paragraph(abstract)
D.add_heading("Comparative metrics",1)
t=D.add_table(rows=1,cols=4);t.alignment=WD_TABLE_ALIGNMENT.CENTER;t.style="Light Shading Accent 1"
for c,v in zip(t.rows[0].cells,["Metric","Syria","Jordan","Interpretation"]):c.text=v
for name,sv,jv,interp in metrics:
    cells=t.add_row().cells
    vals=[name,fmt(sv,2),fmt(jv,2),interp]
    for c,v in zip(cells,vals):c.text=str(v);c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
for heading,body in [
("1. Study purpose and scope","The project evaluates documented occurrence-record coverage, dataset/source concentration, metadata completeness, environmental representation and desktop monitoring candidates across Syria and Jordan."),
("2. Data sources and acquisition provenance",f"Syria: GBIF registered download DOI 10.15468/dl.db66ec. Jordan: public GBIF occurrence-search API snapshot (country=JO; hasCoordinate=true), {int(J72['records_retrieved']):,} retrieved rows, no download DOI. Natural Earth Admin 0 Countries 1:10m v5.1.1 was used for national point-in-polygon screening."),
("3. Harmonised spatial framework","Both countries use 10-km across-flats hexagons in EPSG:6933, clipped to their respective national polygons. A cell with at least one record is represented in the binary footprint but is not necessarily adequately surveyed."),
("4. Comparative results",f"Syria: {s_records:,} in-country records; {s_cells:,} cells; {s_cov:.2f}% of cells contain records. Jordan: {j_records:,} in-country records; {j_cells:,} cells; {j_cov:.2f}% of cells contain records. Source concentration and missing metadata are substantial in both countries."),
("5. Environmental representation",f"Jordan: {J76['joint_strata_count']} joint land-cover/elevation combinations (including any no-data category); {J77['environmental_strata']} valid strata were used for candidate design. WorldCover tile URLs returning HTTP 200: {J76['worldcover_tiles_url_ok']}; DEM tile URLs returning HTTP 200: {J76['dem_tiles_url_ok']}. Syria's candidate design used 23 strata. These are descriptive, not habitat-suitability classes."),
("6. Desktop monitoring candidates",f"Syria: 30 primary and 27 reserve candidates. Jordan: {j_primary} primary and {j_reserve} reserve candidates. All candidate cells remain NOT_APPROVED; permissions and safety are UNKNOWN."),
("7. Limitations","Occurrence records are not abundance, true richness, occupancy or ecosystem condition. No-record cells do not prove absence. The Jordan API snapshot is time-dependent and has no registered download DOI. Coordinate precision and effort metadata are incomplete. No field validation or field approval is documented."),
("8. Historical MCZ evidence","The enquiry concerning six MCZ records labelled Bahr Ataibe 135-c was submitted on 26 November 2026. Gmail Sent verifies submission to Gmail, not recipient inbox delivery; no museum reply or primary archival evidence is verified."),
("9. Recommendations","Obtain a registered Jordan GBIF bulk download if a DOI-citable frozen archive is required. Conduct expert taxonomic/ecological review, verify field habitat and exact coordinates, complete safety/access/permit checks, and implement standardised repeat surveys with documented effort."),
("10. Overall conclusion","The project now supports a source-aware two-country desktop assessment of documented GBIF observation coverage and environmental representation, with stratified candidate frames for both countries. It does not establish true biodiversity absence or richness and does not authorise fieldwork.")
]:
    D.add_heading(heading,1);D.add_paragraph(body)
D.add_heading("Selected figures",1)
for rel,caption in [
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png","Regional occurrence-record coverage"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/04_MAPS/JORDAN_DOMINANT_LANDCOVER.png","Jordan dominant land-cover class"),
("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png","Jordan desktop candidate frame")]:
    D.add_paragraph(caption)
    D.add_picture(str(R/rel),width=Inches(5.8))
D.add_heading("Data availability",1)
D.add_paragraph("Syria: GBIF download DOI 10.15468/dl.db66ec. Jordan: public GBIF occurrence-search API snapshot, query country=JO AND hasCoordinate=true, acquired 26 November 2026; raw response pages and checksums are retained locally; no download DOI. Environmental data: ESA WorldCover 2021 v200, DOI 10.5281/zenodo.7254221; Copernicus DEM GLO-30, DOI 10.5270/ESA-c5d3d65.")
D.save(docx_path)

# PDF technical report using ReportLab
pdf_path=P/"01_FINAL_REPORT"/"FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.pdf"
A4W,A4H=A4
ps=SimpleDocTemplate(str(pdf_path),pagesize=A4,rightMargin=18*mm,leftMargin=18*mm,topMargin=17*mm,bottomMargin=17*mm,title="Final Technical Report — Syria and Jordan")
st=getSampleStyleSheet()
st.add(ParagraphStyle(name="RTitle",parent=st["Title"],fontSize=20,leading=25,alignment=TA_CENTER,spaceAfter=12))
st.add(ParagraphStyle(name="RBody",parent=st["BodyText"],fontSize=9,leading=13,spaceAfter=7))
story=[Paragraph("Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",st["RTitle"]),Paragraph("Final Regional Technical Report — 26 November 2026",st["Heading2"]),Spacer(1,5*mm),Paragraph(escape(abstract),st["RBody"]),Paragraph("Comparative metrics",st["Heading1"])]
tabledata=[["Metric","Syria","Jordan"]]+[[n,fmt(sv,1),fmt(jv,1)] for n,sv,jv,_ in metrics]
tab=Table(tabledata,colWidths=[78*mm,28*mm,28*mm],repeatRows=1)
tab.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),colors.HexColor("#dce6f1")),("GRID",(0,0),(-1,-1),.35,colors.grey),("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),("FONTSIZE",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"TOP"),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f5f7fa")])]))
story += [tab,PageBreak()]
sections=[
("Study purpose and scope","The project evaluates documented occurrence-record coverage, dataset/source concentration, metadata completeness, environmental representation and desktop monitoring candidates across Syria and Jordan."),
("Data sources and acquisition provenance",f"Syria uses GBIF registered download DOI 10.15468/dl.db66ec. Jordan uses a public occurrence-search API snapshot (country=JO; hasCoordinate=true), with {int(J72['records_retrieved']):,} retrieved rows and no download DOI. Natural Earth Admin 0 Countries 1:10m v5.1.1 supports national point-in-polygon screening."),
("Harmonised spatial framework","Both countries use 10-km across-flats hexagons in EPSG:6933, clipped to their national polygons. A cell with at least one record is represented in the binary footprint but is not necessarily adequately surveyed."),
("Observation footprint",f"Syria has {s_with:,} cells with records and {s_without:,} without records ({s_cov:.2f}% represented). Jordan has {j_with:,} with records and {j_without:,} without records ({j_cov:.2f}% represented). No-record cells are coverage gaps, not confirmed species absences."),
("Source concentration and metadata",f"Top-four dataset share: Syria {S['top4_dataset_share_pct']:.2f}%; Jordan {J74['top4_dataset_share_pct']:.2f}%. Missing coordinate uncertainty: Syria {S['coordinate_uncertainty_missing_pct']:.2f}%; Jordan {J74['coordinate_uncertainty_missing_pct']:.2f}%. Missing uncertainty is unknown precision, not zero."),
("Environmental representation",f"Jordan has {J76['joint_strata_count']} joint land-cover/elevation combinations, including any no-data category; {J77['environmental_strata']} valid strata were used for candidate design. {J76['worldcover_tiles_url_ok']} WorldCover tile URLs and {J76['dem_tiles_url_ok']} DEM tile URLs returned HTTP 200. Syria's candidate design used 23 strata."),
("Desktop candidate design",f"Syria: 30 primary/27 reserve. Jordan: {j_primary} primary/{j_reserve} reserve. All remain NOT_APPROVED; safety, access and permissions are UNKNOWN."),
("Limitations","Occurrence records do not measure abundance, true richness, occupancy or ecosystem condition. Acquisition provenance differs between countries. Metadata completeness is limited; environmental layers are temporally mismatched. No field deployment or expert field validation is documented."),
("MCZ archival enquiry","The enquiry concerning six MCZ records labelled Bahr Ataibe 135-c was submitted on 26 November 2026. Gmail Sent verifies submission to Gmail, not delivery into recipient inboxes; no reply is verified."),
("Recommendations","If a frozen DOI-citable Jordan archive is required, obtain a registered GBIF bulk download. Complete expert taxonomic/ecological review and field safety/access/permit checks before deployment. Use standardised repeat surveys with documented effort and protocol."),
("Conclusion","The project supports a source-aware two-country desktop assessment of documented GBIF observation coverage and environmental representation, with stratified candidate frames for both countries. It does not establish true biodiversity absence or richness and does not authorise fieldwork.")
]
for h,b in sections:
    story += [Paragraph(escape(h),st["Heading1"]),Paragraph(escape(b),st["RBody"])]
for rel,caption in [
("PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png","Regional occurrence-record coverage"),
("PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/04_MAPS/JORDAN_DOMINANT_LANDCOVER.png","Jordan dominant land-cover class"),
("PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png","Jordan desktop candidate frame")]:
    f=R/rel
    with PILImage.open(f) as im:iw,ih=im.size
    scale=min(165*mm/iw,100*mm/ih)
    story += [Paragraph(escape(caption),st["Heading2"]),Image(str(f),width=iw*scale,height=ih*scale),Spacer(1,5*mm)]
ps.build(story)

# Closure records
index=P/"03_PROJECT_CLOSURE"/"FINAL_DELIVERABLES_INDEX.md"
index.write_text(f"""# Final Deliverables Index — Syria and Jordan

**Status:** {summary['status']}

## Final report
- 01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.md
- 01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.docx
- 01_FINAL_REPORT/FINAL_TECHNICAL_REPORT_SYRIA_JORDAN.pdf
- 01_FINAL_REPORT/FINAL_SYRIA_JORDAN_COMPARATIVE_METRICS.csv
- 01_FINAL_REPORT/FINAL_REGIONAL_SUMMARY.json

## Regional scientific atlas
- 02_REGIONAL_ATLAS/SYRIA_JORDAN_REGIONAL_SCIENTIFIC_ATLAS.pdf
- 02_REGIONAL_ATLAS/REGIONAL_ATLAS_FIGURE_REGISTER.csv
- Atlas figures: {len(register)} (29 Syria figures plus Jordan and regional figures)

## Completed analytical phases
- 68: Final project inventory
- 69: Syria final evidence synthesis
- 70: Syria scientific atlas
- 71: Syria pilot technical report
- 72: Jordan GBIF public API acquisition
- 73: Jordan country validation and 10-km grid
- 74: Jordan record metadata and source-bias analysis
- 75: Syria–Jordan comparative coverage synthesis
- 76: Jordan environmental representation
- 77: Jordan desktop monitoring candidate design
- 78: Final regional report, atlas and project closure

## Explicit open limitations
1. Jordan acquisition is a public GBIF API snapshot, not a registered bulk download; no GBIF download DOI.
2. Expert taxonomic/ecological review remains incomplete.
3. All candidate sites in both countries remain NOT_APPROVED; safety, access and permissions are UNKNOWN.
4. No field deployment or protocol-based field validation is documented.
5. MCZ recipient inbox delivery and institutional reply are not verified.
6. Occurrence records are not abundance, true richness, occupancy or ecosystem condition; no-record cells are not confirmed absences.

The regional desktop-analysis deliverables are packaged. Field/expert validation and a registered Jordan GBIF download (if required for formal DOI-level provenance) remain future work.
""",encoding="utf-8")
closure=P/"03_PROJECT_CLOSURE"/"PROJECT_CLOSURE_STATUS.md"
closure.write_text(f"""# Project Closure Status

**Overall status: {summary['status']}**

## Regional desktop-analysis deliverables
The original two-country desktop observation-coverage scope has been analysed and packaged using a common 10-km EPSG:6933 grid. Syria contains {s_records:,} analytical in-country records; Jordan contains {j_records:,} in-country records from a public API snapshot. Comparative coverage, source concentration, metadata, Jordan environmental representation, and desktop candidate frames are complete with the qualifications in the final report.

## What is complete
- Syria occurrence-coverage and source/spatial/environmental diagnostics.
- Jordan public API acquisition snapshot, country point-in-polygon validation and 10-km grid.
- Jordan metadata/source-bias analysis.
- Regional Syria–Jordan coverage comparison.
- Jordan WorldCover/DEM environmental representation.
- Desktop candidate frames for both countries.
- Regional atlas, final report, QA and SHA-256 provenance registers.

## What remains open
- Registered Jordan GBIF bulk download and DOI, if required for a frozen publication-grade archive.
- Expert taxonomic and ecological review.
- Site-level safety, legal access, permits and explicit field approval.
- Actual field deployment and protocol-based survey observations.
- MCZ institutional response and primary archival evidence.

## Scientific boundary
This is a two-country desktop assessment of documented occurrence-record coverage. It is not a biodiversity census, species-absence assessment, true richness/abundance/occupancy model, habitat-suitability map or field-approved monitoring plan.
""",encoding="utf-8")

# Input provenance register
inputs=[
"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS/03_REPORTS/SYRIA_FINAL_EVIDENCE_SUMMARY.json",
"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/03_QA/GBIF_JORDAN_API_ACQUISITION_SUMMARY.json",
"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION/03_QA/PHASE_72_QA.json",
"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID/04_REPORTS/PHASE_73_SUMMARY.json",
"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS/04_REPORTS/PHASE_74_SUMMARY.json",
"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS/04_REPORTS/SYRIA_JORDAN_COMPARATIVE_SUMMARY.json",
"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION/05_REPORTS/PHASE_76_SUMMARY.json",
"PHASE_77_JORDAN_DESKTOP_MONITORING_CANDIDATE_DESIGN/04_REPORTS/PHASE_77_SUMMARY.json"
]
with (P/"04_QA"/"PHASE_78_INPUT_PROVENANCE.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["source_path","size_bytes","sha256"]);w.writeheader()
    for rel in inputs:
        x=R/rel;w.writerow({"source_path":rel,"size_bytes":x.stat().st_size,"sha256":sha(x)})
# QA
docx_ok=False
try:
    with zipfile.ZipFile(docx_path) as z:docx_ok=z.testzip() is None and "word/document.xml" in z.namelist()
except Exception:pass
qa={"phase":78,"status":"PASS_WITH_SCOPE_LIMITATIONS","report_markdown_exists":report.exists(),"report_docx_valid":docx_ok,"report_pdf_exists":pdf_path.exists() and pdf_path.stat().st_size>0,"regional_atlas_exists":atlas.exists() and atlas.stat().st_size>0,"atlas_figure_count":len(register),"all_atlas_assets_exist":not missing,"phase72_qa_all_checks_pass":all(J72Q.get("checks",{}).values()),"phase75_qa_pass":J75Q.get("pass",False),"phase77_qa_pass":J77Q.get("pass",False),"field_approved_sites":0,"mcz_reply_received":False,"acquisition_asymmetry_documented":True}
qa["pass"]=all([qa["report_markdown_exists"],qa["report_docx_valid"],qa["report_pdf_exists"],qa["regional_atlas_exists"],qa["all_atlas_assets_exist"],qa["phase72_qa_all_checks_pass"],qa["phase75_qa_pass"],qa["phase77_qa_pass"],qa["acquisition_asymmetry_documented"]])
(P/"04_QA"/"PHASE_78_QA.json").write_text(json.dumps({"qa":qa,"summary":summary},indent=2,ensure_ascii=False),encoding="utf-8")
# Manifest over all Phase78 deliverables except itself
files=[]
for f in sorted(P.rglob("*")):
    if f.is_file() and f.name!="PHASE_78_SHA256_MANIFEST.json" and "__pycache__" not in f.parts and f.suffix!=".pyc":
        files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
(P/"PHASE_78_SHA256_MANIFEST.json").write_text(json.dumps({"phase":78,"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files},indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"qa":qa,"summary":summary,"atlas_figures":len(register),"manifest_entries":len(files),"outputs":[str(report),str(docx_path),str(pdf_path),str(atlas)]},ensure_ascii=False))
