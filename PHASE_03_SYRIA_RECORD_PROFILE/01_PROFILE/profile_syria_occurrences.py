from pathlib import Path
import pandas as pd, json, hashlib, datetime
from collections import Counter
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
INP=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
OUT=ROOT/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"
df=pd.read_csv(INP,low_memory=False,dtype={"gbifID":"string","datasetKey":"string","speciesKey":"string","year":"string"})
n=len(df)
def counts(col):
    s=df[col].fillna("[MISSING]").astype(str).replace("", "[MISSING]")
    return s.value_counts(dropna=False)
tables={}
for col in ["kingdom","phylum","class","order","family","basisOfRecord","taxonRank","license","publishingCountry","iucnRedListCategory"]:
    c=counts(col)
    out=OUT/(col.upper()+"_PROFILE.csv")
    c.rename_axis("value").reset_index(name="records").to_csv(out,index=False)
    tables[col]=c.head(30).to_dict()
ds=counts("datasetName")
ds.rename_axis("datasetName").reset_index(name="records").to_csv(OUT/"TOP_DATASETS_SYRIA.csv",index=False)
key_counts=df["datasetKey"].fillna("[MISSING]").astype(str).value_counts()
key_names=df.groupby("datasetKey",dropna=False)["datasetName"].agg(lambda s: next((x for x in s if pd.notna(x) and str(x).strip()),"[MISSING]"))
key_table=pd.DataFrame({"datasetKey":key_counts.index,"records":key_counts.values})
key_table["datasetName"]=key_table["datasetKey"].map(key_names).fillna("[MISSING]")
key_table.to_csv(OUT/"TOP_DATASET_KEYS_SYRIA.csv",index=False)
missing_dataset_name=int((df["datasetName"].isna() | df["datasetName"].fillna("").astype(str).str.strip().eq("")).sum())
issue_counter=Counter()
for val in df["issue"].dropna().astype(str):
    for item in val.split(";"):
        if item.strip(): issue_counter[item.strip()]+=1
