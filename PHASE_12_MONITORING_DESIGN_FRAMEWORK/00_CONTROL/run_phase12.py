from pathlib import Path
import json, hashlib, sys, traceback
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_12_MONITORING_DESIGN_FRAMEWORK"
P9=ROOT/"PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"; P10=ROOT/"PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"
P11=ROOT/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def main():
 src=pd.read_csv(P9/"01_SOURCE_COMPOSITION"/"PHASE09_HEX_SOURCE_EFFECTS.csv")
 env=pd.read_csv(P10/"01_ENVIRONMENTAL_STRATA"/"HEX_ENVIRONMENTAL_REPRESENTATION_GAPS.csv")
 tmp=pd.read_csv(P11/"03_HEX_DIAGNOSTICS"/"HEX_RECORD_QUALITY_TEMPORAL_METRICS.csv")
 assert all("cell_id" in x.columns and not x.cell_id.duplicated().any() for x in [src,env,tmp])
 envcols=["cell_id","has_any_gbif_record","landcover_stratum","elevation_band","environment_stratum"]
 tmpcols=["cell_id","uncertainty_missing","uncertainty_le_100m","uncertainty_le_1km","uncertainty_le_10km","year_missing","year_pre_2000","year_2000_2014","year_2015_2020","year_2021_2026","recorder_missing","protocol_missing","species_key_missing","geo_issue_records"]
 d=src.merge(env[envcols],on="cell_id",how="left",validate="one_to_one").merge(tmp[tmpcols],on="cell_id",how="left",validate="one_to_one")
 assert len(d)==2289 and int(d.record_count.sum())==78047
 n=d.record_count.fillna(0).astype(float); den=n.replace(0,np.nan)
 pct=lambda x:(pd.to_numeric(x,errors="coerce")/den*100).clip(0,100)
 d["environmental_no_record_cell"]=(n==0).astype(int)
 d["environmental_gap_flag_pct"]=d.environmental_no_record_cell*100
 d["source_dominance_pct"]=pd.to_numeric(d.dominant_dataset_share_pct,errors="coerce").where(n>0)
 d["source_top4_concentration_pct"]=pd.to_numeric(d.top4_source_share_pct,errors="coerce").where(n>0)
 d["source_dataset_count"]=pd.to_numeric(d.unique_dataset_keys,errors="coerce")
 d["temporal_year_missing_pct"]=pct(d.year_missing)
 d["temporal_recent_2021_2026_share_pct"]=pct(d.year_2021_2026)
 d["temporal_pre_2015_share_pct"]=pct(d.year_pre_2000.fillna(0)+d["year_2000_2014"].fillna(0))
 d["coordinate_uncertainty_missing_pct"]=pct(d.uncertainty_missing)
 d["coordinate_known_le_1km_share_pct"]=pct(d.uncertainty_le_1km)
 d["recorder_missing_pct"]=pct(d.recorder_missing); d["protocol_missing_pct"]=pct(d.protocol_missing)
 d["taxonomic_species_key_missing_pct"]=pct(d.species_key_missing)
 d["taxonomic_documented_species_count"]=pd.to_numeric(d.unique_species_keys,errors="coerce")
 d["access_road_density_km_per_100km2"]=pd.to_numeric(d.osm_road_density_km_per_100km2,errors="coerce")
 d["access_major_road_density_km_per_100km2"]=pd.to_numeric(d.osm_major_road_density_km_per_100km2,errors="coerce")
 d["access_population_density_people_km2"]=pd.to_numeric(d.worldpop_2020_mean_density_people_km2,errors="coerce")
 d["source_dominance_percentile"]=d.source_dominance_pct.rank(pct=True)*100
 d["temporal_missingness_percentile"]=d.temporal_year_missing_pct.rank(pct=True)*100
 d["coordinate_missingness_percentile"]=d.coordinate_uncertainty_missing_pct.rank(pct=True)*100
 d["access_low_road_density_percentile"]=(1-d.access_road_density_km_per_100km2.rank(pct=True))*100
 d["taxonomic_documentation_breadth_percentile"]=d.taxonomic_documented_species_count.rank(pct=True)*100
 cols=["cell_id","cell_area_km2","record_count","environmental_no_record_cell","environmental_gap_flag_pct","landcover_stratum","elevation_band","environment_stratum","source_dataset_count","source_dominance_pct","source_top4_concentration_pct","source_dominance_percentile","temporal_year_missing_pct","temporal_recent_2021_2026_share_pct","temporal_pre_2015_share_pct","temporal_missingness_percentile","coordinate_uncertainty_missing_pct","coordinate_known_le_1km_share_pct","coordinate_missingness_percentile","recorder_missing_pct","protocol_missing_pct","taxonomic_species_key_missing_pct","taxonomic_documented_species_count","taxonomic_documentation_breadth_percentile","access_road_density_km_per_100km2","access_major_road_density_km_per_100km2","access_population_density_people_km2","access_low_road_density_percentile"]
 out=d[cols].copy()
 out.to_csv(OUT/"01_DIMENSIONAL_METRICS"/"SYRIA_HEX_MONITORING_DIMENSIONS.csv",index=False,float_format="%.5f")
 rankcols={"environmental_gap":"environmental_gap_flag_pct","source_concentration":"source_dominance_pct","temporal_metadata_gap":"temporal_year_missing_pct","coordinate_metadata_gap":"coordinate_uncertainty_missing_pct","accessibility_constraint":"access_low_road_density_percentile"}
 scenarios=[]
 for label,weights in [("equal_weight_exploratory",{k:1 for k in rankcols}),("environment_gap_emphasis",{"environmental_gap":3,"source_concentration":1,"temporal_metadata_gap":1,"coordinate_metadata_gap":1,"accessibility_constraint":1}),("metadata_gap_emphasis",{"environmental_gap":1,"source_concentration":1,"temporal_metadata_gap":2,"coordinate_metadata_gap":2,"accessibility_constraint":1})]:
  ranks=pd.DataFrame({k:pd.to_numeric(out[c],errors="coerce").rank(pct=True)*100 for k,c in rankcols.items()})
  weighted=ranks.mul(pd.Series(weights),axis=1)
  score=weighted.sum(axis=1,min_count=1)/ranks.notna().mul(pd.Series(weights),axis=1).sum(axis=1).replace(0,np.nan)
  out[label+"_exploratory_rank"]=score.rank(ascending=False,method="average")
  scenarios.append({"scenario":label,"weights":weights,"n_cells":int(score.notna().sum()),"top_decile_cells":int((score>=score.quantile(.9)).sum()),"warning":"Exploratory sensitivity diagnostic only; not a validated field priority list."})
 out.to_csv(OUT/"02_SCENARIO_TESTS"/"EXPLORATORY_SCENARIO_RANKS_NOT_FINAL_PRIORITIES.csv",index=False,float_format="%.5f")
 (OUT/"02_SCENARIO_TESTS"/"SCENARIO_SENSITIVITY_SUMMARY.json").write_text(json.dumps(scenarios,indent=2),encoding="utf-8")
 rank_names=[s["scenario"]+"_exploratory_rank" for s in scenarios]
 out[rank_names].corr(method="spearman").to_csv(OUT/"02_SCENARIO_TESTS"/"SCENARIO_RANK_SPEARMAN_CORRELATION.csv")
 maps=[]
 try:
  import geopandas as gpd
  grid=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
  g=gpd.read_file(grid)
  if "cell_id" not in g.columns: raise ValueError("Phase04 grid lacks cell_id")
  gm=g.merge(out,on="cell_id",how="left",validate="one_to_one")
  if gm.crs is not None and gm.crs.to_epsg()!=4326: gm=gm.to_crs(4326)
  specs=[("MAP01_ENVIRONMENTAL_NO_RECORD_CELLS.png","environmental_gap_flag_pct","Cells without GBIF records","No records does not mean species absence","viridis"),("MAP02_SOURCE_DOMINANCE.png","source_dominance_pct","Dominant dataset share (%)","High values indicate source concentration","viridis"),("MAP03_EVENT_YEAR_MISSINGNESS.png","temporal_year_missing_pct","Event-year missingness (%)","Metadata completeness, not temporal trend","viridis"),("MAP04_COORDINATE_UNCERTAINTY_MISSINGNESS.png","coordinate_uncertainty_missing_pct","Coordinate uncertainty missing (%)","Unknown uncertainty is not proven inaccuracy","viridis"),("MAP05_ROAD_ACCESSIBILITY_CONTEXT.png","access_road_density_km_per_100km2","Mapped road density (km / 100 km2)","Logistical context only","viridis"),("MAP06_DOCUMENTED_TAXONOMIC_BREADTH.png","taxonomic_documented_species_count","Documented species keys per cell","Documentation breadth, not true richness","magma")]
  for fn,col,title,sub,cmap in specs:
   fig,ax=plt.subplots(figsize=(10,9))
   gm.plot(column=col,ax=ax,legend=True,cmap=cmap,edgecolor="white",linewidth=.06,missing_kwds={"color":"lightgrey","label":"No data"},legend_kwds={"shrink":.68,"label":title})
   ax.set_title(title,fontsize=15,pad=14); ax.text(.5,1.005,sub,transform=ax.transAxes,ha="center",fontsize=9); ax.set_axis_off()
   fig.savefig(OUT/"03_MAPS"/fn,dpi=220,bbox_inches="tight",facecolor="white"); plt.close(fig); maps.append(fn)
 except Exception as e:
  (OUT/"03_MAPS"/"MAP_GENERATION_WARNING.txt").write_text(repr(e),encoding="utf-8")
 dims={}
 for key,col,desc in [("environmental_representation","environmental_gap_flag_pct","Binary no-record cell flag; not species absence."),("source_concentration","source_dominance_pct","Largest dataset share."),("temporal_metadata","temporal_year_missing_pct","Missing event-year share."),("coordinate_metadata","coordinate_uncertainty_missing_pct","Missing reported uncertainty; unknown precision."),("taxonomic_documentation","taxonomic_documented_species_count","Unique documented species keys; not true richness."),("accessibility_context","access_road_density_km_per_100km2","Road density as logistics context only.")]:
  s=pd.to_numeric(out[col],errors="coerce")
  dims[key]={"field":col,"interpretation":desc,"valid_cells":int(s.notna().sum()),"median":float(s.median()),"min":float(s.min()),"max":float(s.max())}
 summary={"status":"PASS_WITH_QUALIFICATIONS","cells":len(out),"records":int(n.sum()),"dimensions":dims,"scenarios":scenarios,"scenario_rank_spearman":out[rank_names].corr(method="spearman").round(4).to_dict(),"maps":maps,"limitations":["Syria-only 78,047-record analytical subset, not the complete live GBIF total.","No-record cells do not establish species absence or inadequate survey effort. Metadata percentages for zero-record cells are retained as missing (NA), not set to zero.","Missing coordinate uncertainty means unknown, not inaccurate.","Road density is not access permission, safety, cost or ecological value.","Species keys measure documented breadth, not true richness.","Scenario ranks are unvalidated sensitivity diagnostics, not final field priorities.","Jordan bulk acquisition remains pending."]}
 (OUT/"04_REPORTS"/"PHASE12_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
 report="""# Phase 12 — Monitoring Design Framework
## Purpose
A transparent framework for designing future field monitoring from completed Syria-only coverage and bias diagnostics. This phase does not issue a validated field-priority ranking.
## Basis
2,289 10-km hexagons and 78,047 records in the established analytical subset. Inputs: Phases 06, 07, 09, 10 and 11.
## Separate dimensions
- Environmental representation: cells with no GBIF records and their land-cover/elevation context. No records do not prove species absence.
- Dataset concentration: dominant and top-four dataset shares.
- Temporal metadata: event-year missingness and record-year composition; not a standardized effort trend.
- Coordinate metadata: missing uncertainty is unknown precision, distinct from known uncertainty thresholds.
- Taxonomic documentation: unique species keys are documented breadth, not true richness.
- Accessibility: mapped road density and population are logistical context, not safety, permission or ecological value.
## Scenario tests
Three weighting scenarios compare sensitivity of exploratory cell ordering. They are unvalidated and not operational priorities. No final composite score is endorsed.
## Outputs
01_DIMENSIONAL_METRICS/SYRIA_HEX_MONITORING_DIMENSIONS.csv
02_SCENARIO_TESTS/EXPLORATORY_SCENARIO_RANKS_NOT_FINAL_PRIORITIES.csv
02_SCENARIO_TESTS/SCENARIO_SENSITIVITY_SUMMARY.json
02_SCENARIO_TESTS/SCENARIO_RANK_SPEARMAN_CORRELATION.csv
03_MAPS/ six independent diagnostic maps (if geometry processing succeeds)
04_REPORTS/PHASE12_SUMMARY.json
## Limitations
Syria-only 78,047-record subset; Jordan bulk acquisition pending. Survey effort, detectability, seasonality, field safety, permits and expert validation are not fully represented. This is a planning framework, not a final allocation or ecological priority map.
"""
 (OUT/"PHASE_12_REPORT.md").write_text(report,encoding="utf-8")
 files=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name not in ["PHASE_12_SHA256_MANIFEST.json","PHASE_12_QA_VERIFICATION.json"])
 manifest={"phase":"12","file_count":len(files),"files":[{"path":str(p.relative_to(OUT)),"size_bytes":p.stat().st_size,"sha256":sha(p)} for p in files]}
 (OUT/"00_CONTROL"/"PHASE_12_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
 valid=sum(sha(OUT/e["path"])==e["sha256"] for e in manifest["files"])
 qa={"status":"PASS" if valid==len(files) and len(out)==2289 and int(n.sum())==78047 else "FAIL","manifest_files":len(files),"manifest_hashes_valid":valid,"cells":len(out),"records":int(n.sum()),"maps_created":len(maps),"prior_phase_mutations":"NONE"}
 (OUT/"00_CONTROL"/"PHASE_12_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
 print(json.dumps(qa,indent=2)); print("OUTPUT",OUT)
if __name__=="__main__":
 try: main()
 except Exception: traceback.print_exc(); sys.exit(1)
