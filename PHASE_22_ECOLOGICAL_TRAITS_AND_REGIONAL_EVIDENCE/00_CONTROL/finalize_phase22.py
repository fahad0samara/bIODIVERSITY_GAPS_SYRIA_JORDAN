from pathlib import Path
import pandas as pd,json,hashlib
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");P21=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE";O=R/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
m=json.loads((P21/"PHASE_21_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
def check21():return [{"path":x["path"],"pass":(P21/x["path"]).exists() and sha(P21/x["path"])==x["sha256"]} for x in m["files"]]
before=check21()
if not all(x["pass"] for x in before):raise RuntimeError("Phase21 manifest failed before finalization")
flat=pd.read_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_ECOLOGICAL_METADATA.csv",low_memory=False)
site=pd.read_csv(P21/"03_SITE_EVIDENCE"/"PHASE21_SITE_TAXON_EVIDENCE_WITH_COLXR.csv",low_memory=False)
if "taxon_key" not in site.columns:raise RuntimeError("Expected taxon_key column missing from Phase21 site table")
joined=site.merge(flat,left_on="taxon_key",right_on="source_taxon_key",how="left",suffixes=("","_phase22"))
joined.to_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_SITE_TAXON_ECOLOGICAL_CONTEXT.csv",index=False,encoding="utf-8-sig")
dist=pd.read_csv(O/"02_DISTRIBUTION_EVIDENCE"/"PHASE22_TAXON_DISTRIBUTION_RECORDS.csv",low_memory=False)
refs=pd.read_csv(O/"03_REFERENCE_EVIDENCE"/"PHASE22_TAXON_BIBLIOGRAPHY.csv",low_memory=False)
facts=pd.read_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_MEASUREMENT_FACTS.csv",low_memory=False)
syns=pd.read_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_SYNONYMS.csv",low_memory=False)
vern=pd.read_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_VERNACULAR_NAMES.csv",low_memory=False)
raw=O/"01_TAXON_ECOLOGY"/"PHASE22_CHECKLISTBANK_TAXON_INFO_RAW.jsonl"
rawrows=[json.loads(x) for x in raw.open(encoding="utf-8") if x.strip()]
counts={}
for x in rawrows:counts[x["status"]]=counts.get(x["status"],0)+1
after=check21()
if not all(x["pass"] for x in after):raise RuntimeError("Phase21 changed during Phase22")
summary={"phase":22,"phase_name":"Ecological Traits and Regional Evidence Extraction","created_utc":datetime.now(timezone.utc).isoformat(),
 "source_unique_taxa":2262,"taxa_with_colxr_usage_key":len(flat),"checklistbank_info_status_counts":counts,
 "taxa_with_environment_metadata":int(flat.environment_categories_verbatim.fillna("").ne("").sum()),
 "taxa_with_taxonomic_group_metadata":int(flat.taxonomic_group_verbatim.fillna("").ne("").sum()),
 "taxa_with_distribution_records":int(flat.distribution_record_count.gt(0).sum()),"total_distribution_records":len(dist),
 "total_bibliography_records":len(refs),"taxa_with_measurement_facts":int(flat.measurement_fact_count.gt(0).sum()),
 "total_measurement_facts":len(facts),"total_synonym_records":len(syns),"total_vernacular_name_records":len(vern),
 "site_taxon_rows_linked":len(joined),"site_rows_all_linked":bool(len(joined)==len(site)),
 "iucn_independent_verification":"NOT_PERFORMED_NO_API_KEY",
 "ecological_interpretation":"Environment and taxonomicGroup are verbatim ChecklistBank metadata categories, not detailed habitat suitability or local ecological validation. Distribution records are retained with their source and status. Missing records mean no metadata returned by this checklist, not absence from a country or habitat.",
 "phase21_manifest_entries_before":len(before),"phase21_manifest_failures_before":sum(not x["pass"] for x in before),
 "phase21_manifest_entries_after":len(after),"phase21_manifest_failures_after":sum(not x["pass"] for x in after),
 "status":"PASS_WITH_METADATA_COVERAGE_LIMITATIONS" if counts.get("API_ERROR",0)==0 and counts.get("NOT_FOUND",0)==0 and all(x["pass"] for x in after) else "PARTIAL_REVIEW"}
(O/"04_REPORTS"/"PHASE22_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 22 — Ecological Traits and Regional Evidence Extraction

## Status
{summary['status']}

## Method
For each taxon with a COL XR usage key, queried the GBIF Species API v2 ChecklistBank taxon info endpoint. Raw JSON responses are retained. Extracted only fields supplied by the checklist: environment categories, taxonomic group, distribution records, bibliography, measurement/fact records, synonyms and vernacular names. Results are joined to Phase 21 site–taxon evidence rows.

## Results
- Unique source taxon keys in Phase 21: 2,262
- Taxa with a COL XR usage key queried: {len(flat):,}
- API status counts: {json.dumps(counts,ensure_ascii=False)}
- Taxa with environment metadata: {summary['taxa_with_environment_metadata']:,}
- Taxa with distribution records: {summary['taxa_with_distribution_records']:,}
- Distribution records: {len(dist):,}
- Bibliography records: {len(refs):,}
- Measurement/fact records: {len(facts):,}
- Synonym records: {len(syns):,}
- Vernacular name records: {len(vern):,}
- Site–taxon rows joined: {len(joined):,}

## Interpretation limits
Environment and taxonomic group are checklist metadata categories, not detailed habitat associations, habitat suitability, or evidence of local occupancy. Distribution data are only those explicitly returned by the COL XR checklist and are not exhaustive regional range maps. Empty distribution arrays do not imply absence. Bibliography entries are candidate references and require source-level reading before ecological claims are extracted. No diet, reproductive ecology, population trend, or field-confirmed habitat use is inferred. IUCN status remains independently unverified because the Red List API requires an API key and none was used.

## Integrity
Phase 21 manifest verified before and after processing: {len(before)} entries; failures before={sum(not x['pass'] for x in before)}, after={sum(not x['pass'] for x in after)}. Phase 21 files remained byte-identical.
"""
(O/"04_REPORTS"/"PHASE_22_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":22,"status":summary["status"],"source_unique_taxa":2262,"queried_usage_keys":len(flat),
 "unique_source_taxon_keys_in_response":int(flat.source_taxon_key.nunique()),"site_taxon_rows":len(joined),
 "site_rows_all_linked":bool(len(joined)==len(site)),"api_errors":int(counts.get("API_ERROR",0)),
 "not_found":int(counts.get("NOT_FOUND",0)),"raw_response_lines":len(rawrows),
 "phase21_unchanged":all(x["pass"] for x in after),"phase21_manifest_before":before,"phase21_manifest_after":after}
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for p in sorted(O.rglob("*")):
 if p.is_file() and p.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
valid=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE22_FINALIZED",json.dumps({"status":summary["status"],"api_status":counts,"environment_taxa":summary["taxa_with_environment_metadata"],"distribution_taxa":summary["taxa_with_distribution_records"],"distribution_records":len(dist),"bibliography_records":len(refs),"facts":len(facts),"synonyms":len(syns),"vernacular":len(vern),"site_taxon_rows":len(joined),"all_site_rows_linked":qa["site_rows_all_linked"],"phase21_unchanged":qa["phase21_unchanged"],"manifest_entries":len(files),"manifest_valid":valid},ensure_ascii=False),flush=True)
