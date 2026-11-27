from pathlib import Path
import pandas as pd, json, hashlib
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW"
SRC=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
CAND=ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"01_INTEGRATED_TABLES"/"SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def check_manifest(folder,name):
 p=folder/name
 if not p.exists(): return {"present":False}
 try:
  j=json.loads(p.read_text(encoding="utf-8-sig"))
  entries=j.get("files",j.get("entries",[]))
  if isinstance(entries,dict): entries=[{"path":k,**v} for k,v in entries.items()]
  checks=[]
  for e in entries:
   rel=e.get("path") or e.get("file") or e.get("relative_path")
   expected=e.get("sha256") or e.get("hash")
   if rel and expected:
    fp=folder/rel
    checks.append(fp.exists() and sha(fp)==expected)
  return {"present":True,"checked":len(checks),"failures":sum(not x for x in checks)}
 except Exception as ex: return {"present":True,"error":str(ex)}
def main():
 for d in ["00_CONTROL","01_TAXONOMIC_PROFILE","02_TAXONOMIC_ISSUES","03_CANDIDATE_TAXON_LINKAGE","04_REPORTS"]: (OUT/d).mkdir(parents=True,exist_ok=True)
 upstream={"phase13":check_manifest(ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN","PHASE_13_SHA256_MANIFEST.json"),
           "phase18":check_manifest(ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS","PHASE_18_SHA256_MANIFEST.json")}
 if not SRC.exists() or not CAND.exists(): raise FileNotFoundError("Required Phase 02 or Phase 18 input missing")
 df=pd.read_csv(SRC,low_memory=False,dtype={"gbifID":"string","speciesKey":"string","acceptedTaxonKey":"string"})
 cand=pd.read_csv(CAND,low_memory=False)
 n_raw=len(df)
 if "gbifID" in df: df=df.drop_duplicates(subset=["gbifID"],keep="first")
 n=len(df)
 def nonblank(s): return s.notna() & s.astype("string").str.strip().ne("")
 cols=["kingdom","phylum","class","order","family","genus","species","scientificName","taxonRank","taxonomicStatus","taxonomicIssue","iucnRedListCategory","datasetKey","basisOfRecord","year","hasCoordinate","country_scope_status","acceptedNameUsage"]
 for c in cols:
  if c not in df: df[c]=pd.NA
 for col,filename in [("kingdom","RECORDS_BY_KINGDOM.csv"),("taxonRank","RECORDS_BY_TAXON_RANK.csv"),("basisOfRecord","RECORDS_BY_BASIS_OF_RECORD.csv"),("datasetKey","RECORDS_BY_DATASET.csv"),("family","RECORDS_BY_FAMILY.csv")]:
  z=df[col].fillna("NOT_RECORDED").astype(str).str.strip().replace("","NOT_RECORDED")
  z.value_counts().rename_axis(col).reset_index(name="occurrence_records").to_csv(OUT/"01_TAXONOMIC_PROFILE"/filename,index=False)
 key=df["acceptedTaxonKey"].where(nonblank(df["acceptedTaxonKey"]),df["speciesKey"])
 key=key.where(nonblank(key),df["scientificName"])
 df["_taxon_key"]=key
 sp=df[nonblank(df["speciesKey"]) | nonblank(df["species"])]
 unique_taxa=sp.drop_duplicates(subset=["_taxon_key"])
 species_cols=["_taxon_key","speciesKey","acceptedTaxonKey","scientificName","acceptedNameUsage","species","genus","family","order","class","phylum","kingdom","taxonRank","taxonomicStatus","taxonomicIssue","iucnRedListCategory"]
 unique_taxa[species_cols].to_csv(OUT/"01_TAXONOMIC_PROFILE"/"UNIQUE_SPECIES_LEVEL_TAXA.csv",index=False)
 issue_rows=[]
 for col in ["taxonomicIssue","taxonomicStatus","taxonRank","iucnRedListCategory"]:
  vals=df[col].fillna("NOT_RECORDED").astype(str)
  if col=="taxonomicIssue": vals=vals.str.split(";").explode().str.strip().replace("","NOT_RECORDED")
  vc=vals.value_counts()
  for label,count in vc.items(): issue_rows.append({"field":col,"value":label,"occurrence_records":int(count)})
 pd.DataFrame(issue_rows).to_csv(OUT/"02_TAXONOMIC_ISSUES"/"TAXONOMIC_STATUS_AND_ISSUE_COUNTS.csv",index=False)
 keep=[c for c in ["candidate_id","cell_id","record_count","taxonomic_species_key_missing_pct","taxonomic_documented_species_count","taxonomic_documentation_breadth_percentile","environment_stratum","candidate_role","field_status","permission_status","safety_status"] if c in cand.columns]
 cand[keep].to_csv(OUT/"03_CANDIDATE_TAXON_LINKAGE"/"PHASE19_CANDIDATE_TAXONOMIC_CONTEXT.csv",index=False)
 metrics={"phase":19,"source_rows_raw":int(n_raw),"unique_occurrence_records_by_gbifID":int(n),"duplicate_gbifID_rows_removed":int(n_raw-n),
 "unique_species_level_taxon_keys":int(unique_taxa["_taxon_key"].nunique()),
 "records_missing_scientificName_pct":round(float((~nonblank(df["scientificName"])).mean()*100),4),
 "records_missing_speciesKey_pct":round(float((~nonblank(df["speciesKey"])).mean()*100),4),
 "records_missing_acceptedTaxonKey_pct":round(float((~nonblank(df["acceptedTaxonKey"])).mean()*100),4),
 "records_missing_family_pct":round(float((~nonblank(df["family"])).mean()*100),4),
 "records_with_taxonomicIssue_pct":round(float(nonblank(df["taxonomicIssue"]).mean()*100),4),
 "records_with_iucn_category_pct":round(float(nonblank(df["iucnRedListCategory"]).mean()*100),4),
 "records_with_basisOfRecord_pct":round(float(nonblank(df["basisOfRecord"]).mean()*100),4),
 "records_with_year_pct":round(float(nonblank(df["year"]).mean()*100),4),
 "candidate_rows":int(len(cand)),"candidate_unique_ids":int(cand["candidate_id"].nunique()),
 "candidate_taxonomic_species_count_median":float(cand["taxonomic_documented_species_count"].median()),
 "candidate_taxon_key_missing_pct_median":float(cand["taxonomic_species_key_missing_pct"].median()),
 "ecological_evidence_scope":"taxonomic metadata audit only; no external species ecology, threat status, habitat preference, or range validation performed",
 "upstream_integrity":upstream}
 (OUT/"04_REPORTS"/"PHASE19_SUMMARY.json").write_text(json.dumps(metrics,indent=2,ensure_ascii=False),encoding="utf-8")
 report=f"""# Phase 19 — Taxonomic and ecological evidence review

**Status:** TAXONOMIC_METADATA_AUDIT_COMPLETE; SPECIES ECOLOGICAL VALIDATION NOT PERFORMED

## Scope
A reproducible review of the established Syria coordinate-filtered GBIF occurrence subset and the 57-candidate taxonomic-context fields from Phase 18. No source occurrence data or previous phase outputs were edited.

## Core counts
- Raw input rows: {n_raw:,}
- Unique GBIF occurrence IDs: {n:,}
- Duplicate GBIF ID rows removed for analysis: {n_raw-n:,}
- Unique species-level taxon keys: {unique_taxa["_taxon_key"].nunique():,}
- Candidate cells carried forward: {len(cand)} (unique IDs: {cand["candidate_id"].nunique()})

## Taxonomic metadata completeness
- Missing scientific name: {metrics["records_missing_scientificName_pct"]}% of records
- Missing species key: {metrics["records_missing_speciesKey_pct"]}%
- Missing accepted taxon key: {metrics["records_missing_acceptedTaxonKey_pct"]}%
- Missing family: {metrics["records_missing_family_pct"]}%
- Records with a taxonomic issue flag: {metrics["records_with_taxonomicIssue_pct"]}%
- Records with a populated IUCN Red List category field: {metrics["records_with_iucn_category_pct"]}%

## Interpretation guardrails
1. GBIF accepted-name and taxon-key fields are supplied metadata, not independent taxonomic adjudication.
2. An empty IUCN category is unknown/not supplied, not Least Concern and not evidence that a taxon is unthreatened.
3. Taxonomic record counts are not abundance, population size, occupancy, or local biodiversity richness.
4. Candidate-level taxonomic breadth is inherited from Phase 18 cell summaries; this phase does not claim a verified species list for each candidate.
5. No species ecology, habitat preference, endemicity, invasiveness, conservation status, or geographic range was independently checked against authoritative sources.
6. No ecological priority ranking or field authorisation is produced.

## Decision
This metadata audit may guide a later evidence-validation queue. Ecological interpretation and conservation-priority assessment remain pending independent authoritative review.
"""
 (OUT/"04_REPORTS"/"PHASE_19_REPORT.md").write_text(report,encoding="utf-8")
 print(json.dumps(metrics,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
