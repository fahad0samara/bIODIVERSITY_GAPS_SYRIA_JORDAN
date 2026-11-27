from pathlib import Path
import pandas as pd,numpy as np,geopandas as gpd,json,datetime,csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_74_JORDAN_RECORD_METADATA_AND_SOURCE_BIAS"
IN=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"01_COUNTRY_VALIDATION"/"GBIF_JORDAN_OCCURRENCES_POINT_IN_POLYGON.csv.gz"
GRID=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg"
df=pd.read_csv(IN,low_memory=False,dtype={"gbifID":"string","datasetKey":"string","taxonKey":"string","speciesKey":"string"})
n=len(df)
def missing(c): return int(df[c].isna().sum()+df[c].astype("string").str.strip().eq("").sum())
def counts(c):
 s=df[c].fillna("[MISSING]").astype(str).replace("","[MISSING]").value_counts(dropna=False)
 return s.rename_axis("value").reset_index(name="records")
for col,name in [("basisOfRecord","BASIS_OF_RECORD_COUNTS.csv"),("license","LICENSE_COUNTS.csv"),("year","YEAR_COUNTS.csv"),("taxonRank","TAXON_RANK_COUNTS.csv"),("publishingOrgKey","PUBLISHING_ORG_COUNTS.csv")]:
 counts(col).to_csv(P/"01_RECORD_PROFILE"/name,index=False)
# Core quality metrics
year=pd.to_numeric(df["year"],errors="coerce")
unc=pd.to_numeric(df["coordinateUncertaintyInMeters"],errors="coerce")
coordpairs=df.assign(lat=pd.to_numeric(df["decimalLatitude"],errors="coerce").round(5),lon=pd.to_numeric(df["decimalLongitude"],errors="coerce").round(5)).groupby(["lat","lon"],dropna=False).size()
top=df["datasetKey"].fillna("[MISSING]").value_counts()
top_df=top.rename_axis("datasetKey").reset_index(name="records")
top_df["share_pct"]=100*top_df["records"]/n
top_df.to_csv(P/"02_SOURCE_BIAS"/"TOP_DATASETS_JORDAN.csv",index=False)
profile={
"records":n,"unique_gbif_ids":int(df["gbifID"].nunique()),"duplicate_gbif_id_rows":int(df["gbifID"].duplicated().sum()),
"unique_dataset_keys":int(df["datasetKey"].nunique()),"unique_taxon_keys":int(df["taxonKey"].nunique()),"unique_species_keys":int(df["speciesKey"].nunique()),
"missing_year":int(year.isna().sum()),"missing_year_pct":round(100*year.isna().mean(),3),
"year_min":int(year.min()) if year.notna().any() else None,"year_max":int(year.max()) if year.notna().any() else None,
"missing_eventDate":missing("eventDate"),"missing_recordedBy":missing("recordedBy"),"missing_samplingProtocol":missing("samplingProtocol"),
"coordinate_uncertainty_missing":int(unc.isna().sum()),"coordinate_uncertainty_missing_pct":round(100*unc.isna().mean(),3),
"uncertainty_le_100m":int((unc<=100).sum()),"uncertainty_le_1km":int((unc<=1000).sum()),"uncertainty_le_10km":int((unc<=10000).sum()),
"uncertainty_median_m":float(unc.median()) if unc.notna().any() else None,"uncertainty_p90_m":float(unc.quantile(.9)) if unc.notna().any() else None,
"missing_species_key":int(df["speciesKey"].isna().sum()),"missing_species_key_pct":round(100*df["speciesKey"].isna().mean(),3),
"unique_coordinate_pairs_5dp":int(len(coordpairs)),"records_at_repeated_coordinate_pairs":int(coordpairs[coordpairs>1].sum()),
"top4_dataset_share_pct":round(100*top.head(4).sum()/n,3),"top10_dataset_share_pct":round(100*top.head(10).sum()/n,3),"top20_dataset_share_pct":round(100*top.head(20).sum()/n,3),
"basis_of_record":{str(k):int(v) for k,v in df["basisOfRecord"].fillna("[MISSING]").value_counts().items()},
"year_groups":{"before_2000":int((year<2000).sum()),"2000_2014":int(year.between(2000,2014).sum()),"2015_2020":int(year.between(2015,2020).sum()),"2021_2026":int(year.between(2021,2026).sum()),"missing":int(year.isna().sum())},
"source_concentration_top4":top_df.head(4).to_dict(orient="records")
}
(P/"01_RECORD_PROFILE"/"JORDAN_RECORD_PROFILE.json").write_text(json.dumps(profile,indent=2,ensure_ascii=False),encoding="utf-8")
# Per-cell source composition from the same point set and canonical Phase73 grid
grid=gpd.read_file(GRID,layer="jordan_gbif_10km_hex_coverage")
pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(pd.to_numeric(df.decimalLongitude),pd.to_numeric(df.decimalLatitude)),crs="EPSG:4326").to_crs(grid.crs)
joined=gpd.sjoin(pts,grid[["cell_id","geometry"]],how="inner",predicate="within")
by=joined.groupby(["cell_id","datasetKey"]).size().rename("records").reset_index()
cellrows=[]
for cell,g in by.groupby("cell_id"):
 vals=g.sort_values("records",ascending=False)["records"].to_numpy()
 total=int(vals.sum())
 cellrows.append({"cell_id":cell,"source_dataset_count":int(g.datasetKey.nunique()),"source_dominance_pct":100*float(vals[0])/total if total else np.nan,"top4_dataset_concentration_pct":100*float(vals[:4].sum())/total if total else np.nan})
