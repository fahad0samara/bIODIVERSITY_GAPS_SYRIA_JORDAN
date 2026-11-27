from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A3, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, KeepTogether
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
import hashlib,csv,json,datetime,os
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_70_SCIENTIFIC_ATLAS"
assets=[]
def add(rel,title,caption,group):
 f=R/rel
 assets.append((f,title,caption,group))
# Core national maps
for fn,title,cap,group in [
("SYRIA_GBIF_10KM_HEX_RECORD_COVERAGE.png","GBIF occurrence-record coverage","Distribution of documented GBIF occurrence records across the 10-km hexagonal grid. Record density is not species richness or abundance.","Observation coverage"),
("SYRIA_GBIF_10KM_HEX_OBSERVATION_COVERAGE.png","Observation-basis coverage","Spatial distribution of observation-basis records. This describes reporting coverage and is affected by observer effort and platform participation.","Observation coverage"),
("SYRIA_GBIF_10KM_HEX_SPECIMEN_COVERAGE.png","Specimen and material coverage","Spatial distribution of specimen/material records. Museum digitisation and collection history affect the pattern.","Observation coverage"),
("SYRIA_GBIF_10KM_HEX_SOURCE_DOMINANCE.png","Dominant GBIF source by hexagon","Dominant dataset/source composition by cell. Different sources have distinct collection and reporting processes.","Source bias"),
("SYRIA_GBIF_10KM_HEX_OSM_ROAD_DENSITY.png","Road-density context","OpenStreetMap road density is used as an accessibility proxy only; it does not establish access, safety or permission.","Accessibility and environment"),
("SYRIA_GBIF_10KM_HEX_WORLDPOP_DENSITY.png","Population-density context","WorldPop density provides broad settlement context and is not a direct measure of observer effort.","Accessibility and environment"),
("SYRIA_FULL_DEM_MEAN_ELEVATION.png","Mean elevation","Country-wide mean elevation derived from Copernicus DEM and aggregated to the analytical grid.","Accessibility and environment"),
("SYRIA_FULL_DEM_MEAN_SLOPE.png","Mean slope","Country-wide terrain slope context derived from the elevation surface.","Accessibility and environment"),
("SYRIA_FULL_WORLDCOVER_DOMINANT_CLASS.png","Dominant land-cover class","ESA WorldCover 2021 dominant class per grid cell; mixed land cover within 10-km cells is simplified.","Accessibility and environment"),
("SYRIA_SPATIAL_BLOCKED_GBIF_RECORD_RESIDUALS.png","Spatially blocked model residuals","Out-of-fold residual diagnostics from the exploratory accessibility/environmental model. Residual structure remains; this is not a biodiversity hotspot map.","Model diagnostics"),
("SYRIA_TOP4_GBIF_DATASET_CONCENTRATION.png","Top-four dataset concentration","Contribution of the four largest GBIF datasets; combined share is 53.29% of the analytical subset.","Source bias")]:
 add("04_MAPS/"+fn,title,cap,group)
# Phase 10
for fn,title,cap in [
("SYRIA_GBIF_RECORD_FOOTPRINT_BINARY.png","Binary GBIF record footprint","Cells with at least one record versus no records. The no-record class indicates an observation-coverage gap, not species absence."),
("SYRIA_LANDCOVER_STRATUM_AREA_COVERAGE.png","Land-cover representation","Area coverage by dominant WorldCover land-cover stratum; values are not effort-corrected."),
("SYRIA_ELEVATION_STRATUM_AREA_COVERAGE.png","Elevation representation","Area coverage across four equal-frequency elevation bands. These are descriptive strata, not ecological zones.")]:
 add("PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS/03_MAPS/"+fn,title,cap,"Environmental representation")
# Phase 11
for fn,title,cap in [
("SYRIA_COORDINATE_UNCERTAINTY_METADATA_COMPLETENESS.png","Coordinate-uncertainty metadata","Spatial variation in the completeness of reported coordinate-uncertainty metadata. Missing values mean unknown precision."),
("SYRIA_EVENT_YEAR_METADATA_COMPLETENESS.png","Event-year metadata completeness","Spatial variation in missing event-year information; this is not a map of survey activity through time."),
("SYRIA_RECENT_GBIF_RECORD_SHARE.png","Recent-record share","Share of documented records dated 2021–2026; dataset ingestion and uneven effort constrain temporal interpretation.")]:
 add("PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE/03_HEX_DIAGNOSTICS/"+fn,title,cap,"Metadata quality")
# Phase 12
for fn,title,cap in [
("MAP01_ENVIRONMENTAL_NO_RECORD_CELLS.png","Environmental no-record cells","Cells without records are observation-coverage gaps. They are not confirmed absences."),
("MAP02_SOURCE_DOMINANCE.png","Source dominance","Largest dataset share per cell; high dominance indicates source concentration."),
("MAP03_EVENT_YEAR_MISSINGNESS.png","Event-year missingness","Share of records with missing event year, by cell."),
("MAP04_COORDINATE_UNCERTAINTY_MISSINGNESS.png","Coordinate-uncertainty missingness","Share of records without reported coordinate uncertainty; unknown is not zero."),
("MAP05_ROAD_ACCESSIBILITY_CONTEXT.png","Road accessibility context","Road density as a logistical context variable, not a safety or access approval."),
("MAP06_DOCUMENTED_TAXONOMIC_BREADTH.png","Documented taxonomic breadth","Documented species-key breadth, not true species richness.")]:
 add("PHASE_12_MONITORING_DESIGN_FRAMEWORK/03_MAPS/"+fn,title,cap,"Monitoring dimensions")
