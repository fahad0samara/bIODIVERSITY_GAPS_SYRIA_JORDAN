from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,datetime,geopandas as gpd
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"
g=gpd.read_file(PH/"02_GAP_METRICS"/"SYRIA_ENVIRONMENTAL_REPRESENTATION_GAPS.gpkg")
lc=pd.read_csv(PH/"01_ENVIRONMENTAL_STRATA"/"LANDCOVER_STRATUM_COVERAGE.csv")
el=pd.read_csv(PH/"01_ENVIRONMENTAL_STRATA"/"ELEVATION_STRATUM_COVERAGE.csv")
joint=pd.read_csv(PH/"01_ENVIRONMENTAL_STRATA"/"JOINT_LANDCOVER_ELEVATION_COVERAGE.csv")
assert len(g)==2289 and g.cell_id.nunique()==2289
assert int(g.record_count.sum())==78047
assert int(g.has_any_gbif_record.sum())==1237
assert int((~g.has_any_gbif_record).sum())==1052
assert abs(float(g.cell_area_km2.sum())-185939.59979436896)<0.01
assert abs(float(g.loc[~g.has_any_gbif_record,"cell_area_km2"].sum())-83645.54247213743)<0.01
assert abs(lc.total_area_km2.sum()-g.cell_area_km2.sum())<0.01
assert abs(el.total_area_km2.sum()-g.cell_area_km2.sum())<0.01
prior=["PHASE_02_GBIF_SYRIA_VALIDATION","PHASE_03_SYRIA_RECORD_PROFILE","PHASE_05_SOURCE_BIAS_STRATIFICATION","PHASE_06_ACCESSIBILITY_ENVIRONMENT","PHASE_07_LANDCOVER_TERRAIN","PHASE_08_SPATIAL_BIAS_MODELLING","PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"]
checks=[]
for name in prior:
 f=ROOT/name/"00_CONTROL"/f"PHASE_{name.split('_')[1]}_SHA256_MANIFEST.json"
 d=json.loads(f.read_text(encoding="utf-8")); bad=[]
 for item in d["files"]:
  q=ROOT/item["path"]
  if not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest()!=item["sha256"]: bad.append(item["path"])
 checks.append({"phase":name,"files":len(d["files"]),"issues":bad})
result={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(g),"record_total":int(g.record_count.sum()),"cells_with_records":int(g.has_any_gbif_record.sum()),"cells_without_records":int((~g.has_any_gbif_record).sum()),"area_total_km2":float(g.cell_area_km2.sum()),"area_without_records_km2":float(g.loc[~g.has_any_gbif_record,"cell_area_km2"].sum()),"landcover_strata":len(lc),"elevation_strata":len(el),"joint_strata":len(joint),"prior_phase_integrity":checks,"prior_phases_intact":all(not x["issues"] for x in checks),"overall":"PASS" if len(g)==2289 and int(g.record_count.sum())==78047 and len(lc)>=6 and len(el)==5 and all(not x["issues"] for x in checks) else "FAIL"}
(PH/"00_CONTROL"/"PHASE_10_QA_VERIFICATION.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=False))