cell=pd.DataFrame(cellrows)
cell.to_csv(P/"03_HEX_DIAGNOSTICS"/"JORDAN_HEX_SOURCE_BIAS.csv",index=False)
out=grid.merge(cell,on="cell_id",how="left")
gpkg=P/"03_HEX_DIAGNOSTICS"/"JORDAN_HEX_SOURCE_BIAS.gpkg"
out.to_file(gpkg,layer="jordan_hex_source_bias",driver="GPKG")
fig,ax=plt.subplots(figsize=(10,9))
out.plot(column="source_dominance_pct",ax=ax,legend=True,cmap="viridis",vmin=0,vmax=100,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No records"})
ax.set_title("Jordan — dominant GBIF dataset share by 10-km hexagon")
ax.set_axis_off();plt.tight_layout()
png=P/"03_HEX_DIAGNOSTICS"/"JORDAN_HEX_SOURCE_DOMINANCE.png"
fig.savefig(png,dpi=300,bbox_inches="tight");plt.close(fig)
summary={"phase":74,"status":"RECORD_PROFILE_AND_SOURCE_BIAS_COMPLETE_WITH_METADATA_LIMITATIONS","profile":profile,"grid_cells":len(grid),"cells_with_records":int((grid.record_count>0).sum()),"cells_without_records":int((grid.record_count==0).sum()),"cells_with_source_composition":len(cell),"outputs":["01_RECORD_PROFILE/JORDAN_RECORD_PROFILE.json","01_RECORD_PROFILE/BASIS_OF_RECORD_COUNTS.csv","01_RECORD_PROFILE/LICENSE_COUNTS.csv","01_RECORD_PROFILE/YEAR_COUNTS.csv","01_RECORD_PROFILE/TAXON_RANK_COUNTS.csv","02_SOURCE_BIAS/TOP_DATASETS_JORDAN.csv","03_HEX_DIAGNOSTICS/JORDAN_HEX_SOURCE_BIAS.csv","03_HEX_DIAGNOSTICS/JORDAN_HEX_SOURCE_BIAS.gpkg","03_HEX_DIAGNOSTICS/JORDAN_HEX_SOURCE_DOMINANCE.png"],"interpretation":"Occurrence record counts and documented taxon keys are not abundance or true richness. Source concentration describes dataset contribution, not dataset invalidity. Missing uncertainty is unknown, not zero. No-record cells do not establish species absence."}
(P/"04_REPORTS"/"PHASE_74_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_74_REPORT.md").write_text(f"""# Phase 74 — Jordan Record Metadata and Source Bias

**Status:** {summary['status']}

- Jordan in-country coordinate records: {n}
- Unique dataset keys: {profile['unique_dataset_keys']}
- Unique species keys: {profile['unique_species_keys']}
- Top-four dataset share: {profile['top4_dataset_share_pct']}%
- Top-ten dataset share: {profile['top10_dataset_share_pct']}%
- Missing coordinate uncertainty: {profile['coordinate_uncertainty_missing_pct']}%
- Missing event year: {profile['missing_year_pct']}%
- Missing recorder: {profile['missing_recordedBy']} records
- Missing sampling protocol: {profile['missing_samplingProtocol']} records

Per-cell source concentration was spatially joined to the Jordan 10-km grid. Outputs are retained in 01_RECORD_PROFILE, 02_SOURCE_BIAS and 03_HEX_DIAGNOSTICS.

These are metadata and source-composition diagnostics, not effort-corrected biodiversity estimates. A GBIF record or taxon key is not proof of abundance, occupancy or true richness.
""",encoding="utf-8")
print(json.dumps({"phase":74,"status":summary["status"],"records":n,"unique_datasets":profile["unique_dataset_keys"],"top4_share":profile["top4_dataset_share_pct"],"top10_share":profile["top10_dataset_share_pct"],"cells":len(grid)},ensure_ascii=False))
