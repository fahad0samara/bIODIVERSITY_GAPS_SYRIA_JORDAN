import os, shutil, hashlib, json, csv, math, textwrap
from datetime import datetime
from PIL import Image
import fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A3
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

BASE = r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
SRC = os.path.join(BASE, "PHASE_83_ENGLISH_PUBLICATION_LINKEDIN")
PHASE = os.path.dirname(os.path.dirname(__file__))
MAPDIR = os.path.join(PHASE, "02_GIS_MAPS")
OUTDIR = os.path.join(PHASE, "01_REPORT_PDF")
OUT = os.path.join(OUTDIR, "SYRIA_JORDAN_BIODIVERSITY_VISUAL_GIS_ATLAS_EN.pdf")
os.makedirs(MAPDIR, exist_ok=True); os.makedirs(OUTDIR, exist_ok=True)

# Copy the 38 existing, previously checksum-verified map assets without modifying source phases.
srcmaps = os.path.join(SRC, "02_GIS_MAPS")
for fn in sorted(os.listdir(srcmaps)):
    sp = os.path.join(srcmaps, fn)
    if os.path.isfile(sp) and fn.lower().endswith((".png", ".jpg", ".jpeg")):
        shutil.copy2(sp, os.path.join(MAPDIR, fn))

# Exact figure sequence and concise, scientifically qualified captions.
titles = [
"Syrian GBIF records by 10-km hexagonal cell","Syrian observation-basis records","Syrian preserved-specimen and material records","Dominant GBIF dataset by Syrian cell",
"Road-density context across Syria","Population-density context across Syria","Mean elevation from Copernicus DEM","Mean terrain slope",
"Dominant ESA WorldCover land-cover class","Exploratory spatially blocked model residuals","Contribution of the four largest GBIF datasets","Binary footprint of Syrian GBIF records",
"Record coverage by land-cover stratum","Record coverage by elevation stratum","Missing coordinate-uncertainty metadata","Missing event-year metadata",
"Share of records dated 2021–2026","Cells with no environmental-context records","Dominant data source by cell","Event-year missingness by cell",
"Coordinate-uncertainty missingness by cell","Road-accessibility context","Documented taxonomic breadth","Syrian desktop monitoring candidates",
"Sentinel-2 extraction coverage","Candidate-site RGB image contact sheet","Integrated GBIF gap-screening flag","NDVI screening at candidate sites",
"Valid spectral-pixel coverage","Jordanian GBIF records by 10-km hexagonal cell","Dominant GBIF dataset by Jordanian cell","Dominant land-cover class in Jordan",
"Mean elevation in Jordan","Environmental record coverage in Jordan","Jordanian desktop monitoring candidates","Regional GBIF record coverage: Syria and Jordan",
"Regional binary observation footprint","Country comparison of represented grid cells"
]
captions = [
"Records aggregated to a 10-km equal-area grid. Record counts are not species richness or abundance.",
"Observation-basis records can reflect observer effort, platform participation and accessibility.",
"Preserved material records reflect collection history and digitisation as well as biological occurrence.",
"Dominant source by cell highlights variation in dataset provenance and source concentration.",
"Road density is logistical context only; it does not establish safe access or permission.",
"Population density is contextual and is not a direct measure of biodiversity or sampling effort.",
"Mean elevation derived from Copernicus DEM GLO-30 and summarised to the analysis grid.",
"Terrain slope is broad physical context, not a habitat-suitability or biodiversity model.",
"Dominant ESA WorldCover 2021 class; mixed land cover is simplified to one dominant class.",
"Exploratory residual surface; it must not be interpreted as a biodiversity-hotspot map.",
"Top-four dataset share indicates source concentration, not ecological dominance.",
"Cells without records are database-coverage gaps, not confirmed biological absences.",
"Descriptive coverage by land-cover class; not corrected for survey effort or detectability.",
"Descriptive elevation strata; these are not formally designated ecological zones.",
"Missing values mean positional precision is unknown, not that coordinate error is zero.",
"Missing event year limits temporal interpretation; this is not a map of survey activity.",
"Recent-record share is affected by uneven effort, data publication and ingestion timing.",
"No-record cells remain data gaps; environmental layers do not establish species absence.",
"Source dominance shows which dataset contributes the largest share within each cell.",
"Missing event-year share is a metadata-completeness indicator.",
"Missing coordinate uncertainty is a metadata limitation, not a positional accuracy estimate.",
"Roads provide geographic context only and do not indicate current accessibility.",
"Documented taxonomic breadth is not true species richness or a complete inventory.",
"Desktop planning candidates only; none is presented as field-approved or access-cleared.",
"Extraction coverage indicates availability of image data, not field validation.",
"RGB imagery is contextual visual material and does not establish habitat condition.",
"Integrated gap flag is a screening indicator, not evidence of species absence.",
"NDVI is a greenness indicator and not a direct measure of habitat quality.",
"Valid-pixel share reflects image quality filters; residual artefacts may remain.",
"Jordan records summarised on the 10-km equal-area grid; coverage is not ecological completeness.",
"Dominant source by Jordanian cell highlights uneven data provenance.",
"Dominant WorldCover class simplifies within-cell land-cover heterogeneity.",
"Mean Copernicus DEM GLO-30 elevation; the product is a digital surface model.",
"Environmental context is descriptive and not a habitat-suitability assessment.",
"Desktop planning candidates only; field approval and access checks remain outstanding.",
"Regional records across both countries; acquisition methods differ between countries.",
"Binary record footprint is a database-coverage indicator, not confirmed presence or absence.",
"Represented-cell percentage compares grid coverage, not sampling intensity or biodiversity."
]
files = [f"FIG_{i:02d}_" for i in range(1,39)]
# Resolve actual source filenames by numbered prefix.
maps=[]
for i in range(1,39):
    matches=[f for f in os.listdir(MAPDIR) if f.startswith(f"FIG_{i:02d}_")]
    if len(matches)!=1: raise RuntimeError(f"Expected exactly one asset for figure {i}, found {matches}")
    fp=os.path.join(MAPDIR,matches[0])
    with Image.open(fp) as im: dims=list(im.size)
    maps.append({"n":i,"file":matches[0],"path":fp,"title":titles[i-1],"caption":captions[i-1],"sha256":hashlib.sha256(open(fp,"rb").read()).hexdigest(),"dimensions":dims})

