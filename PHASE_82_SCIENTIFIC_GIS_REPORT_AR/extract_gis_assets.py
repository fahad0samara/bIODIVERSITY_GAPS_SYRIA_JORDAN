import os,csv,hashlib,shutil,json
BASE=r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"
PHASE=os.path.join(BASE,"PHASE_82_SCIENTIFIC_GIS_REPORT_AR")
reg=os.path.join(BASE,"PHASE_78_FINAL_REGIONAL_REPORT_ATLAS_AND_PROJECT_CLOSURE","02_REGIONAL_ATLAS","REGIONAL_ATLAS_FIGURE_REGISTER.csv")
dest=os.path.join(PHASE,"02_GIS_MAPS")
selected=list(range(1,39))
rows=list(csv.DictReader(open(reg,encoding="utf-8-sig",newline="")))
wanted=[r for r in rows if int(r["figure"]) in selected]
index={}
for root,dirs,files in os.walk(BASE):
    dirs[:]=[x for x in dirs if not x.startswith("PHASE_82_")]
    for fn in files:
        if fn.lower().endswith((".png",".jpg",".jpeg",".tif",".tiff")):
            index.setdefault(fn.lower(),[]).append(os.path.join(root,fn))
report=[]
for r in wanted:
    fn=os.path.basename(r["source_path"])
    matches=index.get(fn.lower(),[])
    good=[]
    for p in matches:
        h=hashlib.sha256(open(p,"rb").read()).hexdigest()
        if h==r["sha256"]: good.append((p,h))
    if not good:
        report.append({"figure":r["figure"],"title":r["title"],"status":"NOT_FOUND_OR_HASH_MISMATCH","matches":matches[:3]})
        continue
    src=good[0][0]
    target=os.path.join(dest,f"FIG_{int(r['figure']):02d}_{fn}")
    shutil.copy2(src,target)
    report.append({"figure":r["figure"],"title":r["title"],"status":"COPIED_HASH_VERIFIED","source":src,"target":target,"sha256":good[0][1],"caption":r["caption"],"width_px":r["width_px"],"height_px":r["height_px"]})
# Copy regional GPKG as a reader-ready GIS deliverable
gpkg=os.path.join(BASE,"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS","02_REGIONAL_SPATIAL_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg")
gpkgout=os.path.join(PHASE,"03_REFERENCES_AND_DATA","SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg")
if os.path.exists(gpkg): shutil.copy2(gpkg,gpkgout)
out={"selected_figures":len(wanted),"copied_verified":sum(x["status"]=="COPIED_HASH_VERIFIED" for x in report),"issues":[x for x in report if x["status"]!="COPIED_HASH_VERIFIED"],"figures":report,"gpkg_copied":os.path.exists(gpkgout),"gpkg_bytes":os.path.getsize(gpkgout) if os.path.exists(gpkgout) else None}
with open(os.path.join(PHASE,"04_QA","ASSET_EXTRACTION_REPORT.json"),"w",encoding="utf-8") as f: json.dump(out,f,ensure_ascii=False,indent=2)
print(json.dumps({k:v for k,v in out.items() if k!="figures"},ensure_ascii=False,indent=2))
