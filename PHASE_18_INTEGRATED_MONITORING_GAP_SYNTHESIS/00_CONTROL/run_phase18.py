from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np, json, hashlib, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

PROJECT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=PROJECT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"
CAND=PROJECT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"02_CANDIDATE_SITES"/"SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv"
MET=PROJECT/"PHASE_17_SITE_LEVEL_SATELLITE_HABITAT_INTERPRETATION"/"04_SITE_METRICS"/"SITE_LEVEL_SPECTRAL_SCREENING_METRICS.csv"
DIM=PROJECT/"PHASE_12_MONITORING_DESIGN_FRAMEWORK"/"01_DIMENSIONAL_METRICS"/"SYRIA_HEX_MONITORING_DIMENSIONS.csv"
GPKG=PROJECT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"02_CANDIDATE_SITES"/"SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
INPUTS=[CAND,MET,DIM,GPKG]
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
 return h.hexdigest()
baseline={str(p.relative_to(PROJECT)):sha(p) for p in INPUTS}
cand=pd.read_csv(CAND)
met=pd.read_csv(MET)
dim=pd.read_csv(DIM)
assert cand.candidate_id.is_unique and len(cand)==57
assert met.candidate_id.is_unique and len(met)==57
assert dim.cell_id.is_unique
assert set(cand.candidate_id)==set(met.candidate_id)
merged=cand.merge(met,on=["candidate_id","candidate_role"],how="left",validate="one_to_one",suffixes=("_phase13","_phase17"))
merged=merged.merge(dim.drop(columns=[c for c in dim.columns if c in merged.columns and c!="cell_id"]),on="cell_id",how="left",validate="many_to_one",suffixes=("","_phase12"))
assert merged.selected_scene_id.notna().all()
assert merged.cell_id.notna().all()
merged["spectral_validity_class"]=pd.cut(merged.valid_spectral_pixel_fraction_pct,[-0.001,50,80,95,100.001],labels=["LOW_<50","MODERATE_50_80","GOOD_80_95","HIGH_95_100"],include_lowest=True).astype(str)
merged["interpretation_guardrail"]="SCREENING_ONLY_NOT_HABITAT_SUITABILITY_OR_BIODIVERSITY"
merged["field_authorisation"]="NOT_APPROVED"
merged["permission_status"]="UNKNOWN"
merged["safety_status"]="UNKNOWN"
OUT.joinpath("01_INTEGRATED_TABLES").mkdir(exist_ok=True)
OUT.joinpath("02_SPATIAL_OUTPUTS").mkdir(exist_ok=True)
OUT.joinpath("03_DIAGNOSTIC_MAPS").mkdir(exist_ok=True)
OUT.joinpath("04_SUMMARIES").mkdir(exist_ok=True)
merged.to_csv(OUT/"01_INTEGRATED_TABLES"/"SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv",index=False)
# Candidate geometry join
gdf=gpd.read_file(GPKG)
idcol="candidate_id" if "candidate_id" in gdf.columns else None
if idcol is None: raise RuntimeError("candidate geometry lacks candidate_id")
sp=gdf.merge(merged,on="candidate_id",how="left",validate="one_to_one",suffixes=("_geometry",""))
if sp.selected_scene_id.isna().any(): raise RuntimeError("spatial join left unmatched candidates")
sp.to_file(OUT/"02_SPATIAL_OUTPUTS"/"SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg",layer="integrated_candidate_screening",driver="GPKG")
# Descriptive summaries only; no composite ranking
summary={
 "phase":18,"status":"INTEGRATED_SCREENING_COMPLETE_WITH_INTERPRETATION_AND_FIELD_LIMITATIONS",
 "candidate_count":int(len(merged)),"primary_count":int((merged.candidate_role=="PRIMARY").sum()),
 "reserve_count":int((merged.candidate_role=="RESERVE").sum()),
 "unique_cell_count":int(merged.cell_id.nunique()),
 "all_have_satellite_chip":bool(merged.status.eq("EXTRACTED").all()),
 "median_valid_spectral_pixel_fraction_pct":float(merged.valid_spectral_pixel_fraction_pct.median()),
 "min_valid_spectral_pixel_fraction_pct":float(merged.valid_spectral_pixel_fraction_pct.min()),
 "max_valid_spectral_pixel_fraction_pct":float(merged.valid_spectral_pixel_fraction_pct.max()),
 "median_ndvi_screening":float(merged.valid_ndvi_median.median()),
 "median_ndwi_screening":float(merged.valid_ndwi_median.median()),
 "environmental_no_record_candidates":int((merged.environmental_no_record_cell==1).sum()),
 "field_approved_count":0,"permission_status":"UNKNOWN","safety_status":"UNKNOWN",
 "composite_priority_score_created":False,"habitat_suitability_model_created":False,
 "input_hashes_before":baseline,
 "interpretation":"NDVI/NDWI are surface spectral screening indicators only; GBIF record gaps do not imply species absence; no ecological priority or field approval is assigned."
}
(OUT/"04_SUMMARIES"/"PHASE18_INTEGRATED_SUMMARY.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
# compact diagnostics: no rank map
fig,ax=plt.subplots(figsize=(10,8))
sp.plot(column="valid_spectral_pixel_fraction_pct",ax=ax,legend=True,cmap="viridis",vmin=0,vmax=100,markersize=30,edgecolor="black",linewidth=.25)
ax.set_title("Sentinel-2 local valid-pixel fraction — candidate screening only")
ax.set_axis_off();fig.tight_layout();fig.savefig(OUT/"03_DIAGNOSTIC_MAPS"/"PHASE18_SPECTRAL_VALID_PIXEL_COVERAGE.png",dpi=220,bbox_inches="tight");plt.close(fig)
fig,ax=plt.subplots(figsize=(10,8))
sp.plot(column="valid_ndvi_median",ax=ax,legend=True,cmap="YlGn",markersize=30,edgecolor="black",linewidth=.25)
ax.set_title("Median NDVI — surface greenness screening, not habitat quality")
ax.set_axis_off();fig.tight_layout();fig.savefig(OUT/"03_DIAGNOSTIC_MAPS"/"PHASE18_NDVI_SCREENING.png",dpi=220,bbox_inches="tight");plt.close(fig)
fig,ax=plt.subplots(figsize=(10,8))
sp.plot(column="environmental_no_record_cell",ax=ax,legend=True,categorical=True,markersize=30,edgecolor="black",linewidth=.25)
ax.set_title("Prior GBIF record-footprint gap flag — not species absence")
ax.set_axis_off();fig.tight_layout();fig.savefig(OUT/"03_DIAGNOSTIC_MAPS"/"PHASE18_GBIF_GAP_FLAG.png",dpi=220,bbox_inches="tight");plt.close(fig)
after={str(p.relative_to(PROJECT)):sha(p) for p in INPUTS}
if baseline!=after: raise RuntimeError("An upstream input changed during Phase 18")
(OUT/"00_CONTROL"/"PHASE18_INPUT_INTEGRITY.json").write_text(json.dumps({"inputs_unchanged":True,"sha256":after},indent=2),encoding="utf-8")
print(json.dumps(summary,indent=2))