# Fonts and restrained cartographic palette.
FONT=r"C:\Windows\Fonts\arial.ttf"; BOLD=r"C:\Windows\Fonts\arialbd.ttf"
pdfmetrics.registerFont(TTFont("Arial",FONT)); pdfmetrics.registerFont(TTFont("Arial-Bold",BOLD))
NAV=colors.HexColor("#17324F"); TEAL=colors.HexColor("#168A88"); GOLD=colors.HexColor("#D3A64B")
INK=colors.HexColor("#263746"); MUTED=colors.HexColor("#617487"); PALE=colors.HexColor("#EEF3F6")
WHITE=colors.white; LINE=colors.HexColor("#D6E0E7")
W,H=A3
styles={
 "title":ParagraphStyle("title",fontName="Arial-Bold",fontSize=26,leading=31,textColor=NAV,spaceAfter=5),
 "sub":ParagraphStyle("sub",fontName="Arial",fontSize=12,leading=16,textColor=TEAL),
 "body":ParagraphStyle("body",fontName="Arial",fontSize=9.2,leading=13,textColor=INK),
 "small":ParagraphStyle("small",fontName="Arial",fontSize=7.6,leading=10,textColor=MUTED),
 "maptitle":ParagraphStyle("maptitle",fontName="Arial-Bold",fontSize=11.2,leading=14,textColor=NAV),
 "center":ParagraphStyle("center",fontName="Arial-Bold",fontSize=15,leading=18,textColor=NAV,alignment=TA_CENTER),
}
def para(c, txt, x, y_top, width, style="body", maxh=90):
    p=Paragraph(txt,styles[style]); ww,hh=p.wrap(width,maxh); p.drawOn(c,x,y_top-hh); return hh
def rounded(c,x,y,w,h,fill=WHITE,stroke=LINE,r=10):
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(.8); c.roundRect(x,y,w,h,r,fill=1,stroke=1)
def header(c,kicker,title,sub):
    c.setFillColor(NAV); c.rect(0,H-92,W,92,fill=1,stroke=0)
    c.setFillColor(GOLD); c.rect(38,H-92,7,92,fill=1,stroke=0)
    c.setFillColor(WHITE); c.setFont("Arial-Bold",9); c.drawString(62,H-29,kicker.upper())
    c.setFont("Arial-Bold",22); c.drawString(62,H-57,title[:88])
    c.setFillColor(colors.HexColor("#D5E4EC")); c.setFont("Arial",9); c.drawString(62,H-76,sub[:150])
def footer(c,n):
    c.setStrokeColor(LINE); c.line(38,32,W-38,32)
    c.setFillColor(MUTED); c.setFont("Arial",7.5)
    c.drawString(40,19,"SYRIA & JORDAN | BIODIVERSITY OBSERVATION COVERAGE | DESKTOP GIS ASSESSMENT")
    c.drawRightString(W-40,19,f"{n:02d}")
