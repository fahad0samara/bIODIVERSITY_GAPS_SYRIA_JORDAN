import os,shutil,csv,json,hashlib,sqlite3,fitz
from datetime import datetime
from PIL import Image,ImageDraw,ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Image as RImage,Table,TableStyle,PageBreak,HRFlowable
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
B=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"; S=os.path.join(B,"PHASE_82_SCIENTIFIC_GIS_REPORT_AR"); P=os.path.join(B,"PHASE_83_ENGLISH_PUBLICATION_LINKEDIN")
folders={x:os.path.join(P,x) for x in ["01_ENGLISH_REPORT","02_GIS_MAPS","03_LINKEDIN_ASSETS","04_REFERENCES_AND_DATA","05_QA"]}
for x in folders.values(): os.makedirs(x,exist_ok=True)
REPORT,MAP,SOC,DATA,QA=[folders[k] for k in folders]
for fn in os.listdir(os.path.join(S,"02_GIS_MAPS")):
 q=os.path.join(S,"02_GIS_MAPS",fn)
 if os.path.isfile(q): shutil.copy2(q,os.path.join(MAP,fn))
gsrc=os.path.join(S,"03_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg"); gpkg=os.path.join(DATA,os.path.basename(gsrc)); shutil.copy2(gsrc,gpkg)
reg=os.path.join(B,"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE","02_REGIONAL_ATLAS","REGIONAL_ATLAS_FIGURE_REGISTER.csv")
src=list(csv.DictReader(open(reg,encoding="utf-8-sig",newline="")))
titles=[
"GBIF occurrence-record coverage in Syria","Observation-basis records in Syria","Specimen and material records in Syria","Dominant GBIF source by hexagon","Road-density context","Population-density context","Mean elevation","Mean slope","Dominant land-cover class","Spatially blocked model residuals","Top-four dataset concentration","Binary GBIF record footprint","Land-cover representation","Elevation representation","Coordinate-uncertainty metadata","Event-year metadata completeness","Recent-record share","Environmental no-record cells","Source dominance","Event-year missingness","Coordinate-uncertainty missingness","Road accessibility context","Documented taxonomic breadth","Stratified monitoring candidates in Syria","Sentinel-2 extraction coverage","Candidate-site RGB imagery","Integrated GBIF-gap flag","NDVI screening","Spectral valid-pixel coverage","GBIF record coverage in Jordan","Jordan source dominance","Jordan dominant land cover","Jordan mean elevation","Jordan environmental record coverage","Stratified monitoring candidates in Jordan","Regional GBIF record coverage","Regional binary observation footprint","Country grid-cell coverage comparison"]
caps=[
"GBIF occurrence records aggregated to 10-km hexagonal cells. Record density is not species richness or abundance.",
"Observation-basis records; patterns may reflect observer effort and platform participation.",
"Preserved-specimen and material records; patterns may reflect collection history and digitisation.",
"Dominant dataset in each cell, illustrating variation in source composition.",
"Road density is logistical context, not evidence of safe access or permission.",
"Population density is contextual and is not a direct measure of observation effort.",
"Mean elevation derived from Copernicus DEM and summarised to the analysis grid.",
"Terrain slope context derived from the digital elevation model.",
"Dominant ESA WorldCover 2021 class; mixed land cover is simplified.",
"Exploratory spatially blocked model residuals; not a biodiversity-hotspot map.",
"Contribution of the four largest datasets to the Syrian analytical record pool.",
"Cells with one or more records versus cells without records. No record does not confirm species absence.",
"Coverage by dominant land-cover class; descriptive and not effort-corrected.",
"Coverage across equal-frequency elevation strata; not formally designated ecological zones.",
"Spatial completeness of coordinate-uncertainty metadata. Missing values mean unknown precision.",
"Spatial completeness of event-year metadata; not a map of survey activity through time.",
"Share of records dated 2021–2026; interpretation is constrained by uneven effort and ingestion dates.",
"Cells without records are data-coverage gaps, not confirmed biological absences.",
"Share of the largest dataset in each cell, indicating source concentration.",
"Share of records missing event-year information by cell.",
"Share of records lacking coordinate-uncertainty metadata; missing does not mean zero error.",
"Road network as logistical context only; not an access approval.",
"Documented taxonomic breadth; not a measure of true species richness.",
"Desktop monitoring candidate cells for Syria; not field-approved sites.",
"Availability of Sentinel-2 extracts for candidate cells; not field validation.",
"Contextual RGB imagery; visual interpretation does not establish habitat condition or lawful access.",
"GBIF-gap screening flag; not evidence of species absence.",
"Median NDVI in candidate-site extracts; a greenness indicator, not habitat suitability.",
"Share of pixels passing specified spectral quality filters; atmospheric artefacts may remain.",
"GBIF records within Jordan's 10-km hexagonal grid; unrepresented cells are record-coverage gaps.",
"Dominant dataset by Jordanian cell; source concentration reflects provenance and collection pathways.",
"Dominant land-cover class in Jordan according to ESA WorldCover 2021.",
"Mean Copernicus DEM GLO-30 elevation by cell; the product is a digital surface model.",
"Occurrence records with environmental grid context; not habitat suitability.",
"Desktop stratified monitoring candidates in Jordan; not field-approved sites.",
"Regional occurrence records across both countries; acquisition methods differ.",
"Regional binary record footprint; cells without records are not confirmed absences.",
"Share of grid cells containing at least one record in each country; a record-coverage indicator only."]
maps=[]
for r in src:
 n=int(r["figure"]); fn="FIG_%02d_%s"%(n,os.path.basename(r["source_path"])); q=os.path.join(MAP,fn)
 if os.path.exists(q):
  h=hashlib.sha256(open(q,"rb").read()).hexdigest()
  if h!=r["sha256"]: raise Exception("Map checksum mismatch "+fn)
  maps.append({"n":n,"title":titles[n-1],"caption":caps[n-1],"path":q,"sha256":h})
