from pathlib import Path
import pandas as pd,numpy as np,geopandas as gpd,json,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"
CSV=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
HEX=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
cols=["gbifID","year","eventDate","coordinateUncertaintyInMeters","recordedBy","samplingProtocol","basisOfRecord","hasGeospatialIssues","datasetKey","speciesKey","taxonKey","taxonRank","license"]
hexg=gpd.read_file(HEX).to_crs(6933)[["cell_id","geometry"]]
parts=[]; total=0
for chunk in pd.read_csv(CSV,usecols=cols+["decimalLongitude","decimalLatitude"],chunksize=20000,low_memory=False):
 total+=len(chunk)
 chunk["year_num"]=pd.to_numeric(chunk.year,errors="coerce")
 chunk["uncertainty_m"]=pd.to_numeric(chunk.coordinateUncertaintyInMeters,errors="coerce")
 chunk["year_group"]=pd.cut(chunk.year_num,bins=[-np.inf,1999,2014,2020,2026,np.inf],labels=["Before_2000","2000_2014","2015_2020","2021_2026","After_2026"])
 chunk["uncertainty_class"]=pd.cut(chunk.uncertainty_m,bins=[-np.inf,100,1000,10000,np.inf],labels=["<=100m","100m_1km","1km_10km",">10km"],right=True)
 chunk["uncertainty_class"]=chunk["uncertainty_class"].astype("object").where(chunk.uncertainty_m.notna(),"Missing")
 chunk["year_group"]=chunk["year_group"].astype("object").where(chunk.year_num.notna(),"Missing")
 chunk["recorder_present"]=chunk.recordedBy.notna() & chunk.recordedBy.astype(str).str.strip().ne("")
 chunk["protocol_present"]=chunk.samplingProtocol.notna() & chunk.samplingProtocol.astype(str).str.strip().ne("")
 chunk["species_key_present"]=chunk.speciesKey.notna()
 # Compact summary attributes for spatially joined records.
 pts=gpd.GeoDataFrame(chunk,geometry=gpd.points_from_xy(chunk.decimalLongitude,chunk.decimalLatitude),crs=4326).to_crs(6933)
 joined=gpd.sjoin(pts,hexg,how="inner",predicate="within")
 if len(joined):
  agg=joined.groupby("cell_id").agg(record_count=("gbifID","count"),uncertainty_missing=("uncertainty_m",lambda x:int(x.isna().sum())),uncertainty_le_100m=("uncertainty_m",lambda x:int((x<=100).sum())),uncertainty_le_1km=("uncertainty_m",lambda x:int((x<=1000).sum())),uncertainty_le_10km=("uncertainty_m",lambda x:int((x<=10000).sum())),year_missing=("year_num",lambda x:int(x.isna().sum())),year_pre_2000=("year_num",lambda x:int((x<2000).sum())),year_2000_2014=("year_num",lambda x:int(x.between(2000,2014).sum())),year_2015_2020=("year_num",lambda x:int(x.between(2015,2020).sum())),year_2021_2026=("year_num",lambda x:int(x.between(2021,2026).sum())),recorder_missing=("recorder_present",lambda x:int((~x).sum())),protocol_missing=("protocol_present",lambda x:int((~x).sum())),species_key_missing=("species_key_present",lambda x:int((~x).sum())),geo_issue_records=("hasGeospatialIssues","sum")).reset_index()
  parts.append(agg)
 print("PROCESSED",total,"joined",sum(len(x) for x in parts),flush=True)