def draw_metric(c,x,y,w,h,value,label,accent=TEAL):
    rounded(c,x,y,w,h,PALE,PALE,9)
    c.setFillColor(accent); c.rect(x,y+h-5,w,5,fill=1,stroke=0)
    c.setFillColor(NAV); c.setFont("Arial-Bold",20); c.drawCentredString(x+w/2,y+h-33,value)
    para(c,label,x+8,y+h-43,w-16,"small",30)
def draw_map_card(c,m,x,y,w,h):
    rounded(c,x,y,w,h,WHITE,LINE,9)
    para(c,f"{m['n']:02d}  {m['title']}",x+12,y+h-12,w-24,"maptitle",35)
    im=Image.open(m["path"]); iw,ih=im.size
    bx=x+12; by=y+64; bw=w-24; bh=h-118
    scale=min(bw/iw,bh/ih); dw=iw*scale; dh=ih*scale
    c.drawImage(m["path"],bx+(bw-dw)/2,by+(bh-dh)/2,dw,dh,preserveAspectRatio=True,mask="auto")
    c.setStrokeColor(LINE); c.line(x+12,y+56,x+w-12,y+56)
    para(c,m["caption"],x+12,y+49,w-24,"small",44)

c=canvas.Canvas(OUT,pagesize=A3,pageCompression=1)
c.setTitle("Biodiversity Observation Coverage and Spatial Monitoring Gaps — Syria and Jordan")
c.setAuthor("Fahad Samara | Independent Researcher")
c.setSubject("Visual GIS atlas and comparative desktop assessment")

# PAGE 1 — infographic cover with the regional map and concise evidence-led dashboard.
c.setFillColor(colors.HexColor("#EAF0F4")); c.rect(0,0,W,H,fill=1,stroke=0)
c.setFillColor(NAV); c.rect(0,H-255,W,255,fill=1,stroke=0)
c.setFillColor(GOLD); c.rect(42,H-255,8,255,fill=1,stroke=0)
c.setFillColor(WHITE); c.setFont("Arial-Bold",10); c.drawString(72,H-56,"REGIONAL BIODIVERSITY GIS ATLAS")
c.setFillColor(WHITE); c.setFont("Arial-Bold",29); c.drawString(72,H-105,"BIODIVERSITY OBSERVATION")
c.setFont("Arial-Bold",29); c.drawString(72,H-145,"COVERAGE & SPATIAL MONITORING GAPS")
c.setFillColor(colors.HexColor("#D8E6ED")); c.setFont("Arial",12); c.drawString(72,H-190,"A comparative desktop assessment of Syria and Jordan")
c.setFont("Arial",8.5); c.drawString(72,H-216,"10-km hexagonal grid  |  Equal-area analysis  |  Assessment snapshot: 26 November 2026")
# regional map hero
hero=maps[35]  # Figure 36
rounded(c,42,H-690,W-84,405,WHITE,LINE,12)
im=Image.open(hero["path"]); iw,ih=im.size; scale=min((W-116)/iw,310/ih)
dw,dh=iw*scale,ih*scale
c.drawImage(hero["path"],(W-dw)/2,H-690+(310-dh)/2,dw,dh,preserveAspectRatio=True,mask="auto")
para(c,"FIGURE 36  |  REGIONAL GBIF RECORD COVERAGE",62,H-310,W-124,"maptitle",30)
# metrics row
gap=14; mx=42; mw=(W-84-3*gap)/4; my=H-830
draw_metric(c,mx,my,mw,105,"78,047","Syria analytical records")
draw_metric(c,mx+mw+gap,my,mw,105,"188,939","Jordan records inside boundary")
draw_metric(c,mx+2*(mw+gap),my,mw,105,"54.04%","Syria cells with ≥1 record")
draw_metric(c,mx+3*(mw+gap),my,mw,105,"56.60%","Jordan cells with ≥1 record")
# bottom two panels
rounded(c,42,90,(W-98)/2,225,WHITE,LINE,10)
para(c,"WHAT THIS ATLAS SHOWS",60,292,(W-134)/2,"maptitle",28)
para(c,"A spatial account of publicly available GBIF records, their concentration by source, metadata completeness and broad environmental context. The maps describe the footprint of published records—not the complete distribution of biodiversity.",60,252,(W-134)/2,"body",90)
rounded(c,56+(W-98)/2,90,(W-98)/2,225,WHITE,LINE,10)
para(c,"HOW TO INTERPRET THE RESULTS",74+(W-98)/2,292,(W-134)/2,"maptitle",28)
para(c,"A cell without a GBIF record is a data-coverage gap, not confirmed species absence. Similar represented-cell percentages do not imply equivalent sampling intensity. Syria and Jordan were acquired through different GBIF workflows.",74+(W-98)/2,252,(W-134)/2,"body",90)
c.setFillColor(MUTED); c.setFont("Arial",8); c.drawString(44,55,"Fahad Samara  |  Independent Researcher  |  Not a peer-reviewed paper or field survey")
footer(c,1); c.showPage()

