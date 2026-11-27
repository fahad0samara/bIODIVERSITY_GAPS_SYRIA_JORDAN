from pathlib import Path
import geopandas as gpd,rasterio,numpy as np,json,hashlib,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"
g=gpd.read_file(PH/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg")
assert len(g)==2289 and g.cell_id.nunique()==2289
assert int(g.record_count.sum())==78047
wc_cols=[f"wc_{c}_pct" for c in [10,20,30,40,50,60,70,80,90,95,100]]
sums=g[wc_cols].sum(axis=1,min_count=1)
wc_ok=int(np.isclose(sums.dropna(),100,atol=0.05).sum())
with rasterio.open(PH/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_WORLDCOVER_2021_100M_EQUALAREA.tif") as w:
 wc_meta={"shape":[w.height,w.width],"crs":str(w.crs),"nodata":w.nodata,"dtype":w.dtypes[0]}
with rasterio.open(PH/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_COPERNICUS_DEM_GLO30_100M_EQUALAREA.tif") as d:
 dem_meta={"shape":[d.height,d.width],"crs":str(d.crs),"nodata":d.nodata,"dtype":d.dtypes[0]}
base=json.loads((ROOT/"PHASE_01_ACQUISITION"/"00_CONTROL"/"PRE_PHASE_01_SHA256_BASELINE.json").read_text(encoding="utf-8"))
bads=[]; miss=[]
for k,v in base["files"].items():
 q=ROOT/k
 if not q.exists(): miss.append(k)
 elif hashlib.sha256(q.read_bytes()).hexdigest()!=v: bads.append(k)
phase06=json.loads((ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"/"00_CONTROL"/"PHASE_06_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
p6bad=[]
for item in phase06["files"]:
 q=ROOT/item["path"]
 if not q.exists() or hashlib.sha256(q.read_bytes()).hexdigest()!=item["sha256"]: p6bad.append(item["path"])
result={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(g),"unique_cell_ids":int(g.cell_id.nunique()),"record_sum":int(g.record_count.sum()),"worldcover_rows_with_class_data":int(g.worldcover_valid_100m_pixels.gt(0).sum()),"worldcover_class_share_rows_sum_to_100":wc_ok,"dem_rows_with_data":int(g.dem_valid_100m_pixels.gt(0).sum()),"dem_rows_without_data":int(g.dem_valid_100m_pixels.eq(0).sum()),"worldcover_raster":wc_meta,"dem_raster":dem_meta,"phase01_baseline_files":len(base["files"]),"phase01_modified":len(bads),"phase01_missing":len(miss),"phase06_manifest_files":phase06["files_count"],"phase06_modified_or_missing":len(p6bad),"phase06_issues":p6bad,"overall":"PASS" if len(g)==2289 and g.cell_id.nunique()==2289 and int(g.record_count.sum())==78047 and wc_ok==2288 and not bads and not miss and not p6bad else "FAIL"}
(PH/"00_CONTROL"/"PHASE_07_QA_VERIFICATION.json").write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(result,indent=2,ensure_ascii=False))