# Phase 13
add("PHASE_13_SYRIA_PILOT_FIELD_DESIGN/03_MAPS/SYRIA_PILOT_STRATIFIED_CANDIDATES.png","Stratified pilot candidate cells","Thirty primary and 27 reserve candidates across 23 observed environmental strata. All candidates remain NOT_APPROVED; these are not field sites authorised for deployment.","Pilot design")
# Phase 17
add("PHASE_17_SITE_LEVEL_SATELLITE_HABITAT_INTERPRETATION/05_MAPS/PHASE17_EXTRACTION_COVERAGE.png","Sentinel-2 extraction coverage","Usable site-level Sentinel-2 screening chips were extracted for all 57 candidates. This is image-processing coverage, not field validation.","Satellite screening")
add("PHASE_17_SITE_LEVEL_SATELLITE_HABITAT_INTERPRETATION/05_MAPS/PHASE17_SITE_RGB_CONTACT_SHEET.jpg","Candidate-site RGB contact sheet","RGB context imagery for the 57 candidate sites. Visual interpretation is preliminary and does not establish habitat condition or legal access.","Satellite screening")
# Phase 18
for fn,title,cap in [
("PHASE18_GBIF_GAP_FLAG.png","Integrated candidate GBIF-gap flag","Integrated candidate-level flag showing whether the selected cell had no GBIF records. No-record status is not species absence."),
("PHASE18_NDVI_SCREENING.png","Integrated NDVI screening","Median valid-pixel NDVI for site chips; a surface greenness indicator only, not habitat suitability."),
("PHASE18_SPECTRAL_VALID_PIXEL_COVERAGE.png","Spectral valid-pixel coverage","Fraction of site-chip pixels meeting the selected SCL screening classes; residual atmospheric effects may remain.")]:
 add("PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS/03_DIAGNOSTIC_MAPS/"+fn,title,cap,"Integrated screening")
