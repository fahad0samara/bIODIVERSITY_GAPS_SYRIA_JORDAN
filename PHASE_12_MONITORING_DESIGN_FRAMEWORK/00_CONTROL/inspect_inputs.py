from pathlib import Path
import csv, json
r=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phases=["PHASE_09_SOURCE_AND_SPATIAL_EFFECTS","PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS","PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE","PHASE_06_ACCESSIBILITY_ENVIRONMENT","PHASE_07_LANDCOVER_TERRAIN","PHASE_03_GBIF_SYRIA_PROFILE"]
for p in phases:
 d=r/p
 print("\\n###",p,"exists",d.exists())
 if d.exists():
  for f in d.rglob("*"):
   if f.is_file() and (f.suffix.lower() in [".csv",".json",".gpkg"] or f.name.endswith("_REPORT.md")):
    print(f.relative_to(r),f.stat().st_size)
    if f.suffix.lower()==".csv":
     try:
      with f.open(encoding="utf-8-sig",newline="") as h: print("  CSV_COLUMNS",next(csv.reader(h)))
     except Exception as e: print("  CSV_READ_ERROR",e)
