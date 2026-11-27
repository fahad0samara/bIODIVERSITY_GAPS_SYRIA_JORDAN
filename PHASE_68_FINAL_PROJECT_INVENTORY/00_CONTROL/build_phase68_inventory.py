from pathlib import Path
import os, re, json, csv, hashlib, datetime, collections
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_68_FINAL_PROJECT_INVENTORY"
INV=OUT/"01_INVENTORY"
REPORT=OUT/"02_REPORTS"
CONTROL=OUT/"00_CONTROL"
PHASE_RE=re.compile(r"^PHASE_(\d+)_")
rows=[]
phase_stats=collections.defaultdict(lambda: {"files":0,"bytes":0,"reports":[],"manifests":[],"maps":[],"data":[],"scripts":[]})
exts=collections.Counter()
dirs=[]
for base, dnames, fnames in os.walk(ROOT):
    dnames[:] = [x for x in dnames if x not in {".git","__pycache__"}]
    bp=Path(base)
    rel_dir=str(bp.relative_to(ROOT))
    dirs.append(rel_dir)
    phase_match=PHASE_RE.match(bp.name)
    phase_num=int(phase_match.group(1)) if phase_match else None
    for fn in fnames:
        p=bp/fn
        try:
            st=p.stat()
        except OSError:
            continue
        rel=str(p.relative_to(ROOT))
        ext=p.suffix.lower()
        exts[ext or "[no extension]"]+=1
        item={"path":rel,"size_bytes":st.st_size,"modified":datetime.datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds"),"extension":ext}
        rows.append(item)
        m=PHASE_RE.match(rel.split("\\")[0])
        if m:
            q=phase_stats[int(m.group(1))]
            q["files"]+=1; q["bytes"]+=st.st_size
            low=fn.lower()
            if "report" in low or low.endswith("readme.md"): q["reports"].append(rel)
            if "manifest" in low or "sha256" in low: q["manifests"].append(rel)
            if ext in {".png",".jpg",".jpeg",".tif",".tiff",".gpkg",".shp",".geojson",".pdf"}: q["maps"].append(rel)
            if ext in {".csv",".parquet",".gpkg",".shp",".geojson",".json",".xlsx"}: q["data"].append(rel)
            if ext in {".py",".R",".r",".ipynb"}: q["scripts"].append(rel)
rows.sort(key=lambda x:x["path"].lower())
with open(INV/"FILE_INVENTORY.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["path","size_bytes","modified","extension"]); w.writeheader(); w.writerows(rows)
phase_out={}
for n,v in sorted(phase_stats.items()):
    phase_out[str(n)]={k:(sorted(x) if isinstance(x,list) else x) for k,x in v.items()}
summary={
 "generated_local_time":datetime.datetime.now().astimezone().isoformat(),
 "root":str(ROOT),
 "total_files":len(rows),
 "total_bytes":sum(x["size_bytes"] for x in rows),
 "directory_count":len(dirs),
 "extensions":dict(exts.most_common()),
 "phases_detected":sorted(phase_stats),
 "phase_count":len(phase_stats),
 "phase_stats":phase_out,
 "top_level_directories":sorted([x.name for x in ROOT.iterdir() if x.is_dir()]),
 "root_level_files":sorted([x.name for x in ROOT.iterdir() if x.is_file()])
}
(INV/"PROJECT_INVENTORY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
# Read concise evidence from core documents and phase reports
targets=[]
for p in ROOT.glob("PHASE_*"):
    if p.is_dir():
        for f in p.glob("PHASE_*_REPORT.md"):
            targets.append(f)
for rel in ["README.md","00_PROJECT_FOUNDATION/PROJECT_CHARTER.md","00_PROJECT_FOUNDATION/PROJECT_ROADMAP.md","00_PROJECT_FOUNDATION/DATA_AVAILABILITY_REPORT.md","00_PROJECT_FOUNDATION/DATA_SOURCE_REGISTER.md","99_AUDIT/PROJECT_FILE_INVENTORY.txt"]:
    p=ROOT/rel
    if p.exists(): targets.append(p)
snips=[]
for p in sorted(set(targets)):
    try:
        s=p.read_text(encoding="utf-8",errors="replace")
        snips.append({"path":str(p.relative_to(ROOT)),"chars":len(s),"text":s[:9000]})
    except Exception as e: snips.append({"path":str(p.relative_to(ROOT)),"error":str(e)})
(INV/"CORE_DOCUMENT_EXTRACTS.json").write_text(json.dumps(snips,indent=2,ensure_ascii=False),encoding="utf-8")
# concise machine-readable phase inventory
with open(INV/"PHASE_REGISTER.csv","w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["phase","files","size_bytes","reports","manifests","spatial_or_media_assets","data_files","scripts"])
    for n,v in sorted(phase_stats.items()):
        w.writerow([n,v["files"],v["bytes"],len(v["reports"]),len(v["manifests"]),len(v["maps"]),len(v["data"]),len(v["scripts"])])
print(json.dumps({"status":"INVENTORY_COMPLETE","files":len(rows),"directories":len(dirs),"phases":sorted(phase_stats),"bytes":sum(x["size_bytes"] for x in rows),"extracts":len(snips)},ensure_ascii=False))