# Full country record quality summaries (not only per-cell joins).
d=pd.read_csv(CSV,usecols=cols,chunksize=20000,low_memory=False)
frames=list(d); allr=pd.concat(frames,ignore_index=True)
unc=pd.to_numeric(allr.coordinateUncertaintyInMeters,errors="coerce"); yr=pd.to_numeric(allr.year,errors="coerce")
def pct(x,n): return round(float(x)/n*100,3) if n else None
N=len(allr)
quality={"total_records":N,"coordinate_uncertainty_missing":int(unc.isna().sum()),"coordinate_uncertainty_missing_pct":pct(unc.isna().sum(),N),"uncertainty_le_100m":int((unc<=100).sum()),"uncertainty_le_100m_pct":pct((unc<=100).sum(),N),"uncertainty_le_1km":int((unc<=1000).sum()),"uncertainty_le_1km_pct":pct((unc<=1000).sum(),N),"uncertainty_le_10km":int((unc<=10000).sum()),"uncertainty_le_10km_pct":pct((unc<=10000).sum(),N),"event_year_missing":int(yr.isna().sum()),"event_year_missing_pct":pct(yr.isna().sum(),N),"recorded_by_missing":int(allr.recordedBy.isna().sum()),"recorded_by_missing_pct":pct(allr.recordedBy.isna().sum(),N),"sampling_protocol_missing":int(allr.samplingProtocol.isna().sum()),"sampling_protocol_missing_pct":pct(allr.samplingProtocol.isna().sum(),N),"species_key_missing":int(allr.speciesKey.isna().sum()),"species_key_missing_pct":pct(allr.speciesKey.isna().sum(),N),"geospatial_issue_true":int(allr.hasGeospatialIssues.fillna(False).sum()),"year_group_counts":yr.fillna(-1).apply(lambda v:"Missing" if v==-1 else "Before_2000" if v<2000 else "2000_2014" if v<=2014 else "2015_2020" if v<=2020 else "2021_2026" if v<=2026 else "After_2026").value_counts().to_dict(),"uncertainty_class_counts":pd.cut(unc,bins=[-np.inf,100,1000,10000,np.inf],labels=["<=100m","100m_1km","1km_10km",">10km"]).astype("object").where(unc.notna(),"Missing").value_counts().to_dict()}
(PH/"01_RECORD_QUALITY"/"COUNTRY_RECORD_QUALITY_SUMMARY.json").write_text(json.dumps(quality,indent=2,ensure_ascii=False),encoding="utf-8")
year=yr.fillna(-1).apply(lambda v:"Missing" if v==-1 else "Before_2000" if v<2000 else "2000_2014" if v<=2014 else "2015_2020" if v<=2020 else "2021_2026" if v<=2026 else "After_2026")
pd.DataFrame({"year_group":year.value_counts().index,"records":year.value_counts().values}).to_csv(PH/"02_TEMPORAL_COVERAGE"/"EVENT_YEAR_DISTRIBUTION.csv",index=False)
uncclass=pd.cut(unc,bins=[-np.inf,100,1000,10000,np.inf],labels=["<=100m","100m_1km","1km_10km",">10km"]).astype("object").where(unc.notna(),"Missing")
pd.DataFrame({"uncertainty_class":uncclass.value_counts().index,"records":uncclass.value_counts().values}).to_csv(PH/"01_RECORD_QUALITY"/"COORDINATE_UNCERTAINTY_DISTRIBUTION.csv",index=False)
basis=allr.basisOfRecord.fillna("Missing").value_counts().rename_axis("basisOfRecord").reset_index(name="records")
basis.to_csv(PH/"01_RECORD_QUALITY"/"BASIS_OF_RECORD_QUALITY_COUNTS.csv",index=False)
sp=pd.concat(parts,ignore_index=True).groupby("cell_id").sum(numeric_only=True).reset_index()
# merge full grid, zeros mean no points joined into that hex, not confirmed ecological absence
sp=hexg[["cell_id"]].merge(sp,on="cell_id",how="left").fillna(0)
sp.to_csv(PH/"03_HEX_DIAGNOSTICS"/"HEX_RECORD_QUALITY_TEMPORAL_METRICS.csv",index=False)
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"country_quality":quality,"hex_count":len(sp),"hex_record_count_sum":int(sp.record_count.sum()),"hex_cells_with_records":int((sp.record_count>0).sum()),"interpretation":"Coordinate uncertainty, date completeness, recorder and protocol metadata are indicators of record metadata quality, not guarantees of biological identification or positional accuracy. Missing uncertainty is unknown, not zero. GBIF geospatial issue flag false does not establish positional accuracy.","thresholds":"Sensitivity descriptors at <=100 m, <=1 km and <=10 km; no single threshold is designated as universally fit for all analyses."}
(PH/"04_REPORTS"/"PHASE11_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=True),flush=True)
