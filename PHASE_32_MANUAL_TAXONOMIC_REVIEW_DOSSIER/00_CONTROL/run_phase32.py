import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_32_MANUAL_TAXONOMIC_REVIEW_DOSSIER"
PHASES={20:"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE",24:"PHASE_24_REGIONAL_LITERATURE_VERIFICATION",25:"PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION",26:"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION",27:"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION",28:"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION",29:"PHASE_29_TAXONOMIC_DECISION_INTEGRATION",30:"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION",31:"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def audit(n,folder):
 base=ROOT/folder;mp=base/f"PHASE_{n}_SHA256_MANIFEST.json"
 if not mp.exists():return {"phase":n,"entries":0,"verified":0,"failures":["MISSING_MANIFEST"]}
 m=json.loads(mp.read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));bad=[];ok=0
 for e in es:
  p=base/e["path"].replace("\\","/")
  if not p.is_file():bad.append(e["path"]+":MISSING");continue
  size=e.get("bytes",e.get("size_bytes",p.stat().st_size))
  if sha(p)!=e["sha256"] or p.stat().st_size!=int(size):bad.append(e["path"]+":HASH_OR_SIZE")
  else:ok+=1
 return {"phase":n,"entries":len(es),"verified":ok,"failures":bad}
def readcsv(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
def writecsv(p,rows):
 with p.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
 audits=[audit(n,f) for n,f in PHASES.items()]
 (OUT/"04_REPORTS/PHASE32_UPSTREAM_MANIFEST_AUDIT.json").write_text(json.dumps(audits,indent=2),encoding="utf-8")
 if any(x["failures"] for x in audits):raise SystemExit("BLOCKED: upstream manifest failure; no review outputs written")
 p31=ROOT/"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT/01_SOURCE_IMPACT/PHASE31_SOURCE_TAXON_IMPACT_REGISTER.csv"
 p29=ROOT/"PHASE_29_TAXONOMIC_DECISION_INTEGRATION/01_INTEGRATED_DECISIONS/PHASE29_INTEGRATED_TAXON_DECISIONS.csv"
 p30=ROOT/"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION/01_LIVE_MATCHES/PHASE30_COLXR_VS_BACKBONE_REGISTER.csv"
 impact=readcsv(p31);dec=readcsv(p29);live=readcsv(p30)
 names=["Triturus vittatus","Eumeces schneideri","Coluber nummifer","Pseudepidalea viridis","Pelophylax bedriagae","Laudakia stellio","Cyrtopodion scaber","Trapelus pallidus"]
 notes={
 "Triturus vittatus":("Ommatotriton vittatus","SYNONYM / GENERIC COMBINATION","Amphibian Species of the World 6.2 and ITIS list Ommatotriton vittatus as the current combination; Ommatotriton is treated separately from Triturus. The source form is retained verbatim.","HIGH","Retain source name; add explicit nomenclatural crosswalk to Ommatotriton vittatus. Do not change occurrence rows or infer source locality.","https://amphibiansoftheworld.amnh.org/Amphibia/Caudata/Salamandridae/Pleurodelinae/Ommatotriton/Ommatotriton-vittatus;https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=668409"),
 "Eumeces schneideri":("Eumeces schneiderii","ORTHOGRAPHIC / SPELLING VARIANT","The Reptile Database treats Eumeces schneiderii as the current species name and lists Eumeces schneideri among historical combinations/spellings. This is not evidence that a specimen was re-identified.","HIGH","Preserve source spelling in the literature register; use Eumeces schneiderii only as a controlled search synonym/crosswalk after author approval.","https://reptile-database.reptarium.cz/Eumeces/schneiderii;https://itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1183791"),
 "Coluber nummifer":("Hemorrhois nummifer","DOCUMENTED GENERIC COMBINATION / SYNONYM","ITIS lists Coluber nummifer as an invalid original combination and Hemorrhois nummifer as valid; Reptile Database is cited by ITIS. No Phase20 site link exists for this source taxon.","HIGH","Accept a name crosswalk only; keep historical source name, and do not create a candidate-site link because Phase20 has no matched site.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1083232;https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=1081688"),
 "Pseudepidalea viridis":("Bufotes viridis","GENERIC COMBINATION / SYNONYM","ITIS reports Bufotes viridis as valid and Pseudepidalea viridis as an invalid subsequent combination; NCBI records Pseudepidalea viridis as a homotypic synonym. Phase29 has existing candidate links, but the literature source scope is JORDAN and those Syrian GBIF records are not Jordan locality validation.","HIGH","Crosswalk to Bufotes viridis for taxonomy search; retain source spelling and Jordan scope. Do not describe Syrian candidate records as validation of the Jordan source claim.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=773672;https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=30338"),
 "Pelophylax bedriagae":("Pelophylax ridibundus","CHECKLIST CONCEPT CONFLICT / SYNONYM STATUS","COL XR and ITIS/Amphibian Species of the World 6.2 currently present P. bedriagae as a synonym of P. ridibundus, while the taxonomic literature records a history of separation and disagreement (including Dubois 1992 and later treatment). Treat as a taxon-concept conflict, not a simple spelling change. Source scope is JORDAN; Phase29 has five Syrian GBIF candidate-site links.","MEDIUM","Do not resolve automatically. Keep the source concept and Jordan scope; retain Phase29 links as provisional and request specialist review of the original source's species concept and any specimen evidence before changing accepted concept.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?search_topic=TSN&search_value=775178;https://amphibiansoftheworld.amnh.org/Amphibia/Anura/Ranidae/Pelophylax/Pelophylax-ridibundus;https://cites.org/sites/default/files/documents/COP/20/prop/E-CoP20-Prop-27.pdf"),
 "Laudakia stellio":("Laudakia stellio / Stellagama stellio","GENERIC PLACEMENT / CHECKLIST STATUS CONFLICT","The Reptile Database accepts Laudakia stellio and records Stellagama stellio as a published combination; GBIF Backbone treats Stellagama stellio as the accepted usage while COL XR accepts Laudakia stellio. This is a generic-placement disagreement, not proof of different species. Reptile Database also notes geographic taxonomic changes (including L. vulgaris in Israel), so regional scope must not be inferred from name alone.","MEDIUM","Preserve Laudakia stellio as source name and record both generic combinations. Do not auto-convert Syrian historical claims or candidate links; request herpetologist review of the cited source and regional concept.","https://reptile-database.reptarium.cz/Laudakia/stellio;https://www.ncbi.nlm.nih.gov/Taxonomy/Browser/wwwtax.cgi?id=246551"),
 "Cyrtopodion scaber":("Cyrtopodion scabrum","GRAMMATICAL AGREEMENT / HISTORICAL COMBINATION","The Reptile Database explains Cyrtopodion is neuter and therefore the adjectival epithet is scabrum; it lists Cyrtopodion scaber as a historical combination. ITIS and GBIF/COL treat C. scabrum as accepted. The species name is well supported, but the source's exact specimen identity and locality remain unverified.","HIGH","Retain source form Cyrtopodion scaber verbatim; add C. scabrum as nomenclatural crosswalk for search. No site link exists in Phase20; do not create one.","https://reptile-database.reptarium.cz/Cyrtopodion/scabrum;https://www.itis.gov/servlet/SingleRpt/SingleRpt?print_version=PRT&search_topic=TSN&search_value=208988&source=to_print;https://www.gbif.org/taxon/33ND8"),
 "Trapelus pallidus":("Trapelus mutabilis pallidus OR Trapelus pallidus (concept disputed)","SPECIES VS SUBSPECIES CONCEPT CONFLICT","ITIS's older cited treatment places pallidus under Trapelus mutabilis as a subspecies. RepFocus summarizes competing treatments: some authors recognize T. pallidus as a species, others synonymize or subsume it under T. mutabilis; Wagner et al. 2011 treated the forms as subspecies. Phase30 COL XR returned only the genus Trapelus, so no species-level accepted match was obtained.","MEDIUM-LOW","Keep unresolved and do not substitute T. mutabilis automatically. Need original publication/specimen characters and a current regional expert assessment. No Phase20 site link exists.","https://www.itis.gov/servlet/SingleRpt/SingleRpt?print_version=PRT&search_topic=TSN&search_value=1057318&source=to_print;https://www.repfocus.dk/Trapelus.html;https://www.academia.edu/97052135/Opening_a_box_of_cryptic_taxa_the_first_review_of_the_North_African_desert_lizards_in_the_Trapelus_mutabilis_Merrem_1820_complex_Squamata_Agamidae_with_descriptions_of_new_taxa")
 }
 impacts={x["source_scientific_name"]:x for x in impact}
 decisions={x["scientific_name_in_source"]:x for x in dec}
 live_map={x["source_scientific_name"]:x for x in live}
 register=[];evidence=[]
 for n in names:
  x=impacts[n];d=decisions[n];l=live_map[n];proposed,kind,review,conf,rec,urls=notes[n]
  register.append({"source_scientific_name":n,"source_id":x["source_id"],"source_country_scope":x["source_country_scope"],"source_claim_scope":x["source_claim_scope"],
   "phase29_decision":d["decision_status"],"phase29_site_linkage_status":d["site_linkage_status"],"phase29_candidate_site_ids":d["phase20_candidate_site_ids"],
   "phase30_colxr_usage_key":l["col_xr_usage_key"],"phase30_colxr_canonical_name":l["col_xr_canonical_name"],"phase30_colxr_rank":l["col_xr_rank"],
   "phase30_colxr_status":l["col_xr_status"],"phase30_backbone_status":l["backbone_status"],"phase30_comparison":l["cross_taxonomy_comparison"],
   "review_issue_class":kind,"proposed_taxonomic_crosswalk_not_adopted":proposed,"manual_evidence_assessment":review,"evidence_confidence":conf,
   "recommended_handling":rec,"author_decision":"PENDING_AUTHOR_DECISION","site_link_change_authorized":"NO","specimen_reidentification":"NOT_PERFORMED",
   "geographic_scope_warning":"Taxonomic name reconciliation does not validate a historical locality or transfer source-country evidence to another country.",
   "external_authority_urls":urls})
  evidence.append({"source_scientific_name":n,"authority_summary":review,"confidence":conf,"source_urls":urls,
   "source_status":"Web review conducted 2026-11-26; authority pages/database versions must be cited with access date in any publication."})
 writecsv(OUT/"01_TAXON_REVIEW/PHASE32_EIGHT_TAXON_REVIEW_REGISTER.csv",register)
 writecsv(OUT/"02_SOURCE_AUTHORITY_EVIDENCE/PHASE32_AUTHORITY_EVIDENCE_INDEX.csv",evidence)
 # Author-controlled decision sheet: deliberately leaves all decisions blank/pending.
 decisionsheet=[]
 for x in register:
  decisionsheet.append({"source_scientific_name":x["source_scientific_name"],"proposed_crosswalk_not_adopted":x["proposed_taxonomic_crosswalk_not_adopted"],
   "recommended_handling":x["recommended_handling"],"author_decision_options":"ACCEPT_CROSSWALK; RETAIN_SOURCE_NAME_ONLY; REQUEST_SPECIALIST_REVIEW; REJECT_PROPOSAL",
   "author_decision":"PENDING_AUTHOR_DECISION","notes_from_author":"","authorize_site_link_change":"NO"})
 writecsv(OUT/"03_DECISION_REGISTER/PHASE32_AUTHOR_DECISION_REGISTER.csv",decisionsheet)
 summary={"phase":32,"completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS",
  "taxa_reviewed":len(register),"source_rows_reviewed":len(register),"upstream_manifests_verified":len(audits),
  "upstream_entries_verified":sum(x["verified"] for x in audits),"upstream_manifest_failures":0,
  "author_decisions_pending":len(register),"site_link_changes_authorized":0,"specimens_reidentified":0,
  "taxon_issue_classes":{k:sum(1 for x in register if x["review_issue_class"]==k) for k in sorted(set(x["review_issue_class"] for x in register))},
  "country_scope_counts":{k:sum(1 for x in register if x["source_country_scope"]==k) for k in sorted(set(x["source_country_scope"] for x in register))},
  "critical_findings":["P. bedriagae remains a taxon-concept conflict between checklists/literature; no automatic synonym promotion.",
   "L. stellio vs Stellagama stellio is a generic-placement conflict; preserve original source usage.",
   "T. pallidus has species/subspecies disagreement and COL XR supplied genus-level result only.",
   "C. scaber to C. scabrum is supported as grammatical agreement in neuter genus Cyrtopodion, but does not identify a specimen.",
   "Jordan source claims linked to Syrian candidate GBIF records remain geographically separate evidence streams."],
  "safeguards":["No upstream file modified","No raw source scientific name overwritten","No occurrence or site linkage changed","No specimen re-identification claimed","All author decisions remain pending","No current occupancy or abundance inference"]}
 (OUT/"04_REPORTS/PHASE32_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
 report="# Phase 32 — Manual Taxonomic Review Dossier\n\n"
 report+=f"Status: {summary['status']}\n\nCompleted UTC: {summary['completed_utc']}\n\n"
 report+="## Scope\nEight names flagged in Phase31 were reviewed against taxonomic authority pages and checklist evidence. Source spellings and source-country scope are retained. No upstream occurrence records, site IDs, site rankings or taxonomic decisions were changed.\n\n"
 report+="## Review outcomes\n"
 for x in register:report+=f"\n### {x['source_scientific_name']}\n- Issue: {x['review_issue_class']}\n- Proposed crosswalk (not adopted): {x['proposed_taxonomic_crosswalk_not_adopted']}\n- Assessment: {x['manual_evidence_assessment']}\n- Recommendation: {x['recommended_handling']}\n- Phase29 linkage: {x['phase29_site_linkage_status']} — {x['phase29_candidate_site_ids'] or 'no candidate sites'}\n- Author decision: PENDING\n- Sources: {x['external_authority_urls']}\n"
 report+="\n## Author decision gate\nAll eight rows remain PENDING_AUTHOR_DECISION. The decision register provides explicit options. No site-link change is authorized by this dossier.\n\n"
 report+="## Evidence limitations\n- Taxonomic databases may differ in taxon concepts, generic combinations, and update cycles.\n- Name equivalence is not specimen re-identification and cannot establish a historical locality.\n- GBIF occurrence points inside Syrian candidate polygons are distinct from Jordan-source literature records; do not merge their geographic meaning.\n- Trapelus pallidus and Pelophylax bedriagae require specialist review of original source concepts before any accepted-name decision.\n"
 (OUT/"04_REPORTS/PHASE_32_REPORT.md").write_text(report,encoding="utf-8")
 entries=[]
 for p in sorted(OUT.rglob("*")):
  if p.is_file() and p.name!="PHASE_32_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
 (OUT/"PHASE_32_SHA256_MANIFEST.json").write_text(json.dumps({"phase":32,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
 bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
 print(json.dumps({"status":summary["status"],"taxa_reviewed":len(register),"upstream_manifests":len(audits),"upstream_files":summary["upstream_entries_verified"],
 "output_files":len(entries),"hash_failures":bad,"author_decisions_pending":len(register),"site_link_changes":0},ensure_ascii=False),flush=True)
if __name__=="__main__":main()
