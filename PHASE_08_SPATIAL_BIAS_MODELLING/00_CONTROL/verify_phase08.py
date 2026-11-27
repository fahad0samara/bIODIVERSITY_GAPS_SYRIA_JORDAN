from pathlib import Path
import geopandas as gpd,pandas as pd,json,hashlib,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_08_SPATIAL_BIAS_MODELLING"
pred=pd.read_csv(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_OOF_PREDICTIONS.csv")
metrics=pd.read_csv(PH/"02_SPATIAL_CV"/"SPATIAL_BLOCKED_MODEL_METRICS.csv")
gpkg=gpd.read_file(PH/"03_RESIDUAL_DIAGNOSTICS"/"SPATIAL_BIAS_OOF_RESIDUALS.gpkg")
assert len(metrics)==4
assert len(pred)==2289*4
assert pred.predicted_oof.notna().all()
assert pred.spatial_fold.between(1,5).all()
assert len(gpkg)==2289 and gpkg.cell_id.nunique()==2289
# Confirm Phase 07 full-country manifest still matches exactly.
m=json.loads((ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"00_CONTROL"/"PHASE_07_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
issues=[]
for item in m["files"]:
 p=ROOT/item["path"]
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=item["sha256"]: issues.append(item["path"])
result={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"model_targets":metrics.target.tolist(),"oof_prediction_rows":len(pred),"hex_cells":len(gpkg),"folds":sorted(pred.spatial_fold.unique().tolist()),"all_predictions_finite":bool(pred.predicted_oof.notna().all()),"phase07_manifest_files":m["files_count"],"phase07_integrity_issues":issues,"overall":"PASS" if len(pred)==9156 and len(gpkg)==2289 and not issues else "FAIL"}
(PH/"00_CONTROL"/"PHASE_08_QA_VERIFICATION.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=False))
