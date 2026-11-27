from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"
SRC=ROOT/"PHASE_07_LANDCOVER_TERRAIN"/"03_HEX_ENVIRONMENT"/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
g=gpd.read_file(SRC)
assert len(g)==2289 and g.cell_id.nunique()==2289
g["has_any_gbif_record"]=g.record_count.gt(0)
g["landcover_stratum"]=g.worldcover_dominant_class_name.fillna("No land-cover data")
# Four equal-frequency elevation bands based on the valid hexagon mean elevations.
valid=g.elevation_mean_m.notna()
g["elevation_band"]="No elevation data"
g.loc[valid,"elevation_band"]=pd.qcut(g.loc[valid,"elevation_mean_m"].rank(method="first"),4,labels=["Q1 lowest","Q2 lower-middle","Q3 upper-middle","Q4 highest"]).astype(str)
g["environment_stratum"]=g.landcover_stratum+" | "+g.elevation_band
def summarise(frame,groupcol):
 rows=[]
 for key,d in frame.groupby(groupcol,dropna=False):
  area=float(d.cell_area_km2.sum()); covered=float(d.loc[d.has_any_gbif_record,"cell_area_km2"].sum())
  rec=int(d.record_count.sum()); area_share=area/float(frame.cell_area_km2.sum())*100
  rec_share=rec/float(frame.record_count.sum())*100 if frame.record_count.sum() else np.nan
  rows.append({groupcol:str(key),"hex_cells":len(d),"hex_cells_with_records":int(d.has_any_gbif_record.sum()),"hex_cells_without_records":int((~d.has_any_gbif_record).sum()),"total_area_km2":area,"area_with_any_record_km2":covered,"area_without_records_km2":area-covered,"area_coverage_pct":covered/area*100 if area else np.nan,"gbif_record_count":rec,"share_of_study_area_pct":area_share,"share_of_gbif_records_pct":rec_share,"raw_record_representation_ratio":rec_share/area_share if area_share>0 else np.nan})
 return pd.DataFrame(rows).sort_values("area_without_records_km2",ascending=False)
lc=summarise(g,"landcover_stratum")
el=summarise(g,"elevation_band")
joint=summarise(g,"environment_stratum")
out=PH/"01_ENVIRONMENTAL_STRATA"
lc.to_csv(out/"LANDCOVER_STRATUM_COVERAGE.csv",index=False)
el.to_csv(out/"ELEVATION_STRATUM_COVERAGE.csv",index=False)
joint.to_csv(out/"JOINT_LANDCOVER_ELEVATION_COVERAGE.csv",index=False)
g.drop(columns="geometry").to_csv(out/"HEX_ENVIRONMENTAL_REPRESENTATION_GAPS.csv",index=False)
gpkg=PH/"02_GAP_METRICS"/"SYRIA_ENVIRONMENTAL_REPRESENTATION_GAPS.gpkg"
g.to_file(gpkg,layer="environmental_representation_gaps",driver="GPKG")
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"hex_cells":len(g),"hex_cells_with_records":int(g.has_any_gbif_record.sum()),"hex_cells_without_records":int((~g.has_any_gbif_record).sum()),"total_area_km2":float(g.cell_area_km2.sum()),"area_with_any_record_km2":float(g.loc[g.has_any_gbif_record,"cell_area_km2"].sum()),"area_without_records_km2":float(g.loc[~g.has_any_gbif_record,"cell_area_km2"].sum()),"landcover_strata":lc.to_dict("records"),"elevation_strata":el.to_dict("records"),"joint_strata_count":len(joint),"joint_strata":joint.to_dict("records"),"method":"For each environmental stratum, calculate the fraction of hexagon area belonging to cells with at least one GBIF record. Elevation is divided into four equal-frequency bands based on hexagon mean elevation. Land-cover class uses the dominant ESA WorldCover 2021 class.","interpretation":"These are environmental representation and occurrence-record coverage descriptors. A hexagon with records is not necessarily adequately surveyed; a hexagon without records is not evidence of species absence. Raw record representation ratios are not effort-corrected.","record_total":int(g.record_count.sum())}
(PH/"04_REPORTS"/"PHASE10_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"hex_cells":len(g),"cells_with_records":int(g.has_any_gbif_record.sum()),"cells_without_records":int((~g.has_any_gbif_record).sum()),"total_area_km2":summary["total_area_km2"],"area_without_records_km2":summary["area_without_records_km2"],"landcover_strata":lc.to_dict("records"),"elevation_strata":el.to_dict("records"),"joint_strata":len(joint)},indent=2,ensure_ascii=False),flush=True)
