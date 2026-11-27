from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"
q=json.loads((PH/"01_RECORD_QUALITY"/"COUNTRY_RECORD_QUALITY_SUMMARY.json").read_text(encoding="utf-8"))
d=pd.read_csv(PH/"03_HEX_DIAGNOSTICS"/"HEX_RECORD_QUALITY_TEMPORAL_METRICS.csv")
assert q["total_records"]==78047
assert q["coordinate_uncertainty_missing"]==65879
assert q["event_year_missing"]==22108
assert q["sampling_protocol_missing"]==77058
assert len(d)==2289 and d.cell_id.nunique()==2289
assert int(d.record_count.sum())==78047
assert int(d.year_missing.sum())==22108
assert int(d.uncertainty_missing.sum())==65879
assert int(d.protocol_missing.sum())==77058
assert abs(int(d.year_pre_2000.sum()+d.year_2000_2014.sum()+d.year_2015_2020.sum()+d.year_2021_2026.sum()+d.year_missing.sum())-78047)==0
maps=["SYRIA_COORDINATE_UNCERTAINTY_METADATA_COMPLETENESS.png","SYRIA_EVENT_YEAR_METADATA_COMPLETENESS.png","SYRIA_RECENT_GBIF_RECORD_SHARE.png"]
assert all((PH/"03_HEX_DIAGNOSTICS"/m).exists() for m in maps)
prior=["PHASE_02_GBIF_SYRIA_VALIDATION","PHASE_03_SYRIA_RECORD_PROFILE","PHASE_05_SOURCE_BIAS_STRATIFICATION","PHASE_06_ACCESSIBILITY_ENVIRONMENT","PHASE_07_LANDCOVER_TERRAIN","PHASE_08_SPATIAL_BIAS_MODELLING","PHASE_09_SOURCE_AND_SPATIAL_EFFECTS","PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"]
checks=[]
for name in prior:
 f=ROOT/name/"00_CONTROL"/f"PHASE_{name.split('_')[1]}_SHA256_MANIFEST.json"
 if not f.exists():
  checks.append({"phase":name,"manifest_missing":True,"issues":["manifest missing"]}); continue
 m=json.loads(f.read_text(encoding="utf-8")); bad=[]
 for item in m["files"]:
  z=ROOT/item["path"]
  if not z.exists() or hashlib.sha256(z.read_bytes()).hexdigest()!=item["sha256"]: bad.append(item["path"])
 checks.append({"phase":name,"manifest_files":len(m["files"]),"issues":bad})
result={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"record_total":q["total_records"],"hexagons":len(d),"hex_record_total":int(d.record_count.sum()),"uncertainty_missing":int(d.uncertainty_missing.sum()),"event_year_missing":int(d.year_missing.sum()),"protocol_missing":int(d.protocol_missing.sum()),"maps_verified":maps,"prior_phase_integrity":checks,"prior_phases_intact":all(not x["issues"] for x in checks),"overall":"PASS" if len(d)==2289 and int(d.record_count.sum())==78047 and int(d.year_missing.sum())==22108 and int(d.uncertainty_missing.sum())==65879 and all(not x["issues"] for x in checks) else "FAIL"}
(PH/"00_CONTROL"/"PHASE_11_QA_VERIFICATION.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=True))