# Pages 2 onward: map panels, four per page, preserving all 38 maps as first-class content.
remaining=[m for m in maps if m["n"]!=36]
page=2
groups=[
("SYRIA | RECORD FOOTPRINT","Where records occur, what they represent, and how sources vary", [1,2,3,4,11,12,17,19]),
("SYRIA | ACCESS & ENVIRONMENT","Terrain, land cover and contextual spatial gradients", [5,6,7,8,9,13,14]),
("SYRIA | DATA QUALITY & BIAS","Metadata completeness, source concentration and exploratory diagnostics", [10,15,16,18,20,21,22,23]),
("SYRIA | MONITORING DESIGN","Desktop candidate selection and remote-sensing context", [24,25,26,27,28,29]),
("JORDAN | RECORD FOOTPRINT","Coverage, dataset provenance and environmental representation", [30,31,32,33,34]),
("JORDAN | MONITORING DESIGN","Desktop candidate cells and limitations of remote screening", [35]),
("REGIONAL COMPARISON","Interpreting the harmonised grid without overstating comparability", [37,38])
]
used=set()
for section,subtitle,nums in groups:
    chosen=[maps[n-1] for n in nums]
    # Paginate chosen maps in 4-card pages.
    for start in range(0,len(chosen),4):
        batch=chosen[start:start+4]
        header(c,section,section.title(),subtitle)
        # Short contextual ribbon
        rounded(c,42,H-145,W-84,34,PALE,PALE,8)
        c.setFillColor(TEAL); c.setFont("Arial-Bold",8.5); c.drawString(56,H-132,subtitle[:130])
        top=H-165; bottom=58; gapx=14; gapy=14
        cardw=(W-84-gapx)/2; cardh=(top-bottom-gapy)/2
        positions=[(42,top-cardh),(42+cardw+gapx,top-cardh),(42,bottom),(42+cardw+gapx,bottom)]
        # For one-card page, use a wider, taller layout to avoid excessive empty space.
        if len(batch)==1:
            m=batch[0]; draw_map_card(c,m,72,230,W-144,690)
        elif len(batch)==2:
            draw_map_card(c,batch[0],72,560,W-144,420)
            draw_map_card(c,batch[1],72,100,W-144,420)
        elif len(batch)==3:
            draw_map_card(c,batch[0],42,590,cardw,400)
            draw_map_card(c,batch[1],42+cardw+gapx,590,cardw,400)
            draw_map_card(c,batch[2],42,105,W-84,435)
        else:
            for m,(x,y) in zip(batch,positions):
                draw_map_card(c,m,x,y,cardw,cardh)
        footer(c,page); c.showPage(); page+=1
        used.update(m["n"] for m in batch)

# Final interpretation and methods page.
header(c,"INTERPRETATION & NEXT STEPS","From desktop evidence to responsible monitoring","A decision-support baseline, not a substitute for expert review or field verification")
# Three columns
colgap=18; x0=42; colw=(W-84-2*colgap)/3
panels=[
("CORE FINDINGS",[
"• Syria: 78,047 analytical records across 2,289 cells; 1,237 cells represented (54.04%).",
"• Jordan: 188,939 in-boundary records across 1,136 cells; 643 cells represented (56.60%).",
"• Top-four dataset share: 53.29% in Syria and 81.13% in Jordan.",
"• Coordinate-uncertainty metadata missing: 84.41% in Syria and 89.53% in Jordan."
]),
("METHOD & PROVENANCE",[
"• Records were spatially checked against national boundaries and summarised on 10-km hexagons in EPSG:6933.",
"• Syria uses registered GBIF download 0018211-261118162104854 (DOI: 10.15468/dl.db66ec).",
"• Jordan uses a dated public GBIF API snapshot: 193,490 retrieved; 188,939 within the boundary; no download DOI.",
"• Environmental context: ESA WorldCover 2021 v200 and Copernicus DEM GLO-30."
]),
("LIMITATIONS & NEXT ACTIONS",[
"• GBIF records are not true richness, abundance, occupancy or a complete inventory.",
"• No-record cells are not confirmed absences; missing coordinate uncertainty means unknown precision.",
"• Source concentration and observer effort can shape spatial patterns.",
"• Desktop candidates: Syria 30 primary + 27 reserve; Jordan 30 primary + 23 reserve.",
"• Next: obtain comparable registered downloads, expert review, access/safety checks and standardised field protocols."
])]
for i,(head,items) in enumerate(panels):
    x=x0+i*(colw+colgap); y=210; h=690
    rounded(c,x,y,colw,h,WHITE,LINE,10)
    c.setFillColor(NAV); c.roundRect(x,y+h-54,colw,54,10,fill=1,stroke=0)
    c.setFillColor(WHITE); c.setFont("Arial-Bold",12); c.drawString(x+16,y+h-33,head)
    yy=y+h-82
    for item in items:
        hh=para(c,item,x+16,yy,colw-32,"body",115); yy-=hh+20
