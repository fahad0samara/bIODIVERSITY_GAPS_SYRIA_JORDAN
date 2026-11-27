from pathlib import Path
import pandas as pd,numpy as np,json,hashlib,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"
src=pd.read_csv(PH/"01_SOURCE_COMPOSITION"/"HEX_TOP4_DATASET_COMPOSITION.csv")
metrics=pd.read_csv(PH/"03_SENSITIVITY"/"PHASE09_MODEL_SENSITIVITY_METRICS.csv")
pred=pd.read_csv(PH/"03_SENSITIVITY"/"PHASE09_OOF_PREDICTIONS.csv")
assert len(src)==2289 and src.cell_id.nunique()==2289
assert int(src.top4_source_records.sum())==41591
assert int(src.record_count.sum())==78047
assert len(metrics)==15
assert len(pred)==25179
assert pred.predicted_oof.notna().all()
# Verify untouched prior phase manifests (all file hashes must match).
prior=["PHASE_02_GBIF_SYRIA_VALIDATION","PHASE_03_SYRIA_RECORD_PROFILE","PHASE_05_SOURCE_BIAS_STRATIFICATION","PHASE_06_ACCESSIBILITY_ENVIRONMENT","PHASE_07_LANDCOVER_TERRAIN","PHASE_08_SPATIAL_BIAS_MODELLING"]
checks=[]
for name in prior:
 f=ROOT/name/"00_CONTROL"/f"PHASE_{name.split('_')[1]}_SHA256_MANIFEST.json"
 d=json.loads(f.read_text(encoding="utf-8"))
 bad=[]
 for item in d["files"]:
  q=ROOT/item["path"]
  if not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest()!=item["sha256"]: bad.append(item["path"])
 checks.append({"phase":name,"manifest_files":len(d["files"]),"issues":len(bad),"issue_paths":bad})
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(src),"unique_cell_ids":int(src.cell_id.nunique()),"record_count_sum":int(src.record_count.sum()),"top4_source_records":int(src.top4_source_records.sum()),"top4_source_share_pct":round(float(src.top4_source_records.sum()/src.record_count.sum()*100),4),"sensitivity_metric_rows":len(metrics),"oof_prediction_rows":len(pred),"all_oof_predictions_finite":bool(pred.predicted_oof.notna().all()),"prior_phase_integrity":checks,"prior_phases_intact":all(x["issues"]==0 for x in checks),"overall":"PASS" if len(src)==2289 and src.cell_id.nunique()==2289 and int(src.top4_source_records.sum())==41591 and len(metrics)==15 and len(pred)==25179 and pred.predicted_oof.notna().all() and all(x["issues"]==0 for x in checks) else "FAIL"}
(PH/"00_CONTROL"/"PHASE_09_QA_VERIFICATION.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
