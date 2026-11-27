import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_33_EVIDENCE_TO_SITE_VALIDATION_AUDIT"
PHASES={13:("PHASE_13_SYRIA_PILOT_FIELD_DESIGN","00_CONTROL/PHASE_13_SHA256_MANIFEST.json"),18:("PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS","PHASE_18_SHA256_MANIFEST.json"),20:("PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE","PHASE_20_SHA256_MANIFEST.json"),24:("PHASE_24_REGIONAL_LITERATURE_VERIFICATION","PHASE_24_SHA256_MANIFEST.json"),29:("PHASE_29_TAXONOMIC_DECISION_INTEGRATION","PHASE_29_SHA256_MANIFEST.json"),31:("PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT","PHASE_31_SHA256_MANIFEST.json"),32:("PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER","PHASE_32_SHA256_MANIFEST.json")}
FILES={"candidates":"PHASE_13_SYRIA_PILOT_FIELD_DESIGN/02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv","integrated":"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS/01_INTEGRATED_TABLES/SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv","link_summary":"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv","site_taxa":"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/02_SITE_TAXA/PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv","occurrences":"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv","claims":"PHASE_24_REGIONAL_LITERATURE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE24_SOURCE_EVIDENCE_CLAIMS.csv","site_links":"PHASE_29_TAXONOMIC_DECISION_INTEGRATION/02_SITE_LINKAGE_REASSESSMENT/PHASE29_TAXON_TO_CANDIDATE_SITE_LINKS.csv","site_impact":"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT/02_SITE_LINK_IMPACT/PHASE31_CANDIDATE_SITE_IMPACT_SUMMARY.csv","scope":"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT/03_COUNTRY_SCOPE_AUDIT/PHASE31_CROSS_COUNTRY_EVIDENCE_GUARDRAILS.csv","taxon_decisions":"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER/03_DECISION_REGISTER/PHASE32_AUTHOR_DECISION_REGISTER.csv"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def readcsv(p):
 with p.open(encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def writecsv(p,rows):
 if rows:
  with p.open("w",encoding="utf-8-sig",newline="") as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def audit_manifest(n,folder,manifest):
 base=ROOT/folder;mp=base/manifest
 if not mp.exists():return {"phase":n,"manifest":manifest,"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));ok=0;bad=[]
 for e in es:
  rel=e.get("path",e.get("file","")).replace("\\","/")
  p=(ROOT/rel) if rel.startswith(folder+"/") else (base/rel)
  expected=e.get("sha256",e.get("hash",""));size=e.get("bytes",e.get("size_bytes",p.stat().st_size if p.exists() else -1))
  if not p.is_file():bad.append(rel+":MISSING")
  elif not expected or sha(p)!=expected or p.stat().st_size!=int(size):bad.append(rel+":HASH_OR_SIZE")
  else:ok+=1
 return {"phase":n,"manifest":manifest,"entries":len(es),"verified":ok,"failures":bad}
def nf(v):
 try:return float(v) if v not in ("",None) else None
 except:return None
def main():
 audits=[audit_manifest(n,*v) for n,v in PHASES.items()]
 (OUT/"04_REPORTS/PHASE33_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(audits,indent=2),encoding="utf-8")
 if any(x["failures"] for x in audits):raise SystemExit("BLOCKED: upstream manifest failure")
 D={k:readcsv(ROOT/v) for k,v in FILES.items()}
 candidates={x["candidate_id"]:x for x in D["candidates"]};integrated={x["candidate_id"]:x for x in D["integrated"]}
 links_by_site=defaultdict(list)
 for x in D["site_links"]:links_by_site[x["phase20_candidate_id"]].append(x)
 claims_by_source=defaultdict(list)
 for x in D["claims"]:claims_by_source[x["source_id"]].append(x)
 scope={(x["source_id"],x["source_scientific_name"]):x for x in D["scope"]}
 impact={x["candidate_id"]:x for x in D["site_impact"]};dec={x["source_scientific_name"]:x for x in D["taxon_decisions"]}
 claim_audit=[]
 for link in D["site_links"]:
  claims=claims_by_source.get(link["source_id"],[]);s=scope.get((link["source_id"],link["source_taxon_name"]),{});td=dec.get(link["source_taxon_name"],{})
  for cl in (claims or [None]):
   claim_audit.append({"source_id":link["source_id"],"claim_id":cl["claim_id"] if cl else "","source_taxon_name":link["source_taxon_name"],"source_country_scope":link["source_country_scope"],"source_claim_country_scope":cl["country_scope"] if cl else "NO_PHASE24_CLAIM_ROW","claim_text":cl["claim"] if cl else "No source-level claim row matched","claim_evidence_type":cl["evidence_type"] if cl else "","claim_time_reference":cl["time_reference"] if cl else "","claim_status":cl["claim_status"] if cl else "","claim_caveat":cl["caveat"] if cl else "","candidate_id":link["phase20_candidate_id"],"phase20_taxon_key":link["phase20_taxon_key"],"phase20_occurrence_records":link["phase20_occurrence_records_in_polygon"],"phase20_unique_gbif_ids":link["phase20_unique_gbif_ids"],"link_basis":link["link_basis"],"phase31_country_scope_audit":s.get("phase31_country_scope_audit","NOT_FOUND"),"phase32_author_decision":td.get("author_decision","NOT_FLAGGED_IN_PHASE32"),"interpretation":"Source-level claim is not automatically taxon-specific; GBIF point-in-polygon linkage is not historical source-locality georeferencing or current occupancy."})
 writecsv(OUT/"02_SOURCE_CLAIM_AUDIT/PHASE33_SOURCE_CLAIM_TO_SITE_LINK_AUDIT.csv",claim_audit)
 occ_by_site=defaultdict(list)
 for x in D["occurrences"]:occ_by_site[x["candidate_id"]].append(x)
 taxa_by_site=defaultdict(list)
 for x in readcsv(ROOT/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/02_SITE_TAXA/PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv"):taxa_by_site[x["candidate_id"]].append(x)
 site_rows=[]
 for cid,c in candidates.items():
  o=occ_by_site.get(cid,[]);t=taxa_by_site.get(cid,[]);sl=links_by_site.get(cid,[]);i=integrated.get(cid,{})
  uids={x["gbifID"] for x in o if x["gbifID"]};yrs=[int(float(x["year"])) for x in o if nf(x["year"]) is not None]
  srcs=sorted(set(x["source_id"] for x in sl))
  site_rows.append({"candidate_id":cid,"candidate_role":c["candidate_role"],"cell_id":c["cell_id"],"centroid_lon":c["lon"],"centroid_lat":c["lat"],"environment_stratum":c["environment_stratum"],"phase13_candidate_record_count":c["record_count"],"phase20_point_in_polygon_rows":len(o),"phase20_unique_gbif_ids":len(uids),"phase20_unique_taxon_rows":len(t),"phase20_species_rank_taxa":sum(1 for x in t if x["taxon_rank"]=="SPECIES"),"phase20_higher_or_other_rank_taxa":sum(1 for x in t if x["taxon_rank"] not in ("SPECIES","SUBSPECIES")),"occurrence_rows_with_taxonomic_issue":sum(1 for x in o if x["taxonomicIssue"]),"occurrence_rows_with_coordinate_uncertainty":sum(1 for x in o if nf(x["coordinateUncertaintyInMeters"]) is not None),"occurrence_rows_missing_year":sum(1 for x in o if nf(x["year"]) is None),"occurrence_rows_missing_dataset_name":sum(1 for x in o if not x["datasetName"]),"occurrence_rows_non_species_rank":sum(1 for x in o if x["taxonRank"] not in ("SPECIES","SUBSPECIES")),"distinct_source_taxa_linked":len(set(x["source_taxon_name"] for x in sl)),"source_site_link_rows":len(sl),"distinct_source_ids":len(srcs),"phase24_source_claim_rows_contextualised":sum(len(claims_by_source.get(s,[])) for s in srcs),"phase31_synonym_rows":impact.get(cid,{}).get("phase31_synonym_link_rows",""),"phase31_status_conflict_rows":impact.get(cid,{}).get("phase31_status_conflict_rows",""),"phase31_jordan_source_scope_rows":impact.get(cid,{}).get("phase31_jordan_source_scope_rows",""),"phase18_field_authorisation":i.get("field_authorisation",""),"phase18_permission_status":i.get("permission_status",""),"phase18_safety_status":i.get("safety_status",""),"phase18_spectral_validity_class":i.get("spectral_validity_class",""),"first_occurrence_year":min(yrs) if yrs else "","last_occurrence_year":max(yrs) if yrs else "","site_evidence_interpretation":"Counts describe indexed GBIF records and linkage rows only; not abundance, richness, occupancy, habitat suitability, or site priority."})
 writecsv(OUT/"01_SITE_EVIDENCE_AUDIT/PHASE33_57_SITE_EVIDENCE_LEDGER.csv",site_rows)
 quality=[]
 for cid,items in sorted(occ_by_site.items()):
  for x in items:
   flags=[]
   if not x["year"]:flags.append("YEAR_MISSING")
   if not x["coordinateUncertaintyInMeters"]:flags.append("COORDINATE_UNCERTAINTY_MISSING")
   if x["taxonomicIssue"]:flags.append("GBIF_TAXONOMIC_ISSUE_PRESENT")
   if x["taxonRank"] not in ("SPECIES","SUBSPECIES"):flags.append("NON_SPECIES_RANK")
   if not x["datasetName"]:flags.append("DATASET_NAME_MISSING")
   if x["basisOfRecord"] in ("","OCCURRENCE"):flags.append("BASIS_OF_RECORD_GENERIC_OR_MISSING")
   quality.append({"gbifID":x["gbifID"],"candidate_id":cid,"display_name":x["display_name"],"taxonRank":x["taxonRank"],"taxonomicStatus":x["taxonomicStatus"],"taxonomicIssue":x["taxonomicIssue"],"year":x["year"],"coordinateUncertaintyInMeters":x["coordinateUncertaintyInMeters"],"datasetKey":x["datasetKey"],"datasetName":x["datasetName"],"basisOfRecord":x["basisOfRecord"],"boundary_multi_candidate":x["boundary_multi_candidate"],"quality_flags":";".join(flags),"quality_interpretation":"Flags identify metadata limitations; they do not independently invalidate an occurrence."})
 writecsv(OUT/"03_GBIF_RECORD_QUALITY/PHASE33_GBIF_OCCURRENCE_QUALITY_FLAGS.csv",quality)
 ids=Counter(x["gbifID"] for x in D["occurrences"] if x["gbifID"]);id_sites=defaultdict(set)
 for x in D["occurrences"]:id_sites[x["gbifID"]].add(x["candidate_id"])
 dup={k:v for k,v in id_sites.items() if len(v)>1};occ=D["occurrences"];total=len(occ)
 globalq={"phase20_occurrence_link_rows":total,"unique_gbif_ids":len(ids),"gbif_ids_linked_to_multiple_candidate_polygons":len(dup),"rows_with_missing_year":sum(1 for x in occ if not x["year"]),"rows_with_missing_coordinate_uncertainty":sum(1 for x in occ if not x["coordinateUncertaintyInMeters"]),"rows_with_taxonomic_issue":sum(1 for x in occ if x["taxonomicIssue"]),"rows_not_species_or_subspecies_rank":sum(1 for x in occ if x["taxonRank"] not in ("SPECIES","SUBSPECIES")),"rows_with_missing_dataset_name":sum(1 for x in occ if not x["datasetName"]),"rows_with_generic_or_missing_basis_of_record":sum(1 for x in occ if x["basisOfRecord"] in ("","OCCURRENCE")),"rows_marked_multi_candidate_boundary":sum(1 for x in occ if x["boundary_multi_candidate"].lower()=="true"),"distinct_candidate_sites_with_gbif_links":len(occ_by_site),"phase24_claims":len(D["claims"]),"phase29_taxon_site_links":len(D["site_links"]),"phase32_taxa_pending_author_decision":sum(1 for x in D["taxon_decisions"] if x["author_decision"]=="PENDING_AUTHOR_DECISION"),"caveat":"Phase20 linked-occurrence extract does not include decimalLatitude/decimalLongitude; Phase33 cannot independently recompute the spatial intersection."}
 (OUT/"03_GBIF_RECORD_QUALITY/PHASE33_GLOBAL_GBIF_QUALITY_SUMMARY.json").write_text(json.dumps(globalq,indent=2),encoding="utf-8")
 summary={"phase":33,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS","candidate_sites_audited":len(site_rows),"phase20_occurrence_link_rows":total,"unique_gbif_ids":len(ids),"source_taxon_site_link_rows":len(D["site_links"]),"source_claims_contextualised":len(D["claims"]),"source_claim_to_site_rows":len(claim_audit),"upstream_manifests_verified":len(audits),"upstream_files_verified":sum(x["verified"] for x in audits),"upstream_manifest_failures":0,"key_limitations":["Source-level claims are not automatically taxon-specific; exact source_id joins are contextual only.","GBIF point-in-polygon records do not georeference historical literature localities or prove present occupancy.","Phase20 occurrence extract lacks decimal coordinates, so spatial intersections cannot be independently recomputed.","Occurrence counts are not abundance estimates; repeated records and datasets may be non-independent.","Field authorisation, access permissions and safety remain unresolved/not approved where indicated.","Phase32 taxonomic decisions remain pending; no accepted-name decisions or site links were changed."],"safeguards":["No upstream files modified","All 57 candidate IDs preserved","No priority ranking recalculated","No field approval inferred","No source-country evidence transferred across borders"]}
 (OUT/"04_REPORTS/PHASE33_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
 report=["# Phase 33 — Evidence-to-Site Validation Audit","",f"Status: {summary['status']}",f"Completed UTC: {summary['completed_utc']}","","## Scope","Audited all 57 candidate sites against Phase13 candidate metadata, Phase18 integrated screening, Phase20 GBIF point-in-polygon linkage and occurrence metadata, Phase24 source claims, Phase29 source-taxon/site links, Phase31 country-scope guardrails, and Phase32 pending taxonomic decisions.","","## Main counts",f"- Candidate sites: {len(site_rows)}",f"- Phase20 occurrence-to-polygon rows: {total}",f"- Unique GBIF IDs: {len(ids)}",f"- Phase29 source-taxon/site link rows: {len(D['site_links'])}",f"- Phase24 source-level claims: {len(D['claims'])}",f"- Contextual source-claim/site rows: {len(claim_audit)}",f"- Upstream manifest files verified: {summary['upstream_files_verified']}","","## Occurrence metadata audit"]
 for k,v in globalq.items():
  if isinstance(v,(int,float)):report.append(f"- {k}: {v}")
 report+=["","## Interpretation boundaries","- A source claim was associated with a site only through an exact Phase29 source_id and source-taxon/site link. The claim itself remains source-level and is not presumed to describe every linked taxon.","- GBIF records intersecting a candidate polygon are occurrence evidence in the polygon, not proof of historical source-site location or current occupancy.","- Occurrence counts are not abundance, population size, species richness, or conservation value.","- Phase20 extract does not contain decimal coordinates; spatial linkage geometry could not be independently recomputed here.","- Phase32 author decisions remain pending; this audit makes no taxonomic or site-link changes.","","## Recommended handling","Treat the 57-site ledger as an evidence traceability and metadata-quality audit. Before field selection, require separate checks of source full text, record-level coordinates and uncertainty, access permission, safety, and local expert review. No site is field-authorised by this phase."]
 (OUT/"04_REPORTS/PHASE_33_REPORT.md").write_text("\n".join(report)+"\n",encoding="utf-8")
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_33_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (OUT/"PHASE_33_SHA256_MANIFEST.json").write_text(json.dumps({"phase":33,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"]]
 print(json.dumps({"status":summary["status"],"sites":len(site_rows),"occurrence_rows":total,"unique_gbif_ids":len(ids),"source_site_links":len(D["site_links"]),"claim_site_context_rows":len(claim_audit),"upstream_manifests":len(audits),"upstream_files":summary["upstream_files_verified"],"output_files":len(entries),"hash_failures":bad,"duplicate_gbif_ids_across_sites":len(dup)},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
