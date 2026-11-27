from pathlib import Path
import json,csv,hashlib,datetime
import geopandas as gpd,pandas as pd,numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_75_SYRIA_JORDAN_COMPARATIVE_COVERAGE_SYNTHESIS"
S=json.loads((R/"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS"/"03_REPORTS"/"SYRIA_FINAL_EVIDENCE_SUMMARY.json").read_text(encoding="utf-8"))
J73=json.loads((R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"04_REPORTS"/"PHASE_73_SUMMARY.json").read_text(encoding="utf-8"))
J74=json.loads((R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS"/"04_REPORTS"/"PHASE_74_SUMMARY.json").read_text(encoding="utf-8"))
sy=S["syria"]; jo=J74["profile"]
jcells=J73["grid_cells"]; jwith=J73["cells_with_records"]; jwithout=J73["cells_without_records"]
smetrics=[
("In-country coordinate records",sy["in_country_analytical_records"],"Records inside Natural Earth country polygon"),
("Grid cells",sy["grid_cells"],"10-km across-flats hexagons; EPSG:6933"),
("Cells with records",sy["cells_with_records"],"At least one GBIF record"),
("Cells without records",sy["cells_without_records"],"Observation gap only; not confirmed absence"),
("Cell coverage percent",sy["cells_with_records_pct"],"Share of grid cells with >=1 record"),
("Area in cells with records km2",sy["area_with_records_km2"],"Cell area, not surveyed area"),
("Top-4 dataset share percent",sy["top4_dataset_share_pct"],"Source concentration"),
("Top-10 dataset share percent",sy["top10_dataset_share_pct"],"Source concentration"),
("Coordinate uncertainty missing percent",sy["coordinate_uncertainty_missing_pct"],"Unknown positional precision"),
("Event year missing percent",sy["event_year_missing_pct"],"Temporal metadata completeness"),
("Recorder missing percent",sy["recorder_missing_pct"],"Recorder metadata completeness"),
("Sampling protocol missing percent",sy["sampling_protocol_missing_pct"],"Effort metadata completeness")]
jmetrics=[
("In-country coordinate records",J73["inside_jordan_polygon"],"Records inside Natural Earth country polygon"),
("Grid cells",jcells,"10-km across-flats hexagons; EPSG:6933"),
("Cells with records",jwith,"At least one GBIF record"),
("Cells without records",jwithout,"Observation gap only; not confirmed absence"),
("Cell coverage percent",round(100*jwith/jcells,3) if jcells else None,"Share of grid cells with >=1 record"),
("Area in cells with records km2",J73["area_cells_with_records_km2"],"Cell area, not surveyed area"),
("Top-4 dataset share percent",jo["top4_dataset_share_pct"],"Source concentration"),
("Top-10 dataset share percent",jo["top10_dataset_share_pct"],"Source concentration"),
("Coordinate uncertainty missing percent",jo["coordinate_uncertainty_missing_pct"],"Unknown positional precision"),
("Event year missing percent",jo["missing_year_pct"],"Temporal metadata completeness"),
("Recorder missing percent",round(100*jo["missing_recordedBy"]/jo["records"],3),"Recorder metadata completeness"),
("Sampling protocol missing percent",round(100*jo["missing_samplingProtocol"]/jo["records"],3),"Effort metadata completeness")]
rows=[]
for (name,sv,interp),(n2,jv,interp2) in zip(smetrics,jmetrics):
 rows.append({"metric":name,"Syria":sv,"Jordan":jv,"interpretation":interp})
with (P/"01_COMPARATIVE_TABLES"/"SYRIA_JORDAN_COMPARATIVE_METRICS.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=["metric","Syria","Jordan","interpretation"]);w.writeheader();w.writerows(rows)
# Combine canonical 10-km grids; no source geometry edited
sg=gpd.read_file(R/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg",layer="syria_gbif_10km_hex_coverage")
jg=gpd.read_file(R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg",layer="jordan_gbif_10km_hex_coverage")
sg["country"]="Syria";jg["country"]="Jordan"
sg=sg.to_crs("EPSG:6933");jg=jg.to_crs("EPSG:6933")
both=gpd.GeoDataFrame(pd.concat([sg,jg],ignore_index=True),geometry="geometry",crs="EPSG:6933")
gpkg=P/"02_REGIONAL_SPATIAL_DATA"/"SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg"
both.to_file(gpkg,layer="regional_10km_gbif_coverage",driver="GPKG")
# Regional coverage map
fig,ax=plt.subplots(figsize=(12,10))
plot=both.copy();plot["records_plot"]=plot["record_count"].replace(0,np.nan)
plot.plot(column="records_plot",ax=ax,legend=True,norm=LogNorm(vmin=1,vmax=max(2,int(plot.record_count.max()))),edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"0 records"},legend_kwds={"label":"GBIF records per 10-km hexagon (log scale)","shrink":.7})
ax.set_title("Syria and Jordan — GBIF occurrence-record coverage\n10-km across-flats hexagons | EPSG:6933")
ax.set_axis_off();plt.tight_layout()
map1=P/"03_REGIONAL_MAPS"/"SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png"
fig.savefig(map1,dpi=300,bbox_inches="tight");plt.close(fig)
# Binary coverage map
both["coverage_binary"]=np.where(both.record_count>0,1,0)
fig,ax=plt.subplots(figsize=(12,10))
both.plot(column="coverage_binary",ax=ax,legend=True,cmap="viridis",edgecolor="black",linewidth=.08,legend_kwds={"label":"0 = no GBIF record; 1 = >=1 record"})
ax.set_title("Syria and Jordan — binary observation-record footprint")
ax.set_axis_off();plt.tight_layout()
map2=P/"03_REGIONAL_MAPS"/"SYRIA_JORDAN_REGIONAL_BINARY_OBSERVATION_FOOTPRINT.png"
fig.savefig(map2,dpi=300,bbox_inches="tight");plt.close(fig)
# comparison bar chart
fig,ax=plt.subplots(figsize=(8,5))
countries=["Syria","Jordan"];coverage=[sy["cells_with_records_pct"],round(100*jwith/jcells,3)]
ax.bar(countries,coverage);ax.set_ylim(0,100);ax.set_ylabel("Grid cells with >=1 GBIF record (%)");ax.set_title("Observed grid-cell coverage")
for i,v in enumerate(coverage):ax.text(i,v+1,f"{v:.1f}%",ha="center")
fig.tight_layout();chart=P/"03_REGIONAL_MAPS"/"SYRIA_JORDAN_CELL_COVERAGE_COMPARISON.png";fig.savefig(chart,dpi=250,bbox_inches="tight");plt.close(fig)
summary={
"phase":75,"status":"COMPARATIVE_COVERAGE_SYNTHESIS_COMPLETE_WITH_DATASET_AND_SCOPE_LIMITATIONS",
"country_comparison":{"syria_records":sy["in_country_analytical_records"],"jordan_records":J73["inside_jordan_polygon"],"syria_grid_cells":sy["grid_cells"],"jordan_grid_cells":jcells,"syria_cells_with_records":sy["cells_with_records"],"jordan_cells_with_records":jwith,"syria_cell_coverage_pct":sy["cells_with_records_pct"],"jordan_cell_coverage_pct":round(100*jwith/jcells,3) if jcells else None},
"data_retrieval_asymmetry":{"syria":"GBIF registered bulk download DOI 10.15468/dl.db66ec","jordan":"GBIF public occurrence search API snapshot; no bulk-download DOI","warning":"Country comparison is useful but not perfectly time-synchronised or identical in acquisition provenance. Interpret counts as dated snapshots."},
"environmental_comparison_available":False,"field_validation_available":False,
"outputs":[str(x.relative_to(R)) for x in [P/"01_COMPARATIVE_TABLES"/"SYRIA_JORDAN_COMPARATIVE_METRICS.csv",gpkg,map1,map2,chart]],
"interpretation":"The comparison concerns occurrence-record footprint and metadata/source diagnostics only. It does not compare true biodiversity richness, abundance, occupancy, ecological condition or confirmed species absences. Environmental covariates and monitoring candidates are not yet harmonised for Jordan."}
(P/"04_REPORTS"/"SYRIA_JORDAN_COMPARATIVE_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report=f"""# Phase 75 — Syria–Jordan Comparative Observation-Coverage Synthesis

**Status:** {summary['status']}

## Comparable baseline
- Syria: {sy['in_country_analytical_records']:,} coordinate records inside the Natural Earth Syria polygon; {sy['grid_cells']:,} 10-km cells; {sy['cells_with_records']:,} cells with records ({sy['cells_with_records_pct']}%).
- Jordan: {J73['inside_jordan_polygon']:,} coordinate records inside the Natural Earth Jordan polygon; {jcells:,} 10-km cells; {jwith:,} cells with records ({summary['country_comparison']['jordan_cell_coverage_pct']}%).

## Source and metadata comparison
Top-ten dataset concentration: Syria {sy['top10_dataset_share_pct']}%; Jordan {jo['top10_dataset_share_pct']}%.
Missing coordinate uncertainty: Syria {sy['coordinate_uncertainty_missing_pct']}%; Jordan {jo['coordinate_uncertainty_missing_pct']}%.
Missing event year: Syria {sy['event_year_missing_pct']}%; Jordan {jo['missing_year_pct']}%.
Missing sampling protocol: Syria {sy['sampling_protocol_missing_pct']}%; Jordan {round(100*jo['missing_samplingProtocol']/jo['records'],3)}%.

## Figures and spatial data
- Regional grid GeoPackage: 02_REGIONAL_SPATIAL_DATA/SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg
- Regional record-count map: 03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png
- Binary observation footprint: 03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_BINARY_OBSERVATION_FOOTPRINT.png
- Cell coverage comparison: 03_REGIONAL_MAPS/SYRIA_JORDAN_CELL_COVERAGE_COMPARISON.png
- Metric table: 01_COMPARATIVE_TABLES/SYRIA_JORDAN_COMPARATIVE_METRICS.csv

## Data provenance qualification
Syria uses a registered GBIF bulk download (DOI 10.15468/dl.db66ec). Jordan uses a public GBIF occurrence-search API snapshot and has no GBIF bulk-download DOI. The API retrieval date and response-page hashes are retained in Phase 72. Counts are not perfectly synchronised and must be described as snapshots.

## Limits
This phase compares occurrence-record footprints and metadata/source concentration. It does not establish biodiversity richness, abundance, occupancy or species absence. Environmental representation, accessibility, site selection and satellite screening have not yet been harmonised for Jordan. No field validation is available.
"""
(P/"04_REPORTS"/"PHASE_75_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":75,"status":"PASS_WITH_COMPARABILITY_LIMITATIONS","syria_grid_cells":len(sg),"jordan_grid_cells":len(jg),"combined_features":len(both),"all_epsg6933":str(both.crs)=="EPSG:6933","regional_gpkg_exists":gpkg.exists(),"maps_exist":all(x.exists() for x in [map1,map2,chart]),"comparison_rows":len(rows),"environmental_comparison_complete":False,"retrieval_asymmetry_documented":True,"no_upstream_files_modified":True}
qa["pass"]=all(qa[k] for k in ["all_epsg6933","regional_gpkg_exists","maps_exist","retrieval_asymmetry_documented","no_upstream_files_modified"]) and qa["combined_features"]==qa["syria_grid_cells"]+qa["jordan_grid_cells"]
(P/"04_REPORTS"/"PHASE_75_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa},ensure_ascii=False))