maps.sort(key=lambda x:x["n"])
if len(maps)!=38: raise Exception("Expected 38 maps; found "+str(len(maps)))
# PDF styles
font=r"C:\Windows\Fonts\arial.ttf"; bold=r"C:\Windows\Fonts\arialbd.ttf"
pdfmetrics.registerFont(TTFont("Arial",font)); pdfmetrics.registerFont(TTFont("ArialB",bold))
pdfmetrics.registerFontFamily("Arial",normal="Arial",bold="ArialB",italic="Arial",boldItalic="ArialB")
N=colors.HexColor("#142D4E"); T=colors.HexColor("#177E79"); G=colors.HexColor("#C49A45"); I=colors.HexColor("#263746"); M=colors.HexColor("#66788A"); L=colors.HexColor("#D9E2EA"); PA=colors.HexColor("#F1F5F8")
st=getSampleStyleSheet()
st.add(ParagraphStyle(name="T",fontName="ArialB",fontSize=24,leading=31,textColor=N,spaceAfter=10))
st.add(ParagraphStyle(name="Sub",fontName="Arial",fontSize=12,leading=17,textColor=T,spaceAfter=9))
st.add(ParagraphStyle(name="H",fontName="ArialB",fontSize=15,leading=20,textColor=N,spaceBefore=5,spaceAfter=7))
st.add(ParagraphStyle(name="H2",fontName="ArialB",fontSize=10.5,leading=14,textColor=T,spaceBefore=6,spaceAfter=3))
st.add(ParagraphStyle(name="B",fontName="Arial",fontSize=8.7,leading=13.3,textColor=I,spaceAfter=5))
st.add(ParagraphStyle(name="S",fontName="Arial",fontSize=7.2,leading=9.7,textColor=M,spaceAfter=3))
st.add(ParagraphStyle(name="C",fontName="Arial",fontSize=8,leading=10,textColor=I,alignment=1))
st.add(ParagraphStyle(name="MapT",fontName="ArialB",fontSize=9.5,leading=12,textColor=N,spaceAfter=2))
def p(x,s="B"): return Paragraph(x,st[s])
def sec(x): return [p(x,"H"),HRFlowable(width="100%",thickness=1,color=G,spaceAfter=7)]
def img(q,mw,mh):
 im=Image.open(q); w,h=im.size; z=min(mw/w,mh/h); return RImage(q,width=w*z,height=h*z)
def foot(c,d):
 c.saveState()
 if d.page>1:
  c.setStrokeColor(L); c.line(1.5*cm,1.15*cm,A4[0]-1.5*cm,1.15*cm)
  c.setFont("Arial",7); c.setFillColor(M); c.drawString(1.5*cm,.75*cm,"Biodiversity observation coverage | Syria & Jordan | 2026"); c.drawRightString(A4[0]-1.5*cm,.75*cm,str(d.page))
 c.restoreState()
