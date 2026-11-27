from pathlib import Path
import geopandas as gpd,pandas as pd,hashlib,json,datetime,rasterio,zipfile
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"
g=gpd.read_file(PH/"03_HEX_COVARIATES"/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg")
assert len(g)==2289 and g.cell_id.nunique()==2289
assert int(g.record_count.sum())==78047
assert (g.osm_road_length_km>=0).all()
assert (g.worldpop_2020_valid_pixels>=0).all()
z=zipfile.ZipFile(PH/"01_ACQUISITION"/"syria-latest-free.gpkg.zip")
assert z.testzip() is None
with rasterio.open(PH/"01_ACQUISITION"/"syr_pd_2020_1km.tif") as r:
 assert r.crs.to_epsg()==4326 and r.count==1
# Check original Phase 01 baseline without modifying any original.
base=ROOT/"PHASE_01_ACQUISITION"/"00_CONTROL"/"PRE_PHASE_01_SHA256_BASELINE.json"
d=json.loads(base.read_text(encoding="utf-8"))
bad=[]; missing=[]
for k,v in d["files"].items():
 q=ROOT/k
 if not q.exists(): missing.append(k)
 elif hashlib.sha256(q.read_bytes()).hexdigest()!=v: bad.append(k)
result={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"grid_rows":len(g),"unique_cell_ids":int(g.cell_id.nunique()),"gbif_record_sum":int(g.record_count.sum()),"road_density_cells_nonzero":int((g.osm_road_density_km_per_100km2>0).sum()),"worldpop_valid_cells":int((g.worldpop_2020_valid_pixels>0).sum()),"osm_zip_integrity":"PASS","worldpop_crs":"EPSG:4326","phase01_baseline_files":len(d["files"]),"phase01_baseline_modified":len(bad),"phase01_baseline_missing":len(missing),"modified_files":bad,"missing_files":missing,"overall":"PASS" if not bad and not missing else "FAIL"}
(PH/"00_CONTROL"/"PHASE_06_QA_VERIFICATION.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=False))
