import pandas as pd,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION")
p=O/"03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv"
df=pd.read_csv(p,low_memory=False)
def nonempty(s):return s.notna() & s.astype(str).str.strip().ne("") & s.astype(str).str.lower().ne("nan")
df["unc"]=pd.to_numeric(df["coordinateUncertaintyInMeters"],errors="coerce")
df["lat"]=pd.to_numeric(df["decimalLatitude_source"],errors="coerce")
df["lon"]=pd.to_numeric(df["decimalLongitude_source"],errors="coerce")
df["rounded_35_38"]=df.lat.round(4).eq(35.0)&df.lon.round(4).eq(38.0)
df["extreme_unc"]=df.unc.ge(999999)
df["locality_available"]=nonempty(df.locality)
df["verbatim_locality_available"]=nonempty(df.verbatimLocality)
df["explicit_georef"]=df.source_traceability_class.eq("EXPLICIT_GEOREFERENCE_PROVENANCE_PRESENT")
summary={
"records":len(df),
"records_at_35_38":int(df.rounded_35_38.sum()),
"records_uncertainty_ge_999999":int(df.extreme_unc.sum()),
"records_with_locality":int(df.locality_available.sum()),
"records_with_verbatim_locality":int(df.verbatim_locality_available.sum()),
"records_with_any_textual_locality":int((df.locality_available|df.verbatim_locality_available).sum()),
"records_with_explicit_georeference_sources":int(nonempty(df.georeferenceSources).sum()),
"records_with_explicit_georeference_protocol":int(nonempty(df.georeferenceProtocol).sum()),
"records_with_georeferenced_by":int(nonempty(df.georeferencedBy).sum()),
"records_with_catalogue_number":int(nonempty(df.catalogNumber).sum()),
"records_with_occurrence_id":int(nonempty(df.occurrenceID).sum()),
"records_with_references":int(nonempty(df.references).sum()),
"coordinate_uncertainty_value_distribution":{str(k):int(v) for k,v in df.unc.value_counts(dropna=False).head(20).items()}
}
(O/"04_REPORTS/PHASE36_SOURCE_PATTERN_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
ds=df.groupby("datasetKey_phase35",dropna=False).agg(records=("gbifID","count"),explicit_georef=("explicit_georef","sum"),textual_locality=("locality_available","sum"),verbatim_locality=("verbatim_locality_available","sum"),coord_35_38=("rounded_35_38","sum"),uncertainty_ge_999999=("extreme_unc","sum")).reset_index().rename(columns={"datasetKey_phase35":"datasetKey"})
meta=pd.read_csv(O/"02_SOURCE_METADATA/PHASE36_DATASET_METADATA_CROSSWALK.csv",low_memory=False)
ds=ds.merge(meta[["datasetKey","title","publishingOrganizationKey","publishingCountry","license","doi","homepage","api_status"]],on="datasetKey",how="left")
ds.to_csv(O/"02_SOURCE_METADATA/PHASE36_DATASET_PATTERN_SUMMARY.csv",index=False,encoding="utf-8-sig")
follow=df[(df.rounded_35_38)|(df.extreme_unc)].copy()
follow["followup_reason"]=follow.apply(lambda r:"REPEATED_35_38_AND_EXTREME_UNCERTAINTY" if r.rounded_35_38 and r.extreme_unc else ("REPEATED_35_38_COORDINATE" if r.rounded_35_38 else "EXTREME_UNCERTAINTY"),axis=1)
follow[["gbifID","phase20_candidate_id","datasetKey_phase35","scientificName_phase35","decimalLatitude_source","decimalLongitude_source","coordinateUncertaintyInMeters","locality","verbatimLocality","occurrenceID","catalogNumber","institutionCode","collectionCode","georeferenceSources","georeferenceProtocol","georeferenceRemarks","references","followup_reason"]].to_csv(O/"03_GEOREFERENCE_ASSESSMENT/PHASE36_PRIORITY_SOURCE_FOLLOWUP_QUEUE.csv",index=False,encoding="utf-8-sig")
report=O/"04_REPORTS/PHASE_36_REPORT.md"
s=report.read_text(encoding="utf-8")
s += "\n## Source pattern screen\n"+json.dumps(summary,indent=2,ensure_ascii=False,default=str)+"\n\nA follow-up queue is provided for repeated 35/38 coordinates and extreme uncertainty values. These are not corrected coordinates; any correction would require original publisher/collection evidence.\n"
report.write_text(s,encoding="utf-8")
# Update summary with pattern screen
sm=json.loads((O/"04_REPORTS/PHASE36_SUMMARY.json").read_text(encoding="utf-8"))
sm["source_pattern_screen"]=summary
(O/"04_REPORTS/PHASE36_SUMMARY.json").write_text(json.dumps(sm,indent=2,ensure_ascii=False,default=str),encoding="utf-8")
# Update QA and manifest after all deliverables exist.
qa=json.loads((O/"04_REPORTS/PHASE36_FINAL_QA.json").read_text(encoding="utf-8"))
qa["checks"].update({"all_396_occurrence_responses_http_200":sm["occurrence_http_200"]==396,"all_25_dataset_metadata_http_200":sm["dataset_metadata_http_200"]==25,"all_25_eml_documents_http_200":sm["dataset_eml_http_200"]==25,"pattern_screen_rows_396":len(df)==396,"followup_queue_matches":len(follow)==int((df.rounded_35_38|df.extreme_unc).sum())})
qa["counts"]["records_at_35_38"]=summary["records_at_35_38"];qa["counts"]["extreme_uncertainty_records"]=summary["records_uncertainty_ge_999999"]
(O/"04_REPORTS/PHASE36_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_36_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_36_SHA256_MANIFEST.json").write_text(json.dumps({"phase":36,"generated_utc":datetime.now(timezone.utc).isoformat(),"file_count":len(files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"pattern_summary":summary,"dataset_groups":len(ds),"followup_queue":len(follow),"qa":qa,"manifest_files":len(files)},indent=2,ensure_ascii=False,default=str))
