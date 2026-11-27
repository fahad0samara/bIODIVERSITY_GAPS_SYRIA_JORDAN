from pathlib import Path
import pandas as pd, geopandas as gpd, numpy as np, json, hashlib, warnings
warnings.filterwarnings("ignore",category=UserWarning)
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"
OCC=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
POLY=ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"02_CANDIDATE_SITES"/"SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
def verify_manifest(folder,manifest_path):
 if not manifest_path.exists(): return {"present":False}
 m=json.loads(manifest_path.read_text(encoding="utf-8-sig")); checks=[]
 for e in m.get("files",[]):
  fp=folder/e["path"]
  checks.append(fp.exists() and fp.stat().st_size==e["bytes"] and sha(fp)==e["sha256"])
 return {"present":True,"entries":len(checks),"failures":sum(not x for x in checks)}
def main():
 for d in ["00_CONTROL","01_SPATIAL_LINKAGE","02_SITE_TAXA","03_QUALITY_FLAGS","04_REPORTS"]: (OUT/d).mkdir(parents=True,exist_ok=True)
 upstream={
 "phase13":verify_manifest(ROOT,ROOT/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"00_CONTROL"/"PHASE_13_SHA256_MANIFEST.json"),
 "phase18":verify_manifest(ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS",ROOT/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"PHASE_18_SHA256_MANIFEST.json"),
 "phase19":verify_manifest(OUT.parent/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW",OUT.parent/"PHASE_19_TAXONOMIC_ECOLOGICAL_EVIDENCE_REVIEW"/"PHASE_19_SHA256_MANIFEST.json")}
 if any(v.get("failures",0)>0 for v in upstream.values()): raise RuntimeError("Upstream manifest verification failed.")
 occ=pd.read_csv(OCC,low_memory=False)
 required=["gbifID","decimalLatitude","decimalLongitude","scientificName","acceptedScientificName","acceptedTaxonKey","speciesKey","taxonKey","taxonRank","taxonomicStatus","taxonomicIssue","iucnRedListCategory","datasetKey","datasetName","basisOfRecord","year","coordinateUncertaintyInMeters"]
 missing=[c for c in required if c not in occ.columns]
 if missing: raise ValueError("Missing occurrence columns: "+str(missing))
 occ["decimalLatitude"]=pd.to_numeric(occ.decimalLatitude,errors="coerce")
 occ["decimalLongitude"]=pd.to_numeric(occ.decimalLongitude,errors="coerce")
 occ=occ[occ.decimalLatitude.between(-90,90)&occ.decimalLongitude.between(-180,180)].copy()
 occ=occ.drop_duplicates(subset=["gbifID"])
 def nonblank(s): return s.notna() & s.astype("string").str.strip().ne("")
 key=occ["acceptedTaxonKey"].astype("string")
 key=key.where(nonblank(key),occ["speciesKey"].astype("string"))
 key=key.where(nonblank(key),occ["taxonKey"].astype("string"))
 key=key.where(nonblank(key),occ["scientificName"].astype("string"))
 occ["_taxon_key"]=key
 occ["_display_name"]=occ["acceptedScientificName"].where(nonblank(occ["acceptedScientificName"]),occ["scientificName"])
 occ["_year"]=pd.to_numeric(occ["year"],errors="coerce")
 sites=gpd.read_file(POLY)
 if sites.crs is None: raise ValueError("Candidate polygons have no CRS.")
 sites=sites[["candidate_id","cell_id","candidate_role","geometry"]].copy()
 sites["candidate_id"]=sites.candidate_id.astype(str)
 points=gpd.GeoDataFrame(occ,geometry=gpd.points_from_xy(occ.decimalLongitude,occ.decimalLatitude),crs="EPSG:4326").to_crs(sites.crs)
 joined=gpd.sjoin(points,sites,how="inner",predicate="intersects")
 pair_dups=int(joined.duplicated(subset=["gbifID","candidate_id"]).sum())
 joined=joined.drop_duplicates(subset=["gbifID","candidate_id"])
 per_point=joined.groupby("gbifID").candidate_id.nunique()
 multi_ids=set(per_point[per_point>1].index)
 joined["boundary_multi_candidate"]=joined.gbifID.isin(multi_ids)
 joined["taxon_key"]=joined["_taxon_key"].astype("string")
 rows=[]
 for (cid,tkey),g in joined.groupby(["candidate_id","taxon_key"],dropna=False):
  first=g.iloc[0]
  issues=sorted({x for val in g.taxonomicIssue.dropna().astype(str) for x in val.split(";") if x.strip()})
  statuses=sorted(set(g.taxonomicStatus.dropna().astype(str)))
  ranks=sorted(set(g.taxonRank.dropna().astype(str)))
  cats=sorted(set(g.iucnRedListCategory.dropna().astype(str)))
  ds=sorted(set(g.datasetName.dropna().astype(str)))
  keys_ok=bool(g.acceptedTaxonKey.notna().any())
  accepted=bool((g.taxonomicStatus=="ACCEPTED").any())
  no_issue=bool(g.taxonomicIssue.isna().all() or g.taxonomicIssue.astype("string").str.strip().eq("").all())
  if keys_ok and accepted and no_issue: confidence="HIGH_METADATA_ONLY"
  elif keys_ok: confidence="MODERATE_METADATA_REVIEW"
  else: confidence="LOW_NAME_OR_RANK_FALLBACK"
  years=pd.to_numeric(g.year,errors="coerce")
  rows.append({"candidate_id":cid,"taxon_key":str(tkey),"taxon_name":first["_display_name"],"species_name_field":first["species"],"genus":first["genus"],"family":first["family"],"order":first["order"],"class":first["class"],"kingdom":first["kingdom"],"taxon_rank":";".join(ranks),"taxonomic_status_values":";".join(statuses),"gbif_iucn_categories":";".join(cats),"occurrence_records_in_polygon":int(len(g)),"unique_gbif_ids":int(g.gbifID.nunique()),"first_record_year":int(years.min()) if years.notna().any() else None,"last_record_year":int(years.max()) if years.notna().any() else None,"dataset_count":int(g.datasetKey.nunique()),"dataset_names":" | ".join(ds[:10]),"taxonomic_issue_flags":";".join(issues),"accepted_taxon_key_present":keys_ok,"accepted_status_present":accepted,"no_taxonomic_issue_flag":no_issue,"taxonomic_metadata_tier":confidence,"iucn_category_is_unverified_gbif_field":True})
 taxa=pd.DataFrame(rows)
 if len(taxa): taxa=taxa.sort_values(["candidate_id","family","genus","taxon_name"],na_position="last")
 taxa.to_csv(OUT/"02_SITE_TAXA"/"PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv",index=False)
 linkcols=["gbifID","candidate_id","cell_id","candidate_role","_taxon_key","_display_name","taxonRank","taxonomicStatus","taxonomicIssue","iucnRedListCategory","datasetKey","datasetName","basisOfRecord","year","coordinateUncertaintyInMeters","boundary_multi_candidate"]
 joined[linkcols].rename(columns={"_taxon_key":"taxon_key","_display_name":"display_name"}).to_csv(OUT/"01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv",index=False)
 site_rows=[]
 for _,s in sites.iterrows():
  g=joined[joined.candidate_id==s.candidate_id]
  t=taxa[taxa.candidate_id==s.candidate_id] if len(taxa) else pd.DataFrame()
  site_rows.append({"candidate_id":s.candidate_id,"cell_id":s.cell_id,"candidate_role":s.candidate_role,"matched_occurrence_records":int(g.gbifID.nunique()),"unique_taxon_keys":int(t.taxon_key.nunique()) if len(t) else 0,"species_rank_taxon_keys":int(t.taxon_rank.astype(str).apply(lambda x: "SPECIES" in x.split(";")).sum()) if len(t) else 0,"families_represented":int(t.family.nunique()) if len(t) else 0,"datasets_represented":int(g.datasetKey.nunique()),"records_with_taxonomic_issue_pct":round(float(g.taxonomicIssue.notna().mean()*100),3) if len(g) else None,"records_with_coordinate_uncertainty_pct":round(float(g.coordinateUncertaintyInMeters.notna().mean()*100),3) if len(g) else None,"records_boundary_multi_candidate":int(g.boundary_multi_candidate.sum()),"evidence_status":"GBIF_POINT_RECORDS_INTERSECT_POLYGON" if len(g) else "NO_GBIF_POINT_RECORD_INTERSECTED_POLYGON"})
 summary=pd.DataFrame(site_rows)
 summary.to_csv(OUT/"01_SPATIAL_LINKAGE/PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv",index=False)
 flags=[]
 for _,r in taxa.iterrows():
  if r["taxonomic_metadata_tier"]!="HIGH_METADATA_ONLY":
   flags.append({"candidate_id":r.candidate_id,"taxon_key":r.taxon_key,"taxon_name":r.taxon_name,"flag":"TAXONOMIC_METADATA_REVIEW","detail":r.taxonomic_metadata_tier+"; "+str(r.taxonomic_issue_flags)})
  if r.gbif_iucn_categories and ("NE" in r.gbif_iucn_categories or "DD" in r.gbif_iucn_categories):
   flags.append({"candidate_id":r.candidate_id,"taxon_key":r.taxon_key,"taxon_name":r.taxon_name,"flag":"IUCN_FIELD_UNCERTAIN_OR_NOT_EVALUATED","detail":r.gbif_iucn_categories})
 pd.DataFrame(flags,columns=["candidate_id","taxon_key","taxon_name","flag","detail"]).to_csv(OUT/"03_QUALITY_FLAGS/PHASE20_TAXONOMIC_REVIEW_FLAGS.csv",index=False)
 matched=int(joined.gbifID.nunique())
 m={"phase":20,"source_occurrence_rows":int(len(occ)),"candidate_polygons":int(len(sites)),"linked_occurrence_polygon_pairs":int(len(joined)),"unique_occurrence_ids_linked":matched,"unique_site_taxon_pairs":int(len(taxa)),"candidate_polygons_with_at_least_one_linked_record":int((summary.matched_occurrence_records>0).sum()),"candidate_polygons_with_no_linked_records":int((summary.matched_occurrence_records==0).sum()),"multi_candidate_boundary_occurrence_ids":len(multi_ids),"duplicate_pairs_removed":pair_dups,"taxon_metadata_review_flags":int((taxa.taxonomic_metadata_tier!="HIGH_METADATA_ONLY").sum()) if len(taxa) else 0,"upstream_integrity":upstream,"interpretation":"A GBIF occurrence point intersects a candidate polygon; historical database evidence only, not confirmation of current occupancy, abundance, habitat use, or field detection.","iucn_caveat":"IUCN categories are unverified GBIF occurrence fields; NE means Not Evaluated and blank means not supplied."}
 (OUT/"04_REPORTS/PHASE20_SUMMARY.json").write_text(json.dumps(m,indent=2,ensure_ascii=False),encoding="utf-8")
 report=f"""# Phase 20 — Site-level taxonomic linkage

**Status:** SPATIAL_LINKAGE_COMPLETE; ECOLOGICAL_OCCUPANCY_NOT_ESTABLISHED

## Method
The Syria coordinate-filtered GBIF occurrence subset was deduplicated by gbifID, converted from WGS84 to the candidate polygon CRS (EPSG:{sites.crs.to_epsg()}), and spatially joined to the 57 candidate polygons using point–polygon intersects. Each candidate–taxon pair is summarized using accepted taxon key, species key, taxon key, then scientific-name fallback. This is a database-record linkage, not a field survey.

## Results
- Input occurrence rows with valid coordinates: {len(occ):,}
- Candidate polygons: {len(sites)}
- Occurrence–polygon links: {len(joined):,}
- Unique occurrence IDs linked: {matched:,}
- Candidate–taxon pairs: {len(taxa):,}
- Candidate polygons with at least one intersecting GBIF record: {int((summary.matched_occurrence_records>0).sum())}
- Candidate polygons with no intersecting GBIF record: {int((summary.matched_occurrence_records==0).sum())}
- Occurrences intersecting multiple candidate polygons (boundary cases): {len(multi_ids)}

## Interpretation
A matched point means only that the published GBIF coordinate intersects the candidate polygon. Coordinate uncertainty, georeferencing, taxonomic identification, historical date, and spatial boundary effects may affect interpretation. Zero matched points does not mean species absence. A matched point does not demonstrate current presence or breeding. Counts are records, not abundance.

## Taxonomic confidence
Metadata tiers describe completeness of GBIF fields only. HIGH_METADATA_ONLY is not an independent taxonomic verification. IUCN fields are not independently checked; NE is Not Evaluated, and blank is not supplied.

## Outputs
- 01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv
- 01_SPATIAL_LINKAGE/PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv
- 02_SITE_TAXA/PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv
- 03_QUALITY_FLAGS/PHASE20_TAXONOMIC_REVIEW_FLAGS.csv
- 04_REPORTS/PHASE20_SUMMARY.json

No ecological suitability score, conservation priority ranking, or field authorisation is produced.
"""
 (OUT/"04_REPORTS/PHASE_20_REPORT.md").write_text(report,encoding="utf-8")
 print(json.dumps(m,indent=2,ensure_ascii=False))
if __name__=="__main__": main()