pd.DataFrame(issue_counter.most_common(),columns=["issue_flag","records"]).to_csv(OUT/"ISSUE_FLAG_PROFILE.csv",index=False)
unc=pd.to_numeric(df["coordinateUncertaintyInMeters"],errors="coerce")
yr=pd.to_numeric(df["year"],errors="coerce")
lat=pd.to_numeric(df["decimalLatitude"],errors="coerce"); lon=pd.to_numeric(df["decimalLongitude"],errors="coerce")
coord_pairs=pd.DataFrame({"lat":lat.round(5),"lon":lon.round(5)})
coord_freq=coord_pairs.value_counts().rename("records").reset_index()
coord_freq.to_csv(OUT/"REPEATED_COORDINATE_PAIRS_5DP.csv",index=False)
species_key=df["speciesKey"].dropna().astype(str)
species_key=species_key[species_key.str.strip()!=""]
species_names=df["species"].dropna().astype(str); species_names=species_names[species_names.str.strip()!=""]
unique_taxon=df["taxonKey"].dropna().astype(str); unique_taxon=unique_taxon[unique_taxon.str.strip()!=""]
summary={
 "profiled_records":n,
 "unique_gbif_ids":int(df["gbifID"].nunique(dropna=True)),
 "duplicate_gbif_id_rows":int(df["gbifID"].duplicated(keep=False).sum()),
 "unique_dataset_keys":int(df["datasetKey"].nunique(dropna=True)),
 "unique_dataset_names":int(df["datasetName"].nunique(dropna=True)),
 "missing_dataset_name":missing_dataset_name,
 "unique_taxon_keys":int(unique_taxon.nunique()),
 "unique_species_keys":int(species_key.nunique()),
 "unique_species_names":int(species_names.nunique()),
 "missing_species_name":int(df["species"].isna().sum()+(df["species"].astype(str).str.strip()=="").sum()),
 "missing_year":int(yr.isna().sum()),
 "year_min":int(yr.min()) if yr.notna().any() else None,
 "year_max":int(yr.max()) if yr.notna().any() else None,
 "missing_eventDate":int(df["eventDate"].isna().sum()+(df["eventDate"].astype(str).str.strip()=="").sum()),
 "missing_recordedBy":int(df["recordedBy"].isna().sum()+(df["recordedBy"].astype(str).str.strip()=="").sum()),
 "coordinate_uncertainty_missing":int(unc.isna().sum()),
 "coordinate_uncertainty_zero":int((unc==0).sum()),
 "coordinate_uncertainty_positive":int((unc>0).sum()),
 "coordinate_uncertainty_negative":int((unc<0).sum()),
 "coordinate_uncertainty_median_m":float(unc[unc>=0].median()) if (unc>=0).any() else None,
 "coordinate_uncertainty_p90_m":float(unc[unc>=0].quantile(.9)) if (unc>=0).any() else None,
 "coordinate_uncertainty_p95_m":float(unc[unc>=0].quantile(.95)) if (unc>=0).any() else None,
 "unique_coordinate_pairs_5dp":int(coord_pairs.drop_duplicates().shape[0]),
 "records_at_repeated_coordinate_pairs":int(coord_freq.loc[coord_freq["records"]>1,"records"].sum()),
 "top_10_datasetKey_share_pct":round(100*key_counts.head(10).sum()/n,3),
 "top_20_datasetKey_share_pct":round(100*key_counts.head(20).sum()/n,3),
 "top_20_dataset_keys":{str(k):int(v) for k,v in key_counts.head(20).items()},
 "top_30_kingdom":{str(k):int(v) for k,v in counts("kingdom").head(30).items()},
 "basisOfRecord":{str(k):int(v) for k,v in counts("basisOfRecord").items()},
 "license":{str(k):int(v) for k,v in counts("license").items()},
 "iucnRedListCategory":{str(k):int(v) for k,v in counts("iucnRedListCategory").items()},
 "top_issue_flags":dict(issue_counter.most_common(30)),
 "warning":"These are counts of occurrence records and represented taxonomic concepts, not abundance, population size, or a complete measure of species richness. Repeated coordinates may reflect sampling design, data aggregation, georeferencing or true shared sites; they are not independently proof of bias."
}
summary["profiled_utc"]=datetime.datetime.now(datetime.timezone.utc).isoformat()
(OUT/"SYRIA_IN_COUNTRY_RECORD_PROFILE.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
md=["# Syria in-country GBIF occurrence profile","",f"- Records profiled: {n:,}",f"- Unique dataset keys: {summary['unique_dataset_keys']:,}",f"- Unique taxon keys represented: {summary['unique_taxon_keys']:,}",f"- Unique species keys represented: {summary['unique_species_keys']:,}",f"- Missing year: {summary['missing_year']:,}",f"- Missing eventDate: {summary['missing_eventDate']:,}",f"- Missing recordedBy: {summary['missing_recordedBy']:,}",f"- Missing coordinate uncertainty: {summary['coordinate_uncertainty_missing']:,}",f"- Median coordinate uncertainty (reported non-negative values): {summary['coordinate_uncertainty_median_m']}",f"- 90th percentile coordinate uncertainty: {summary['coordinate_uncertainty_p90_m']}",f"- Missing datasetName: {summary['missing_dataset_name']:,}",f"- Top 10 datasetKey share: {summary['top_10_datasetKey_share_pct']}%",f"- Top 20 datasetKey share: {summary['top_20_datasetKey_share_pct']}%","","## Interpretation",summary["warning"],"","## Outputs","- SYRIA_IN_COUNTRY_RECORD_PROFILE.json","- TOP_DATASETS_SYRIA.csv","- ISSUE_FLAG_PROFILE.csv","- REPEATED_COORDINATE_PAIRS_5DP.csv","- Per-field taxonomy, basis-of-record, license, publishing-country and IUCN profiles."]
(OUT/"SYRIA_RECORD_PROFILE_REPORT.md").write_text("\n".join(md),encoding="utf-8")
print(json.dumps({k:v for k,v in summary.items() if k not in ["top_20_datasets","top_30_kingdom","basisOfRecord","license","iucnRedListCategory","top_issue_flags"]},indent=2,ensure_ascii=False))