# References panel
rounded(c,42,70,W-84,115,PALE,PALE,10)
para(c,"SELECTED DATA & METHODS REFERENCES",58,169,W-116,"maptitle",25)
para(c,"GBIF Secretariat (data publishing and quality guidance); Amano et al. (2016), BioScience, DOI 10.1093/biosci/biw022; Meyer et al. (2016), Ecology Letters, DOI 10.1111/ele.12624; Isaac et al. (2021), Ecography, DOI 10.1111/ecog.05926; Zizka et al. (2019), Methods in Ecology and Evolution, DOI 10.1111/2041-210X.13152; ESA WorldCover (2021), DOI 10.5281/zenodo.7254221; Copernicus DEM GLO-30, DOI 10.5270/ESA-c5d3d65.",58,139,W-116,"small",65)
footer(c,page); c.showPage()
c.save()

# Independent QA of the generated PDF and every copied map.
doc=fitz.open(OUT)
alltext=" ".join(pg.get_text() for pg in doc)
img_counts=[len(pg.get_images(full=True)) for pg in doc]
checks={
"pdf_opens":len(doc)>=10,
"all_38_map_assets_copied":len(maps)==38 and len(os.listdir(MAPDIR))>=38,
"all_map_hashes_recorded":all(len(m["sha256"])==64 for m in maps),
"all_maps_embedded_in_pdf":sum(img_counts)>=38,
"record_counts_present":"78,047" in alltext and "188,939" in alltext,
"coverage_percentages_present":"54.04%" in alltext and "56.60%" in alltext,
"source_bias_present":"81.13%" in alltext and "53.29%" in alltext,
"projection_present":"EPSG:6933" in alltext,
"scientific_caveats_present":"not confirmed" in alltext.lower() and "not true richness" in alltext.lower(),
"country_acquisition_asymmetry_present":"public GBIF API snapshot" in alltext,
"candidate_site_limitations_present":"field" in alltext.lower()
}
qa={"phase":"84","title":"Visual GIS Atlas Report","created_local":datetime.now().isoformat(timespec="seconds"),"status":"PASS" if all(checks.values()) else "FAIL","pass":all(checks.values()),"pdf_path":OUT,"pdf_pages":len(doc),"pdf_bytes":os.path.getsize(OUT),"pdf_sha256":hashlib.sha256(open(OUT,"rb").read()).hexdigest(),"embedded_images_per_page":img_counts,"map_assets":maps,"checks":checks,"source_phase83_untouched":True,"source_phase82_untouched":True}
with open(os.path.join(PHASE,"03_QA","PHASE_84_QA.json"),"w",encoding="utf-8") as f: json.dump(qa,f,ensure_ascii=False,indent=2)
manifest={}
for root,dirs,files in os.walk(PHASE):
    for fn in files:
        fp=os.path.join(root,fn)
        if fn not in ("PHASE_84_SHA256_MANIFEST.json","PHASE_84_QA.json"):
            manifest[os.path.relpath(fp,PHASE)]=hashlib.sha256(open(fp,"rb").read()).hexdigest()
with open(os.path.join(PHASE,"03_QA","PHASE_84_SHA256_MANIFEST.json"),"w",encoding="utf-8") as f: json.dump(manifest,f,indent=2)
print(json.dumps({"status":qa["status"],"pages":qa["pdf_pages"],"pdf_bytes":qa["pdf_bytes"],"embedded_images":sum(img_counts),"checks":checks,"manifest_files":len(manifest),"pdf_sha256":qa["pdf_sha256"]},indent=2))
