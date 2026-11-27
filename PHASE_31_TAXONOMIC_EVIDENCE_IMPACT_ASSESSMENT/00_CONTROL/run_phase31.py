import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT"
for d in ["01_SOURCE_IMPACT","02_SITE_LINK_IMPACT","03_COUNTRY_SCOPE_AUDIT","04_REPORTS"]:(OUT/d).mkdir(parents=True,exist_ok=True)
PHASES={20:"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE",24:"PHASE_24_REGIONAL_LITERATURE_VERIFICATION",25:"PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION",26:"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION",27:"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION",28:"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION",29:"PHASE_29_TAXONOMIC_DECISION_INTEGRATION",30:"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def audit(n,folder):
 base=ROOT/folder;mp=base/f"PHASE_{n}_SHA256_MANIFEST.json"
 if not mp.exists():return {"phase":n,"manifest_exists":False,"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));bad=[];ok=0
 for e in es:
  p=base/e["path"].replace("\\","/")
  if not p.is_file():bad.append(e["path"]+":MISSING");continue
  if sha(p)!=e["sha256"] or p.stat().st_size!=int(e.get("bytes",e.get("size_bytes",p.stat().st_size))):bad.append(e["path"]+":HASH_OR_SIZE")
  else:ok+=1
 return {"phase":n,"manifest_exists":True,"entries":len(es),"verified":ok,"failures":bad}
def readcsv(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def writecsv(p,rows):
 if rows:
  with p.open("w",encoding="utf-8-sig",newline="") as f:
   w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def norm(s):return " ".join((s or "").lower().split())
def splitids(s):return [x for x in (s or "").split(";") if x]
def main():
 audits=[audit(n,f) for n,f in PHASES.items()]
 (OUT/"04_REPORTS/PHASE31_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(audits,indent=2),encoding="utf-8")
 if any(x["failures"] for x in audits):raise SystemExit("BLOCKED: upstream manifest failure")
 p30=ROOT/"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION/01_LIVE_MATCHES";p29=ROOT/"PHASE_29_TAXONOMIC_DECISION_INTEGRATION"
 reg=readcsv(p30/"PHASE30_COLXR_VS_BACKBONE_REGISTER.csv");scope=readcsv(p30/"PHASE30_SOURCE_SCOPE_CROSSWALK.csv")
 dec=readcsv(p29/"01_INTEGRATED_DECISIONS/PHASE29_INTEGRATED_TAXON_DECISIONS.csv")
 links=readcsv(p29/"02_SITE_LINKAGE_REASSESSMENT/PHASE29_TAXON_TO_CANDIDATE_SITE_LINKS.csv")
 sites=readcsv(p29/"03_SITE_SUMMARY/PHASE29_CANDIDATE_TAXON_OVERLAP_SUMMARY.csv")
 claims=readcsv(ROOT/"PHASE_24_REGIONAL_LITERATURE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE24_SOURCE_EVIDENCE_CLAIMS.csv")
 if (len(reg),len(scope),len(dec),len(links),len(sites),len(claims))!=(29,30,30,32,57,15):
  raise SystemExit(f"Input row count mismatch: register={len(reg)} scope={len(scope)} dec={len(dec)} links={len(links)} sites={len(sites)} claims={len(claims)}")
 rmap={x["source_scientific_name"]:x for x in reg};dmap={(x["source_id"],x["scientific_name_in_source"]):x for x in dec}
 source=[]
 for s in scope:
  n=s["source_scientific_name"];r=rmap[n];d=dmap[(s["source_id"],n)];status=r["col_xr_status"];decision=r["phase30_decision"];cmp=r["cross_taxonomy_comparison"]
  if d["decision_status"]=="REGIONAL_SOURCE_CLAIM_REJECTED_BY_TAXONOMIC_REVISION":impact="PRESERVE_EXISTING_REGIONAL_REJECTION";action="Do not reinstate historical Levant claim; retain 2019 taxonomic revision decision."
  elif decision=="COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW":impact="NONEXACT_OR_HIGHER_RANK_MATCH_REQUIRES_MANUAL_REVIEW";action="Keep no automatic site link; human review of original name, specimen/source and accepted species concept."
  elif cmp=="SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE":impact="CROSS_CHECKLIST_STATUS_CONFLICT";action="Preserve Phase29 decision provisionally; inspect checklist taxon concept and source before any change."
  elif status=="SYNONYM":impact="SYNONYM_ACCEPTED_CONCEPT_CROSSWALK";action="Retain explicit synonym-to-accepted-name mapping; do not replace source wording or infer source locality."
  elif d["site_linkage_status"] in ["GBIF_EXACT_NAME_SITE_LINK","GBIF_ACCEPTED_CONCEPT_SITE_LINK"]:impact="NO_TAXONOMIC_CONFLICT_EXISTING_SITE_LINK";action="No change to Phase20/29 link; retain GBIF-record and occupancy caveats."
  else:impact="NO_SITE_LINK_AND_NO_NEW_TAXONOMIC_CONFLICT";action="No site-link change; retain literature-only or unresolved evidence status."
  src_country=s["source_country_scope"];candidate_ids=splitids(d["phase20_candidate_site_ids"])
  if src_country=="JORDAN" and candidate_ids:country="JORDAN_SOURCE_EVIDENCE_NOT_SYRIAN_SITE_VALIDATION"
  elif src_country in ["LEVANT_INCLUDING_SYRIA_AND_JORDAN","SYRIA_AND_JORDAN_WITHIN_LEVANT"] and candidate_ids:country="BROAD_LEVANT_SCOPE_NOT_COUNTRY_SPECIFIC"
  elif src_country=="SYRIA" and candidate_ids:country="SYRIA_SOURCE_SCOPE_AND_SYRIAN_GBIF_CANDIDATE_LINK_BUT_NOT_LOCALITY_EQUIVALENCE"
  else:country="NO_CROSS_COUNTRY_SITE_LINK_TRANSFER"
  source.append({"source_id":s["source_id"],"source_scientific_name":n,"source_country_scope":src_country,"source_claim_scope":s["claim_scope"],
   "phase29_decision":d["decision_status"],"phase29_site_linkage_status":d["site_linkage_status"],"phase29_candidate_site_ids":d["phase20_candidate_site_ids"],
   "col_xr_usage_key":r["col_xr_usage_key"],"col_xr_canonical_name":r["col_xr_canonical_name"],"col_xr_rank":r["col_xr_rank"],"col_xr_status":status,
   "col_xr_accepted_usage_name":r["col_xr_accepted_usage_name"],"backbone_status":r["backbone_status"],"backbone_accepted_usage_name":r["backbone_accepted_usage_name"],
   "phase30_comparison":cmp,"phase30_decision":decision,"phase31_taxonomic_impact":impact,"phase31_recommended_handling":action,
   "phase31_country_scope_audit":country,"candidate_site_count":len(candidate_ids),
   "evidence_boundary":"Taxonomic reconciliation is not specimen re-identification; candidate GBIF records are not historical source-locality georeferencing or proof of current occupancy."})
 writecsv(OUT/"01_SOURCE_IMPACT/PHASE31_SOURCE_TAXON_IMPACT_REGISTER.csv",source)
 siteout=[]
 for l in links:
  r=rmap[l["source_taxon_name"]]
  if r["col_xr_status"]=="SYNONYM":handling="EXPLICIT_SYNONYM_TO_COLXR_USAGE; RETAIN EXISTING_PHASE29_LINK PENDING AUTHORITY REVIEW"
  elif r["phase30_decision"]=="COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW":handling="NO AUTOMATIC TAXONOMIC PROMOTION; HUMAN REVIEW REQUIRED"
  elif r["cross_taxonomy_comparison"]=="SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE":handling="CHECKLIST STATUS CONFLICT; NO SITE LINK CHANGE"
  else:handling="NO TAXONOMIC CHANGE INDICATED; RETAIN EXISTING PHASE29 LINK"
  siteout.append({**l,"col_xr_usage_key":r["col_xr_usage_key"],"col_xr_canonical_name":r["col_xr_canonical_name"],"col_xr_status":r["col_xr_status"],
   "col_xr_accepted_usage_name":r["col_xr_accepted_usage_name"],"backbone_status":r["backbone_status"],"phase30_decision":r["phase30_decision"],"phase30_comparison":r["cross_taxonomy_comparison"],
   "phase31_linkage_handling":handling,"phase31_scope_warning":"Source-country record and GBIF record inside a Syrian candidate polygon are separate evidence streams; this row does not validate historical source locality or current occupancy."})
 writecsv(OUT/"02_SITE_LINK_IMPACT/PHASE31_EXISTING_SITE_LINK_IMPACT.csv",siteout)
 smap={x["candidate_id"]:x for x in sites};by={}
 for x in siteout:by.setdefault(x["phase20_candidate_id"],[]).append(x)
 site_summary=[]
 for sid,s in smap.items():
  rows=by.get(sid,[])
  site_summary.append({"candidate_id":sid,"phase29_linked_source_taxa_count":s["phase20_linked_historical_source_taxa_count"],
   "phase29_link_rows":s["phase20_gbif_taxon_site_link_rows"],"phase31_reviewed_link_rows":len(rows),
   "phase31_synonym_link_rows":sum(1 for x in rows if x["col_xr_status"]=="SYNONYM"),
   "phase31_nonexact_or_higher_rank_review_rows":sum(1 for x in rows if x["phase30_decision"]=="COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW"),
   "phase31_status_conflict_rows":sum(1 for x in rows if x["phase30_comparison"]=="SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE"),
   "phase31_jordan_source_scope_rows":sum(1 for x in rows if x["source_country_scope"]=="JORDAN"),
   "phase31_candidate_ids_unchanged":True,"interpretation":"Impact audit only. Counts are existing source-taxon/GBIF candidate links, not species richness, abundance, occupancy, or site priority."})
 writecsv(OUT/"02_SITE_LINK_IMPACT/PHASE31_CANDIDATE_SITE_IMPACT_SUMMARY.csv",site_summary)
 country=[x for x in source if x["phase31_country_scope_audit"]!="NO_CROSS_COUNTRY_SITE_LINK_TRANSFER"]
 writecsv(OUT/"03_COUNTRY_SCOPE_AUDIT/PHASE31_CROSS_COUNTRY_EVIDENCE_GUARDRAILS.csv",country)
 def count(field):
  z={}
  for x in source:z[x[field]]=z.get(x[field],0)+1
  return z
 review=sorted(set(x["source_scientific_name"] for x in source if x["phase31_taxonomic_impact"] in ["NONEXACT_OR_HIGHER_RANK_MATCH_REQUIRES_MANUAL_REVIEW","CROSS_CHECKLIST_STATUS_CONFLICT","SYNONYM_ACCEPTED_CONCEPT_CROSSWALK"]))
 linked_sites=sorted(set(x["phase20_candidate_id"] for x in siteout));jordan_linked=[x for x in source if x["source_country_scope"]=="JORDAN" and x["phase29_candidate_site_ids"]]
 summary={"phase":31,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS","source_rows_assessed":len(source),"unique_source_taxa":len(rmap),
  "phase29_decision_rows":len(dec),"existing_site_link_rows_assessed":len(siteout),"candidate_sites_reviewed":len(site_summary),"sites_with_existing_taxon_links":len(linked_sites),
  "cross_country_source_rows":len(country),"jordan_source_rows_linked_to_syrian_gbif_candidate_records":len(jordan_linked),"unique_taxa_flagged_for_human_or_synonym_review":len(review),
  "taxonomic_impact_counts":count("phase31_taxonomic_impact"),"country_scope_counts":count("phase31_country_scope_audit"),
  "synonym_link_rows":sum(1 for x in siteout if x["col_xr_status"]=="SYNONYM"),
  "nonexact_or_higher_rank_existing_site_link_rows":sum(1 for x in siteout if x["phase30_decision"]=="COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW"),
  "status_conflict_existing_site_link_rows":sum(1 for x in siteout if x["phase30_comparison"]=="SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE"),
  "upstream_manifests_verified":len(audits),"upstream_entries_verified":sum(x["verified"] for x in audits),"upstream_manifest_failures":0,
  "safeguards":["No upstream files modified","No source taxon names overwritten","No site IDs, ranks, or priority scores changed","No synonym or variant automatically promoted into a new site link",
   "Jordan and Levant source scope kept separate from Syrian candidate GBIF records","GBIF occurrences do not prove present occupancy or abundance"]}
 (OUT/"04_REPORTS/PHASE31_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
 report="# Phase 31 — Taxonomic Evidence Impact Assessment\n\n"+f"Status: {summary['status']}\n\nCompleted UTC: {summary['completed_utc']}\n\n"
 report+=f"Assessed {len(source)} source rows ({len(rmap)} unique taxa), all {len(siteout)} existing Phase29 taxon/site links and {len(site_summary)} candidate sites. Cross-country evidence rows: {len(country)}. Unique taxa retained for human/synonym review: {len(review)}.\n\n"
 report+="## Taxonomic impact classes\n"+"\n".join(f"- {k}: {v}" for k,v in sorted(summary["taxonomic_impact_counts"].items()))
 report+="\n\n## Site-link impact\n"+f"- Existing links preserved: {len(siteout)} rows across {len(linked_sites)} candidate sites.\n- Synonym-linked rows: {summary['synonym_link_rows']}.\n- Existing linked rows with nonexact/higher-rank COL XR match: {summary['nonexact_or_higher_rank_existing_site_link_rows']}.\n- Existing linked rows with a cross-checklist status conflict: {summary['status_conflict_existing_site_link_rows']}.\n"
 report+="\n## Critical evidence boundary\n- Jordan-source taxa in the historical literature crosswalk may have corresponding GBIF records inside Syrian candidate polygons. These are separate evidence streams; a Syrian GBIF point does not validate a Jordan historical locality or transfer the source claim to Syria.\n- The Levant-wide Lacon revision remains distinct from country-specific records. Lacon graecus remains excluded as confirmed Levant source evidence.\n- Synonym links are crosswalks between names and accepted concepts, not specimen re-identification. Variant and genus-level matches remain unresolved.\n- Candidate site summaries are overlap counts only, not richness, abundance, occupancy, field priority, or permissions.\n"
 report+="\n## Files and non-mutation\n- Phase31 outputs are new, isolated artifacts. Phase20–30 source files, taxonomic decisions, site IDs and priority ranks were not changed.\n- See source impact register, site-link impact table, country-scope guardrail table, upstream audit and SHA-256 manifest.\n"
 (OUT/"04_REPORTS/PHASE_31_REPORT.md").write_text(report,encoding="utf-8")
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_31_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (OUT/"PHASE_31_SHA256_MANIFEST.json").write_text(json.dumps({"phase":31,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
 print(json.dumps({"status":summary["status"],"source_rows":len(source),"unique_taxa":len(rmap),"site_links":len(siteout),"sites":len(site_summary),"cross_country_rows":len(country),
 "jordan_to_syria_source_rows":len(jordan_linked),"review_taxa":len(review),"upstream_manifests":len(audits),"upstream_files":summary["upstream_entries_verified"],
 "output_files":len(entries),"hash_failures":bad,"impact_counts":summary["taxonomic_impact_counts"],"site_linked_sites":len(linked_sites)},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