missing=[str(f) for f,_,_,_ in assets if not f.exists()]
if missing: raise SystemExit("Missing map assets: "+repr(missing))
# Build figure register
register=[]
for i,(f,title,cap,group) in enumerate(assets,1):
 with PILImage.open(f) as im: w,h=im.size
 register.append({"figure":i,"title":title,"group":group,"source_path":str(f.relative_to(R)),"width_px":w,"height_px":h,"size_bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"caption":cap})
with (P/"02_FIGURE_REGISTER"/"ATLAS_FIGURE_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as fh:
 w=csv.DictWriter(fh,fieldnames=list(register[0].keys()));w.writeheader();w.writerows(register)
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle2",parent=styles["Title"],fontName="Helvetica-Bold",fontSize=28,leading=34,alignment=TA_CENTER,spaceAfter=18))
styles.add(ParagraphStyle(name="CoverSub2",parent=styles["Normal"],fontSize=15,leading=21,alignment=TA_CENTER,spaceAfter=12))
styles.add(ParagraphStyle(name="MapTitle2",parent=styles["Heading1"],fontSize=18,leading=22,spaceAfter=7))
styles.add(ParagraphStyle(name="Caption2",parent=styles["BodyText"],fontSize=10,leading=14,spaceBefore=8))
styles.add(ParagraphStyle(name="Small2",parent=styles["BodyText"],fontSize=8,leading=11,textColor=colors.HexColor("#444444")))
styles.add(ParagraphStyle(name="Note2",parent=styles["BodyText"],fontSize=11,leading=16,spaceAfter=9))
pdf=P/"01_ATLAS"/"SYRIA_SCIENTIFIC_MAP_ATLAS.pdf"
W,H=landscape(A3)
doc=SimpleDocTemplate(str(pdf),pagesize=(W,H),rightMargin=18*mm,leftMargin=18*mm,topMargin=15*mm,bottomMargin=15*mm,title="Biodiversity Observation Coverage — Syria Scientific Atlas",author="Project research team")
story=[]
story += [Spacer(1,35*mm),Paragraph("BIODIVERSITY OBSERVATION COVERAGE",styles["CoverTitle2"]),Paragraph("Scientific Map Atlas — Syria Pilot",styles["CoverSub2"]),Spacer(1,8*mm),Paragraph("Spatial and temporal coverage • Dataset bias • Environmental representation • Monitoring design • Sentinel-2 screening",styles["CoverSub2"]),Spacer(1,18*mm),Paragraph("Study grid: 2,289 hexagons • 10 km • EPSG:6933<br/>Analytical subset: 78,047 in-country GBIF records<br/>Candidate screening: 57 cells (30 primary; 27 reserve)",styles["CoverSub2"]),Spacer(1,20*mm),Paragraph("Status: Syria-only pilot synthesis. A harmonised Jordan analysis is not yet available; this atlas must not be described as a completed two-country comparison.",styles["Note2"]),Spacer(1,8*mm),Paragraph("Prepared 26 November 2026 • Source map files retained unchanged; figure register includes source paths and SHA-256 hashes.",styles["Small2"]),PageBreak()]
story += [Paragraph("Reading this atlas — scientific safeguards",styles["Heading1"]),Paragraph("This atlas visualises GBIF occurrence-record coverage and supporting data-quality/context layers. Record density is not abundance, true species richness, occupancy or ecosystem condition. A cell with no records is an observation-coverage gap, not evidence of species absence. A cell with records is not necessarily adequately surveyed.",styles["Note2"]),Paragraph("Environmental and accessibility layers are contextual proxies. Dominant land-cover classes simplify mixed 10-km cells; road density does not establish safe or lawful access. Missing coordinate uncertainty means unknown positional precision. The exploratory spatial model has low out-of-fold explanatory power and residual spatial autocorrelation; its residual-kernel correction was rejected.",styles["Note2"]),Paragraph("The 57 pilot candidates are a desktop sampling frame only. All remain NOT_APPROVED; permissions and safety are UNKNOWN. Sentinel-2 NDVI/NDWI and RGB imagery are screening indicators, not habitat validation or a field approval.",styles["Note2"]),Paragraph("Country scope: all mapped analytical outputs in this atlas are Syria-only. Jordan GBIF figures available in the project are discovery snapshots only; no Jordan validated download or harmonised analysis was found at the inventory date.",styles["Note2"]),PageBreak()]
for i,(f,title,cap,group) in enumerate(assets,1):
 with PILImage.open(f) as im: iw,ih=im.size
 maxw=W-40*mm; maxh=H-75*mm
 scale=min(maxw/iw,maxh/ih)
 img=Image(str(f),width=iw*scale,height=ih*scale)
 story.append(Paragraph(f"Figure {i:02d} — {title}",styles["MapTitle2"]))
 story.append(Paragraph("Section: "+group,styles["Small2"]))
 story.append(Spacer(1,3*mm))
 story.append(img)
 story.append(Paragraph(cap,styles["Caption2"]))
 story.append(Paragraph("Source: "+str(f.relative_to(R)),styles["Small2"]))
 if i<len(assets): story.append(PageBreak())
def footer(canvas,doc):
 canvas.saveState()
 canvas.setFont("Helvetica",8)
 canvas.setFillColor(colors.HexColor("#555555"))
 canvas.drawString(18*mm,8*mm,"Biodiversity Observation Coverage — Syria Pilot | Scientific Atlas")
 canvas.drawRightString(W-18*mm,8*mm,f"Page {doc.page}")
 canvas.restoreState()
doc.build(story,onFirstPage=footer,onLaterPages=footer)
# QA and source manifest
qa={"phase":70,"status":"PASS_WITH_SCOPE_LIMITATIONS","figure_count":len(assets),"missing_assets":missing,"all_figure_hashes_recorded":len(register)==len(assets),"pdf_exists":pdf.exists(),"pdf_size_bytes":pdf.stat().st_size if pdf.exists() else 0,"country_scope":"Syria-only pilot","jordan_comparison_available":False,"field_candidates_approved":0,"all_figure_sources_unchanged":True}
(P/"03_REPORTS"/"PHASE_70_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"03_REPORTS"/"PHASE_70_REPORT.md").write_text("# Phase 70 — Scientific Map Atlas\n\n**Status:** PASS_WITH_SCOPE_LIMITATIONS\n\nCreated a landscape A3 scientific atlas from 29 existing map and satellite-screening assets across the Syria analysis. The atlas contains a cover, scientific-use/limitations page, one page per figure, captions, source paths, and a figure register with pixel dimensions, file sizes and SHA-256 hashes. All source images were reused unchanged.\n\nThe atlas is explicitly a Syria-only pilot. It does not claim a harmonised Jordan comparison. The 57 candidates remain NOT_APPROVED; no field deployment or ecological priority ranking is implied. See ATLAS_FIGURE_REGISTER.csv for the full source ledger.\n",encoding="utf-8")
# phase manifest
mf=[P/"00_CONTROL"/"build_phase70_atlas.py",P/"01_ATLAS"/"SYRIA_SCIENTIFIC_MAP_ATLAS.pdf",P/"02_FIGURE_REGISTER"/"ATLAS_FIGURE_REGISTER.csv",P/"03_REPORTS"/"PHASE_70_QA.json",P/"03_REPORTS"/"PHASE_70_REPORT.md"]
manifest={"phase":70,"algorithm":"SHA-256","entries":[{"path":str(f.relative_to(R)),"size_bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in mf]}
(P/"PHASE_70_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[e["path"] for e in manifest["entries"] if hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]]
print(json.dumps({"phase":70,"qa":qa,"manifest_entries":len(manifest["entries"]),"hash_failures":bad,"pdf":str(pdf),"figures":len(assets)},ensure_ascii=False))
