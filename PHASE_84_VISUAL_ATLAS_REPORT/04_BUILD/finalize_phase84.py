import os,shutil,csv,json,hashlib,sqlite3,fitz
from datetime import datetime
P=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_84_VISUAL_ATLAS_REPORT"
SRC=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_83_ENGLISH_PUBLICATION_LINKEDIN"
pdf=os.path.join(P,"01_REPORT_PDF","SYRIA_JORDAN_BIODIVERSITY_VISUAL_GIS_ATLAS_EN.pdf")
maps=os.path.join(P,"02_GIS_MAPS"); qa_dir=os.path.join(P,"03_QA")
data=os.path.join(P,"04_DATA"); os.makedirs(data,exist_ok=True)
gpkg_src=os.path.join(SRC,"04_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg")
gpkg=os.path.join(data,os.path.basename(gpkg_src)); shutil.copy2(gpkg_src,gpkg)
rows=[]
for i in range(1,39):
 fs=[x for x in os.listdir(maps) if x.startswith(f"FIG_{i:02d}_")]
 if len(fs)!=1: raise Exception(f"Map {i} missing or duplicated")
 fp=os.path.join(maps,fs[0]); rows.append([i,fs[0],hashlib.sha256(open(fp,"rb").read()).hexdigest()])
with open(os.path.join(data,"MAP_REGISTER_AND_SHA256.csv"),"w",encoding="utf-8-sig",newline="") as f:
 w=csv.writer(f); w.writerow(["figure_number","filename","sha256"]); w.writerows(rows)
readme="""# Phase 84 — Visual GIS Atlas Report

A redesigned, poster-inspired A3 portrait PDF for the Syria–Jordan biodiversity observation coverage project.

## Main PDF
01_REPORT_PDF/SYRIA_JORDAN_BIODIVERSITY_VISUAL_GIS_ATLAS_EN.pdf

## Design
- 14 A3 portrait pages with infographic-style hierarchy, metric cards and integrated map panels.
- All 38 existing GIS map assets are incorporated into the PDF; the regional map is also used on the cover.
- Maps are placed in thematic sections: Syria record footprint, environmental context, data quality, monitoring design, Jordan coverage and regional comparison.
- Existing map images are retained without changing their cartographic content.

## Companion GIS
- 02_GIS_MAPS/: 38 map assets.
- 04_DATA/SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg: regional GeoPackage copied without modification.
- 04_DATA/MAP_REGISTER_AND_SHA256.csv: figure file names and checksums.

## Scientific interpretation
GBIF record coverage is not true richness, abundance, occupancy or confirmed absence. Syria uses a registered GBIF download; Jordan uses a dated public API snapshot. Desktop candidate cells are not field-approved. This is a desktop GIS assessment, not a peer-reviewed paper or field survey.

## QA
See 03_QA/PHASE_84_QA.json and 03_QA/PHASE_84_SHA256_MANIFEST.json.
"""
open(os.path.join(P,"README.md"),"w",encoding="utf-8").write(readme)
db=sqlite3.connect(gpkg); integrity=db.execute("PRAGMA integrity_check").fetchone()[0]
layers=db.execute("SELECT table_name FROM gpkg_contents").fetchall(); db.close()
doc=fitz.open(pdf); txt=" ".join(x.get_text() for x in doc)
checks={
"pdf_opens":len(doc)==14,
"38_maps_in_report":sum(len(x.get_images(full=True)) for x in doc)>=38,
"38_map_files_present":len(rows)==38,
"all_map_hashes_64_chars":all(len(x[2])==64 for x in rows),
"gpkg_integrity_ok":integrity=="ok",
"gpkg_has_layers":len(layers)>0,
"key_metrics_present":all(x in txt for x in ["78,047","188,939","54.04%","56.60%","53.29%","81.13%"]),
"method_and_limitations_present":all(x in txt.lower() for x in ["epsg:6933","not confirmed","not true richness","public gbif api snapshot"]),
"visual_previews_present":all(os.path.exists(os.path.join(qa_dir,f"VISUAL_PAGE_{i:02d}.png")) for i in [1,2,5,9,13]),
"source_map_assets_match":all(hashlib.sha256(open(os.path.join(maps,x[1]),"rb").read()).hexdigest()==x[2] for x in rows)
}
qpath=os.path.join(qa_dir,"PHASE_84_QA.json"); old=json.load(open(qpath,encoding="utf-8"))
old.update({"status":"PASS" if all(checks.values()) else "FAIL","pass":all(checks.values()),"finalized_local":datetime.now().isoformat(timespec="seconds"),"pdf_pages":len(doc),"embedded_images_total":sum(len(x.get_images(full=True)) for x in doc),"gpkg_integrity_check":integrity,"gpkg_layers":[x[0] for x in layers],"checks_final":checks,"map_register_rows":len(rows)})
json.dump(old,open(qpath,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
manifest={}
for root,dirs,files in os.walk(P):
 for fn in files:
  fp=os.path.join(root,fn)
  if fn!="PHASE_84_SHA256_MANIFEST.json": manifest[os.path.relpath(fp,P)]=hashlib.sha256(open(fp,"rb").read()).hexdigest()
json.dump(manifest,open(os.path.join(qa_dir,"PHASE_84_SHA256_MANIFEST.json"),"w",encoding="utf-8"),indent=2)
verified=all(hashlib.sha256(open(os.path.join(P,k),"rb").read()).hexdigest()==v for k,v in manifest.items())
json.dump({"files":len(manifest),"all_verified":verified,"pass":verified and all(checks.values())},open(os.path.join(qa_dir,"PHASE_84_MANIFEST_VERIFICATION.json"),"w",encoding="utf-8"),indent=2)
print(json.dumps({"status":old["status"],"checks":checks,"manifest_files":len(manifest),"manifest_verified":verified,"pdf_pages":len(doc),"pdf_bytes":os.path.getsize(pdf),"gpkg_integrity":integrity},indent=2))