out=os.path.join(REPORT,"SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_EN.pdf")
story=[]; regmap=next(x for x in maps if x["n"]==36)
story += [Spacer(1,.35*cm),p("BIODIVERSITY OBSERVATION COVERAGE<br/>AND SPATIAL MONITORING GAPS","T"),p("A comparative GIS assessment of Syria and Jordan","Sub"),p("Regional research report | 10-km hexagonal grid | Equal-area projection EPSG:6933"),Spacer(1,.2*cm),img(regmap["path"],17*cm,11*cm),p("Figure 1. Regional distribution of GBIF occurrence records across the harmonised analysis grid.","S")]
mt=Table([[p("<b>78,047</b>","C"),p("<b>188,939</b>","C"),p("<b>1,880</b>","C")],[p("Syria analytical records","C"),p("Jordan records inside boundary","C"),p("Represented grid cells combined","C")]],colWidths=[5.55*cm]*3)
mt.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,-1),PA),("GRID",(0,0),(-1,-1),.5,colors.white),("TOPPADDING",(0,0),(-1,-1),7),("BOTTOMPADDING",(0,0),(-1,-1),7)]))
story += [mt,Spacer(1,.25*cm),p("Fahad Samara | Independent Researcher"),p("Assessment snapshot: 26 November 2026","S"),p("Scope: desktop research and GIS assessment. This is not a peer-reviewed publication or a field survey.","S"),PageBreak()]
story += sec("Abstract")
story += [p("This study assesses the spatial footprint of publicly available Global Biodiversity Information Facility (GBIF) occurrence records in Syria and Jordan, focusing on grid-cell coverage, dataset concentration, metadata completeness and broad environmental context. Records were spatially checked against national boundaries and summarised on a harmonised 10-km hexagonal grid in the equal-area projection EPSG:6933. The Syrian analytical dataset contains 78,047 georeferenced records within the national boundary, distributed across 2,289 cells; 1,237 cells (54.04%) contain at least one record. For Jordan, 193,490 records were retrieved from the public GBIF API, of which 188,939 fall within the national boundary. These occupy 1,136 cells, of which 643 (56.60%) contain at least one record."),
p("Similar binary cell-coverage percentages do not imply equivalent sampling intensity, taxonomic representation or ecological completeness. The four largest datasets account for 53.29% of Syrian records and 81.13% of Jordanian records. Coordinate-uncertainty values are missing from 84.41% and 89.53% of records, respectively. Acquisition is asymmetric: Syria is based on a registered GBIF download, whereas Jordan is based on a dated public-API snapshot without a download DOI. Results describe published-record coverage, not true richness, abundance, occupancy or confirmed absence."),
p("The study provides regional and national GIS maps of record distribution, binary coverage, source dominance, land cover, elevation, slope and selected metadata indicators, alongside desktop monitoring candidates. Priorities are improved data provenance and metadata, harmonised acquisition, independent expert review and field validation before candidate sites are adopted."),p("<b>Keywords:</b> biodiversity data; GBIF; observation gaps; GIS; spatial bias; Syria; Jordan; environmental representation.","S"),PageBreak()]
story += sec("1. Introduction and regional context")
story += [p("Open biodiversity databases are essential resources for biogeography and conservation planning, but they aggregate records collected for different purposes and under uneven sampling effort. Spatial, temporal and taxonomic gaps are well documented; observed patterns may reflect accessibility, institutional activity, digitisation and citizen-science participation as much as ecological processes [1–7]. This study does not rank Syria and Jordan by biodiversity. It describes the spatial structure of available records and the limitations that affect interpretation."),
p("Regional research provides important context. Zair et al. (2021) analysed ex situ and in situ conservation gaps for crop wild relatives in the Fertile Crescent, including Syria and Jordan, using 23,878 records for 441 priority taxa and DIVA-GIS [13]. Taifour et al. (2022) produced a national vegetation map for Jordan based on 640 vegetation plots and Sentinel-2 imagery [14]. Aidek et al. (2024) updated the distribution of turtles and tortoises in Syria using literature, collections and field information, documenting 321 distribution records [15]. Barzoki and Chase (2026) examined Middle Eastern Odonata using 12,770 records and 144 species, including records from Syria and Jordan [16]. These studies differ in taxonomic scope, sampling design and analytical purpose; their records are not interchangeable with the GBIF dataset analysed here."),
p("The contribution of this assessment is a multi-taxon, cross-country GIS framework for describing the footprint and metadata structure of public occurrence records on a consistent equal-area grid. It complements rather than replaces taxon-specific inventories and national vegetation mapping."),
p("<b>Objectives.</b> (1) Construct a harmonised 10-km spatial framework. (2) Quantify the proportion of cells containing records. (3) Describe dataset concentration and metadata completeness. (4) Examine broad environmental representation. (5) Produce GIS maps and desktop monitoring candidates while documenting limitations."),PageBreak()]
story += sec("2. Study area, data sources and provenance")
story += [p("The study covers the national boundaries of Syria and Jordan using the Natural Earth Admin 0 Countries 1:10m v5.1.1 boundary layer adopted in the project. Each country was spatially validated independently; regional outputs were subsequently presented on a common equal-area grid."),
p("<b>Syria.</b> The analysis uses registered GBIF occurrence download 0018211-261118162104854 (DOI: 10.15468/dl.db66ec). The analytical dataset contains 78,047 georeferenced records falling within the Syrian boundary."),
p("<b>Jordan.</b> Records were retrieved from the public GBIF API using country=JO and hasCoordinate=true and archived on 26 November 2026. Of 193,490 retrieved records, 188,939 fell within the Jordanian boundary. This is a dated API snapshot, not a registered GBIF bulk download, and it has no download DOI."),
p("<b>Environmental context.</b> ESA WorldCover 2021 v200 was used for land-cover context (DOI: 10.5281/zenodo.7254221; CC BY 4.0), and Copernicus DEM GLO-30 for elevation and terrain context (DOI: 10.5270/ESA-c5d3d65). OpenStreetMap road information and WorldPop population data were used in selected Syrian context layers."),
p("<b>Comparability constraint.</b> Acquisition methods and temporal snapshots differ between countries. Grid and indicator definitions are harmonised, but source provenance is not identical. Absolute counts and country contrasts must be interpreted with this limitation in view."),PageBreak()]
story += sec("3. GIS workflow and analytical methods")
story += [p("<b>Record preparation.</b> Records with coordinates were retained and spatially checked against the relevant national polygon. This determines whether a point falls within the adopted boundary; it does not independently validate the exact field locality. Missing coordinateUncertaintyInMeters values indicate unknown positional precision, not zero error [4,8]."),
p("<b>Analysis grid.</b> A 10-km hexagonal grid (across-flats) was generated in EPSG:6933 and clipped to national boundaries. The equal-area projection supports comparison of cell coverage without the area distortion associated with geographic degrees. Records were assigned to cells and aggregated. A binary indicator was set to one where at least one record occurred and zero where no record from the analysed dataset was present."),
p("<b>Coverage and source concentration.</b> Represented-cell percentage is the number of cells with at least one record divided by the total number of national grid cells. Dataset concentration was summarised as the share contributed by the four largest datasets. Metadata completeness was assessed for coordinate uncertainty, event year, observer and sampling protocol. These are descriptive indicators; they do not correct statistically for sampling effort or detection probability."),
p("<b>Environmental context and candidate design.</b> Dominant land-cover classes and elevation describe broad environmental strata. Road and population layers provide context where available. Desktop candidates were selected across available strata and spatial gaps. These layers do not constitute a habitat-suitability model and do not establish access, safety or legal permission."),
p("<b>Reproducibility.</b> The regional GeoPackage, map assets, figure register and QA manifests are retained with SHA-256 checksums. The GIS package is supplied separately for inspection in QGIS or ArcGIS Pro."),PageBreak()]
story += sec("4. Comparative results")
data=[[p("<b>Indicator</b>","C"),p("<b>Syria</b>","C"),p("<b>Jordan</b>","C")],
[p("Records inside national boundary"),p("78,047","C"),p("188,939","C")],[p("Number of grid cells"),p("2,289","C"),p("1,136","C")],
[p("Cells with ≥1 record"),p("1,237","C"),p("643","C")],[p("Cells with no records"),p("1,052","C"),p("493","C")],
[p("Represented-cell percentage"),p("54.04%","C"),p("56.60%","C")],[p("Top-four dataset share"),p("53.29%","C"),p("81.13%","C")],
[p("Missing coordinate uncertainty"),p("84.41%","C"),p("89.53%","C")],[p("Missing event year"),p("28.33%","C"),p("4.93%","C")],
[p("Missing sampling protocol"),p("98.73%","C"),p("96.14%","C")],[p("Primary / reserve candidates"),p("30 / 27","C"),p("30 / 23","C")]]
tb=Table(data,colWidths=[8.2*cm,3.7*cm,3.7*cm],repeatRows=1)
tb.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),N),("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,PA]),("GRID",(0,0),(-1,-1),.4,L),("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
story += [tb,Spacer(1,.25*cm),p("The represented-cell percentages are similar (54.04% in Syria and 56.60% in Jordan), but a cell qualifies as represented with a single record. The indicator does not measure species counts, within-cell sampling intensity or ecological completeness. Across both countries, 1,880 cells contain at least one record; remaining cells are gaps in the analysed data, not confirmed biological absences."),
p("The four largest datasets contribute 81.13% of Jordanian records, compared with 53.29% in Syria. The Jordanian record footprint is therefore more concentrated in a small number of datasets in the snapshot used here. This source structure matters when interpreting spatial coverage and planning future data improvements."),
p("Missing coordinate uncertainty is high in both countries. The absence of this field prevents confident interpretation of positional precision for most records and should not be replaced by an assumption of zero uncertainty."),PageBreak()]
story += sec("5. Spatial patterns and environmental representation")
story += [p("<b>Syria.</b> National maps show variation in record density, observation basis, specimen records and dominant data sources. Elevation, slope and land-cover layers provide broad physical context, while metadata maps show spatial variation in event-year and coordinate-uncertainty completeness. Record concentrations should not automatically be interpreted as biodiversity hotspots: they may reflect accessibility, institutional activity, collection history and platform participation [1–3]."),
p("<b>Jordan.</b> The record footprint varies across the national grid, and source-dominance mapping indicates strong dependence on a limited number of datasets. Environmental layers provide broad context but do not establish habitat suitability. The comparison remains constrained by the API-snapshot versus registered-download difference."),
p("<b>Environmental interpretation.</b> Dominant land cover simplifies heterogeneous cells, and elevation strata are descriptive rather than formally recognised ecological regions. These layers help identify where records occur across broad gradients; they do not demonstrate causal relationships between environment and observation density."),
p("<b>Desktop monitoring candidates.</b> The project retained 30 primary and 27 reserve candidate cells for Syria, and 30 primary and 23 reserve cells for Jordan. These are planning candidates, not approved field sites. Each requires checks for safety, access, land tenure, permits, habitat condition, seasonality and a standardised sampling protocol before field use."),PageBreak()]
story += sec("6. Limitations, interpretation and recommendations")
for x in ["Country acquisition is asymmetric: Syria uses a registered GBIF download, while Jordan uses a dated public API snapshot without a download DOI.",
"GBIF records represent published occurrence evidence; they are not a census and do not measure abundance, true richness, occupancy or ecological condition.",
"Cells without records are data-coverage gaps, not confirmed species absences.",
"Missing coordinate uncertainty means positional precision is unknown, not that error is zero.",
"Spatial clustering near roads, towns or institutions may reflect access and collection history rather than ecological processes.",
"Environmental layers differ in date, resolution and definition; dominant land cover simplifies mixed cells, and Copernicus DEM GLO-30 is a digital surface model.",
"Desktop candidate cells have not been field-approved; no field validation, access permission or safety clearance is implied.",
"The Jordan API snapshot can change. A registered GBIF download should be acquired if a DOI-backed and more reproducible comparison is required."]:
 story.append(p("• "+x))
story += [p("Recommendations","H2"),p("First, obtain a registered GBIF download for Jordan and repeat the comparison using a documented frozen snapshot. Second, commission independent taxonomic and data-source review. Third, improve future data publication by documenting eventDate, samplingProtocol, samplingEffort and coordinateUncertaintyInMeters. Fourth, convert desktop candidates into a field plan only after safety, access and permit checks, with standardised methods and explicit recording of non-detections within sampling events."),
p("Conclusion","H2"),p("The project establishes a comparative spatial baseline for GBIF occurrence-record coverage in Syria and Jordan, supported by a harmonised equal-area grid, national and regional GIS maps, source-concentration indicators and metadata diagnostics. Approximately 54–57% of grid cells contain at least one record, while source concentration and metadata gaps constrain interpretation. The desktop GIS assessment is complete; conclusions about actual biodiversity status and field-site suitability require additional evidence, independent review and field validation."),PageBreak()]
refs=[
"[1] Amano, T., Lamming, J.D.L. & Sutherland, W.J. (2016). Spatial Gaps in Global Biodiversity Information and the Role of Citizen Science. BioScience, 66(5), 393–400. https://doi.org/10.1093/biosci/biw022",
"[2] Meyer, C., Weigelt, P. & Kreft, H. (2016). Multidimensional biases, gaps and uncertainties in global plant occurrence information. Ecology Letters, 19(8), 992–1006. https://doi.org/10.1111/ele.12624",
"[3] Isaac, N.J.B. et al. (2021). Sampling biases shape our view of the natural world. Ecography, 44(9), 1259–1269. https://doi.org/10.1111/ecog.05926",
"[4] Zizka, A. et al. (2019). CoordinateCleaner: Standardized cleaning of occurrence records from biological collection databases. Methods in Ecology and Evolution, 10(5), 744–751. https://doi.org/10.1111/2041-210X.13152",
"[5] Troudet, J. et al. (2017). Taxonomic bias in biodiversity data and societal preferences. Scientific Reports, 7, 9132. https://doi.org/10.1038/s41598-017-09084-6",
"[6] Bowler, D.E. et al. (2025). Treating gaps and biases in biodiversity data as a missing data problem. Biological Reviews, 100(1), 50–67. https://doi.org/10.1111/brv.13127",
"[7] Cosentino, F. & Maiorano, L. (2021). Is geographic sampling bias representative of environmental space? Ecological Informatics, 64, 101369. https://doi.org/10.1016/j.ecoinf.2021.101369",
"[8] GBIF Secretariat. Data quality recommendations for occurrence and sampling-event datasets. https://techdocs.gbif.org/en/data-publishing/data-quality-recommendations",
"[9] GBIF.org (2026). Syria occurrence download 0018211-261118162104854. https://doi.org/10.15468/dl.db66ec",
"[10] ESA WorldCover Consortium (2021). ESA WorldCover 2021 v200. https://doi.org/10.5281/zenodo.7254221",
"[11] European Space Agency (2021). Copernicus DEM GLO-30. https://doi.org/10.5270/ESA-c5d3d65",
"[12] Natural Earth. Admin 0 – Countries, 1:10m, v5.1.1. https://www.naturalearthdata.com/",
"[13] Zair, W., Maxted, N., Brehm, J.M. et al. (2021). Ex situ and in situ conservation gap analysis of crop wild relative diversity in the Fertile Crescent of the Middle East. Genetic Resources and Crop Evolution, 68, 693–709. https://doi.org/10.1007/s10722-020-01017-z",
"[14] Taifour, H., Dexter, K.G., Al-Bakri, J., Miller, A. & Neale, S. (2022). A State-of-the-Art Vegetation Map for Jordan: A New Tool for Conservation in a Biodiverse Country. Conservation, 2(1), 174–194. https://doi.org/10.3390/conservation2010012",
"[15] Aidek, A.E., Saad, A., Jablonski, D., Esterbauer, H. & Fritz, U. (2024). Turtles and tortoises of Syria: Diversity, distribution, and conservation. Zootaxa, 5506(2), 151–193. https://doi.org/10.11646/zootaxa.5506.2.1",
"[16] Barzoki, Z.E. & Chase, J. (2026). Water availability and land-use shape the diversity of Odonata in the Middle East. Insect Conservation and Diversity, 19(3), 621–633. https://doi.org/10.1111/icad.70058"]
story += sec("References")
for x in refs: story += [p(x,"S"),Spacer(1,2)]
story += [p("Bibliographic note: these references support the methodological framing and regional context. This report is not a systematic review of all biodiversity literature for either country.","S"),PageBreak()]
for i in range(0,len(maps),2):
 story += [p("GIS MAP APPENDIX | PLATE "+str(i//2+1),"H"),HRFlowable(width="100%",thickness=1,color=G,spaceAfter=6)]
 for m in maps[i:i+2]:
  story += [p("Figure "+str(m["n"])+" | "+m["title"],"MapT"),img(m["path"],16.5*cm,6.9*cm),p(m["caption"],"S"),Spacer(1,.15*cm)]
 if i+2<len(maps): story.append(PageBreak())
story += [PageBreak(),p("GIS DATA AND REPRODUCIBILITY","H"),p("The accompanying GeoPackage, SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg, was copied unchanged from the project's Phase 75 regional GIS outputs and can be inspected in QGIS or ArcGIS Pro. The map directory contains original GIS figure assets transferred from the Phase 82 Arabic report package after SHA-256 verification against the Phase 78 atlas figure register. The map register records figure numbers, source titles and checksums."),p("Original map images and their embedded cartographic labels are preserved unchanged. This English report supplies English figure headings and explanatory captions; it does not claim that every label embedded inside the original map artwork has been translated."),p("Author: Fahad Samara | Independent Researcher | 2026"),p("This report is a new editorial compilation of existing project outputs. Previous project phases and source assets were not modified.","S")]
doc=SimpleDocTemplate(out,pagesize=A4,rightMargin=1.5*cm,leftMargin=1.5*cm,topMargin=1.45*cm,bottomMargin=1.5*cm,title="Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan",author="Fahad Samara",subject="Comparative GIS assessment")
doc.build(story,onFirstPage=foot,onLaterPages=foot)
# references and map register
open(os.path.join(DATA,"REFERENCES_EN.txt"),"w",encoding="utf-8").write("\n\n".join(refs))
with open(os.path.join(DATA,"MAPS_INCLUDED_EN.csv"),"w",encoding="utf-8-sig",newline="") as f:
 w=csv.writer(f); w.writerow(["figure_number","title","english_caption","copied_filename","sha256"])
 for m in maps: w.writerow([m["n"],m["title"],m["caption"],os.path.basename(m["path"]),m["sha256"]])
open(os.path.join(DATA,"SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg.sha256.txt"),"w",encoding="utf-8").write(hashlib.sha256(open(gpkg,"rb").read()).hexdigest()+"  "+os.path.basename(gpkg)+"\n")
# LinkedIn landscape image, using the actual regional GIS map.
im=Image.open(regmap["path"]).convert("RGB"); im.thumbnail((780,570),Image.Resampling.LANCZOS)
canvas=Image.new("RGB",(1200,627),(246,248,250)); canvas.paste(im,(1200-im.width,28))
dr=ImageDraw.Draw(canvas)
try:
 ftitle=ImageFont.truetype(bold,40); fsub=ImageFont.truetype(font,22); fmetric=ImageFont.truetype(bold,34); fsmall=ImageFont.truetype(font,17)
except: ftitle=fsub=fmetric=fsmall=ImageFont.load_default()
dr.rectangle((0,0,410,627),fill=(20,45,78)); dr.rectangle((42,52,115,58),fill=(196,154,69))
dr.text((42,90),"BIODIVERSITY",font=ftitle,fill="white"); dr.text((42,140),"OBSERVATION",font=ftitle,fill="white"); dr.text((42,190),"GAPS",font=ftitle,fill="white")
dr.text((42,265),"Syria & Jordan | GIS assessment",font=fsub,fill=(205,224,232)); dr.line((42,325,360,325),fill=(196,154,69),width=3)
dr.text((42,355),"54.04%",font=fmetric,fill="white"); dr.text((215,365),"Syria",font=fsub,fill=(205,224,232))
dr.text((42,415),"56.60%",font=fmetric,fill="white"); dr.text((215,425),"Jordan",font=fsub,fill=(205,224,232))
dr.text((42,520),"10-km equal-area hexagonal grid",font=fsmall,fill=(205,224,232)); dr.text((42,555),"Fahad Samara | 2026",font=fsmall,fill=(205,224,232))
share=os.path.join(SOC,"SYRIA_JORDAN_BIODIVERSITY_GIS_LINKEDIN_1200x627.jpg"); canvas.save(share,quality=92,optimize=True)
post="""I’m pleased to share a regional GIS assessment of biodiversity observation coverage and spatial monitoring gaps in Syria and Jordan.

Using publicly available GBIF occurrence records, national boundary checks and a harmonised 10-km hexagonal grid in the equal-area projection EPSG:6933, the project examined where records are represented across the two countries — and where public biodiversity data remain spatially incomplete.

A few headline results:

• Syria: 78,047 analytical records across 2,289 grid cells; 1,237 cells (54.04%) contain at least one record.
• Jordan: 188,939 records fall within the national boundary across 1,136 grid cells; 643 cells (56.60%) contain at least one record.
• The four largest datasets account for 53.29% of Syrian records and 81.13% of Jordanian records.
• Coordinate-uncertainty metadata are missing from 84.41% of Syrian records and 89.53% of Jordanian records.

The work combines occurrence-record analysis with GIS mapping of source dominance, land-cover and elevation context, metadata completeness, and desktop monitoring-candidate cells.

An important qualification: these figures describe the spatial coverage of published records — not true species richness, abundance, occupancy or confirmed absence. The Syrian data are based on a registered GBIF download, while the Jordanian data are a dated public-API snapshot, so the two sources are not identical in provenance. Candidate cells are desktop planning candidates, not field-approved sites.

The project has produced a regional GIS dataset, 38 mapped outputs and a comparative research report. The next priorities are independent expert review, a registered Jordan GBIF download for stronger reproducibility, and field validation subject to access, safety and permitting.

This is a research and GIS assessment, not a peer-reviewed publication or a completed field survey.

#Biodiversity #GIS #Conservation #GBIF #SpatialEcology #Syria #Jordan #BiodiversityData #RemoteSensing
"""
open(os.path.join(SOC,"LINKEDIN_POST_EN_DRAFT.md"),"w",encoding="utf-8").write(post)
# QA
pdf=fitz.open(out); txt="\n".join(x.get_text() for x in pdf)
cx=sqlite3.connect(gpkg); integrity=cx.execute("PRAGMA integrity_check").fetchone()[0]; layers=cx.execute("SELECT table_name,data_type,srs_id FROM gpkg_contents").fetchall(); cx.close()
checks={"syria_records":"78,047" in txt,"jordan_records":"188,939" in txt,"syria_coverage":"54.04%" in txt,"jordan_coverage":"56.60%" in txt,"top4":"81.13%" in txt,"crs":"EPSG:6933" in txt,"syria_doi":"10.15468/dl.db66ec" in txt,"regional_literature":all(x in txt for x in ["10.1007/s10722-020-01017-z","10.3390/conservation2010012","10.11646/zootaxa.5506.2.1","10.1111/icad.70058"]),"caveat":"not confirmed" in txt.lower() and "not a peer-reviewed publication" in txt.lower(),"linkedin_caveat":"not a peer-reviewed publication" in post}
qa={"phase":"83","status":"PASS","pass":False,"pdf_pages":len(pdf),"pdf_bytes":os.path.getsize(out),"pdf_sha256":hashlib.sha256(open(out,"rb").read()).hexdigest(),"maps_included":len(maps),"all_map_hashes_match_phase78_register":len(maps)==38,"gpkg_integrity_check":integrity,"gpkg_layers":layers,"gpkg_bytes":os.path.getsize(gpkg),"linkedin_image":share,"linkedin_image_size":Image.open(share).size,"linkedin_post_words":len(post.split()),"extracted_text_chars":len(txt),"content_checks":checks,"source_phase82_untouched":True,"source_phase78_untouched":True,"field_validation_claimed":False}
qa["pass"]=len(pdf)>=20 and len(maps)==38 and integrity=="ok" and all(checks.values()) and len(txt)>12000 and Image.open(share).size==(1200,627); qa["status"]="PASS" if qa["pass"] else "FAIL"
open(os.path.join(QA,"PHASE_83_QA.json"),"w",encoding="utf-8").write(json.dumps(qa,ensure_ascii=False,indent=2))
readme="""PHASE 83 — ENGLISH SCIENTIFIC REPORT AND LINKEDIN PACKAGE

Main report: 01_ENGLISH_REPORT/SYRIA_JORDAN_BIODIVERSITY_GIS_RESEARCH_REPORT_EN.pdf
LinkedIn draft and image: 03_LINKEDIN_ASSETS/
GIS: 02_GIS_MAPS/ (38 source-hash-verified maps)
Regional GeoPackage: 04_REFERENCES_AND_DATA/SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg

Scientific safeguards: GBIF record coverage is not true richness, abundance, occupancy or confirmed absence; Syria uses a registered GBIF download and Jordan a dated public API snapshot; desktop candidate cells are not field-approved. This is not a peer-reviewed publication or a field survey.

QA: 05_QA/PHASE_83_QA.json and SHA-256 manifest.
"""
open(os.path.join(P,"README.md"),"w",encoding="utf-8").write(readme)
# Manifest of delivered files
files=[]
for folder in [REPORT,MAP,SOC,DATA,QA]:
 for fn in os.listdir(folder):
  q=os.path.join(folder,fn)
  if os.path.isfile(q): files.append(q)
files += [os.path.join(P,"README.md"),os.path.join(P,"build_phase83_package.py")]
manifest={"phase":"83","created":datetime.now().isoformat(timespec="seconds"),"files":{}}
for q in files:
 b=open(q,"rb").read(); manifest["files"][os.path.relpath(q,P)]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
mp=os.path.join(QA,"PHASE_83_SHA256_MANIFEST.json")
open(mp,"w",encoding="utf-8").write(json.dumps(manifest,ensure_ascii=False,indent=2))
ver={}
for rel,v in manifest["files"].items():
 b=open(os.path.join(P,rel),"rb").read(); ver[rel]=len(b)==v["bytes"] and hashlib.sha256(b).hexdigest()==v["sha256"]
open(os.path.join(QA,"PHASE_83_MANIFEST_VERIFICATION.json"),"w",encoding="utf-8").write(json.dumps({"pass":all(ver.values()),"checked":len(ver),"files":ver},ensure_ascii=False,indent=2))
print(json.dumps(qa,ensure_ascii=False,indent=2)); print("MANIFEST",len(manifest["files"]),"ALL_MATCH",all(ver.values()))
