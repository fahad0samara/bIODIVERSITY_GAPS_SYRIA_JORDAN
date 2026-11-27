from pathlib import Path
import re,json,collections,hashlib,datetime,csv
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
O=R/"PHASE_68_FINAL_PROJECT_INVENTORY"/"01_INVENTORY"
lines=[]
for p in sorted(R.glob("PHASE_*")):
 if not p.is_dir(): continue
 m=re.match(r"PHASE_(\d+)_",p.name)
 if not m: continue
 n=int(m.group(1))
 reports=list(p.glob("**/*REPORT*.md"))+list(p.glob("PHASE_*_REPORT.md"))
 reports=list(dict.fromkeys(reports))
 manifests=list(p.glob("**/*MANIFEST*"))
 qa=list(p.glob("**/*QA*.json"))
 summaries=list(p.glob("**/*SUMMARY*.md"))+list(p.glob("**/*SUMMARY*.csv"))
 state=[]
 for f in reports[:2]:
  try:
   s=f.read_text(encoding="utf-8",errors="replace")
   clean=[x.strip() for x in s.splitlines() if x.strip()]
   state.append(" | ".join(clean[:7])[:1000]+" ... END ... "+" | ".join(clean[-6:])[:900])
  except: pass
 lines.append({"phase":n,"folder":p.name,"report_count":len(reports),"manifest_count":len(manifests),"qa_count":len(qa),"summary_count":len(summaries),"reports":[str(x.relative_to(R)) for x in reports[:8]],"qa":[str(x.relative_to(R)) for x in qa[:8]],"manifest":[str(x.relative_to(R)) for x in manifests[:4]],"digest":state})
(O/"PHASE_EVIDENCE_DIGEST.json").write_text(json.dumps(lines,indent=2,ensure_ascii=False),encoding="utf-8")
# spatial assets inventory across the project
assets=[]
for base,ds,fs in __import__("os").walk(R):
 ds[:]=[x for x in ds if x not in {".git","__pycache__"}]
 for fn in fs:
  p=Path(base)/fn
  if p.suffix.lower() in {".png",".jpg",".jpeg",".tif",".tiff",".gpkg",".shp",".geojson",".pdf",".html",".html"}:
   try: sz=p.stat().st_size
   except: continue
   assets.append({"path":str(p.relative_to(R)),"size":sz,"ext":p.suffix.lower()})
assets.sort(key=lambda x:x["path"].lower())
(O/"SPATIAL_MEDIA_ASSET_REGISTER.json").write_text(json.dumps(assets,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"phase_rows":len(lines),"reports_total":sum(x["report_count"] for x in lines),"qa_total":sum(x["qa_count"] for x in lines),"manifests_total":sum(x["manifest_count"] for x in lines),"asset_count":len(assets),"largest_assets":sorted(assets,key=lambda x:x["size"],reverse=True)[:20]},ensure_ascii=False))
