from pathlib import Path
import pandas as pd, json, hashlib, requests, time, math
from datetime import datetime,timezone
from urllib.parse import quote_plus
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P20=R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"
P21=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE"
O=R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def check_manifest(folder,name):
 m=json.loads((folder/name).read_text(encoding="utf-8"))
 out=[]
 for x in m["files"]:
  f=folder/x["path"];out.append({"path":x["path"],"pass":f.exists() and sha(f)==x["sha256"] and f.stat().st_size==x["bytes"]})
 return out
p20_before=check_manifest(P20,"PHASE_20_SHA256_MANIFEST.json")
p21_before=check_manifest(P21,"PHASE_21_SHA256_MANIFEST.json")
if not all(x["pass"] for x in p20_before+p21_before):raise RuntimeError("Upstream manifest failure before Phase22")

tax=pd.read_csv(P21/"01_TAXONOMY"/"PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv",low_memory=False)
tax["site_count"]=pd.to_numeric(tax.site_count,errors="coerce").fillna(0).astype(int)
tax["linked_occurrence_record_count_sum"]=pd.to_numeric(tax.linked_occurrence_record_count_sum,errors="coerce").fillna(0).astype(int)
tax["colxr_rank"]=tax.colxr_rank.fillna("").astype(str)
tax["gbif_iucn_field_values_unverified"]=tax.gbif_iucn_field_values_unverified.fillna("").astype(str)
tax["colxr_match_status"]=tax.colxr_match_status.fillna("MISSING").astype(str)
tax["unverified_conservation_leads"]=tax.gbif_iucn_field_values_unverified.apply(lambda s: sorted(set(x.strip() for x in s.split(";") if x.strip() in {"CR","EN","VU","NT","DD"})))
tax["has_unverified_threat_lead"]=tax.unverified_conservation_leads.apply(bool)
tax["is_species_rank"]=tax.colxr_rank.eq("SPECIES")
# Score is for literature-review ordering only; not an ecological or conservation priority.
w={"CR":50,"EN":40,"VU":30,"NT":20,"DD":10}
tax["unverified_lead_score"]=tax.unverified_conservation_leads.apply(lambda xs:max([w[x] for x in xs],default=0))
tax["literature_discovery_score"]=tax["unverified_lead_score"]+tax["site_count"].clip(upper=15)*2+(tax["linked_occurrence_record_count_sum"].clip(upper=100)/10)
tax["review_scope"]=tax.apply(lambda r:"SPECIES_LEVEL" if r["is_species_rank"] else "NON_SPECIES_RANK_REQUIRES_TAXONOMIC_DECISION",axis=1)
tax["priority_interpretation"]="Literature discovery order only; GBIF category leads unverified and score is not a site/species conservation priority."
species=tax[tax.is_species_rank].copy()
species=species.sort_values(["literature_discovery_score","site_count","linked_occurrence_record_count_sum"],ascending=False)
species.insert(0,"literature_discovery_rank",range(1,len(species)+1))
species.to_csv(O/"02_SPECIES_PRIORITIZATION"/"PHASE22_ALL_SPECIES_LITERATURE_QUEUE.csv",index=False,encoding="utf-8-sig")
unresolved=tax[~tax.colxr_match_status.eq("MATCHED")].copy()
unresolved["review_reason"]=unresolved.apply(lambda r:
 "No COL XR match" if r.colxr_match_status=="NO_MATCH" else
 "Synonym relationship requires accepted-name/synonym review" if r.colxr_match_status=="SYNONYM_MATCH_REVIEW" else
 "Higher-rank/fuzzy/unranked or other non-direct match; do not infer species identity",axis=1)
unresolved.to_csv(O/"01_TAXONOMY_REVIEW"/"PHASE22_TAXONOMIC_REVIEW_QUEUE.csv",index=False,encoding="utf-8-sig")

# Include all explicit CR/EN/VU/NT/DD leads plus the most widely represented species, capped at 40 for bounded literature discovery.
lead=species[species.has_unverified_threat_lead].copy()
selected=pd.concat([lead,species[~species.source_taxon_key.isin(lead.source_taxon_key)].head(max(0,40-len(lead)))],ignore_index=True)
selected=selected.drop_duplicates("source_taxon_key").head(40)
selected.to_csv(O/"02_SPECIES_PRIORITIZATION"/"PHASE22_FOCAL_SPECIES_40.csv",index=False,encoding="utf-8-sig")

sources=[
["Plants","Plantae","Plants of the World Online (POWO)","https://powo.science.kew.org/","Taxonomy, synonymy, native range and distribution notes","Use accepted-name page and cited regional floras; cultivated/naturalised status must be distinguished."],
["Plants","Plantae","World Flora Online","https://www.worldfloraonline.org/","Taxonomic backbone and plant names","Taxonomic cross-check; not a substitute for regional occurrence evidence."],
["Birds","Aves","BirdLife International DataZone","https://datazone.birdlife.org/","Species factsheets, global range and conservation information","Range polygons are generalized and do not confirm site occupancy."],
["Birds","Aves","IOC World Bird List","https://www.worldbirdnames.org/","Bird nomenclature and taxonomy","Taxonomic authority; not a habitat suitability or local status source."],
["Mammals","Mammalia","Mammal Diversity Database","https://www.mammaldiversity.org/","Mammal taxonomy and nomenclature","Taxonomy reference; pair with regional mammal literature and IUCN assessment."],
["Reptiles","Reptilia","The Reptile Database","https://reptile-database.org/","Reptile taxonomy, synonymy and distribution references","Check species-level distribution and source citations; distribution may be broad."],
["Amphibians","Amphibia","Amphibian Species of the World","https://amphibiansoftheworld.amnh.org/","Amphibian taxonomy and nomenclature","Pair with AmphibiaWeb/IUCN and regional literature."],
["Amphibians","Amphibia","AmphibiaWeb","https://amphibiaweb.org/","Species accounts, ecology and distribution","Account-level information needs citation and regional applicability review."],
["Fishes","Teleostei","Eschmeyer's Catalog of Fishes","https://researcharchive.calacademy.org/research/ichthyology/catalog/fishcatmain.asp","Fish taxonomy and nomenclature","Taxonomy source; separate freshwater/introduced status and basin occurrence."],
["Fishes","Teleostei","FishBase","https://www.fishbase.se/","Fish ecology, habitat, biology and distribution","Check native/introduced range and source references; not all data are basin-specific."],
["Aquatic invertebrates","Gastropoda;Bivalvia;Malacostraca","MolluscaBase / WoRMS","https://www.marinespecies.org/","Aquatic taxonomic nomenclature and marine/brackish records","WoRMS is marine-focused; use MolluscaBase or freshwater specialist sources for inland taxa."],
["Fungi","Fungi","Index Fungorum / Species Fungorum","https://www.indexfungorum.org/","Fungal names and nomenclature","Taxonomic only; ecological claims require primary mycological sources."],
["Spiders","Araneae","World Spider Catalog","https://wsc.nmbe.ch/","Spider taxonomy and literature references","Use cited primary literature for habitat and regional distribution."],
["Scorpions and other arthropods","Arachnida;Insecta","GBIF COL XR plus specialist order/family revisions","https://www.gbif.org/","Initial taxonomy discovery and occurrence references","No single universal ecology source; review specialist taxonomic literature."],
["All assessed groups","All","IUCN Red List spatial data and assessments","https://www.iucnredlist.org/","Global assessment category, rationale, habitat, threats and mapped range","API requires token; spatial data have licensing conditions and generalized-range limitations."],
["Cross-taxa literature","All","OpenAlex Works API","https://api.openalex.org/works","Discovery of scientific literature metadata","Search hits are candidates only; inspect full text, locality, methods and primary references before extracting traits."]
]
pd.DataFrame(sources,columns=["taxonomic_group","class_or_kingdom","authority_or_resource","url","evidence_role","limitations_and_review_rules"]).to_csv(O/"04_SOURCE_FRAMEWORK"/"PHASE22_AUTHORITATIVE_SOURCE_MATRIX.csv",index=False,encoding="utf-8-sig")

# Bounded OpenAlex literature discovery for the 40 focal species. Search results are metadata leads only.
api="https://api.openalex.org/works"
sess=requests.Session();sess.headers.update({"User-Agent":"SyriaJordanBiodiversityResearch/Phase22 (mailto:research@example.org)"})
lit=[];logs=[]
for i,r in enumerate(selected.to_dict("records"),1):
 name=str(r.get("colxr_canonical_name") or r.get("source_taxon_name") or "").strip()
 q=f'"{name}" ecology habitat distribution Syria Jordan Levant'
 params={"search":q,"per-page":5,"select":"id,doi,title,publication_year,authorships,primary_location,type"}
 try:
  resp=sess.get(api,params=params,timeout=35)
  if resp.status_code==429:
   time.sleep(float(resp.headers.get("Retry-After","2")))
   resp=sess.get(api,params=params,timeout=35)
  resp.raise_for_status();j=resp.json()
  results=j.get("results",[])
  logs.append({"source_taxon_key":r["source_taxon_key"],"scientific_name":name,"query":q,"http_status":resp.status_code,"total_hits_reported":(j.get("meta") or {}).get("count",0),"returned":len(results),"query_cost_usd":(j.get("meta") or {}).get("cost_usd",None),"status":"QUERIED"})
  for w0 in results:
   auth=[]
   for a in (w0.get("authorships") or [])[:5]:
    an=(a.get("author") or {}).get("display_name")
    if an:auth.append(an)
   loc=w0.get("primary_location") or {};src0=loc.get("source") or {}
   title=w0.get("title") or ""
   lit.append({"source_taxon_key":r["source_taxon_key"],"focal_scientific_name":name,"site_count":r["site_count"],"linked_occurrence_record_count_sum":r["linked_occurrence_record_count_sum"],"unverified_conservation_leads":";".join(r["unverified_conservation_leads"]),"openalex_work_id":w0.get("id"),"title":title,"publication_year":w0.get("publication_year"),"doi":w0.get("doi"),"authors_first5":"; ".join(auth),"journal_or_source":src0.get("display_name"),"landing_page_url":loc.get("landing_page_url"),"exact_canonical_name_in_title":name.casefold() in title.casefold(),"evidence_status":"LITERATURE_CANDIDATE_NOT_SCREENED","review_note":"Metadata search hit only; verify full text, taxon identity, geography and whether evidence is primary before extracting ecological traits."})
 except Exception as e:
  logs.append({"source_taxon_key":r["source_taxon_key"],"scientific_name":name,"query":q,"http_status":None,"total_hits_reported":None,"returned":0,"query_cost_usd":None,"status":"ERROR","error":type(e).__name__+":"+str(e)[:180]})
 time.sleep(0.15)
 if i%10==0:print(f"OPENALEX_DISCOVERY {i}/{len(selected)}",flush=True)

pd.DataFrame(lit).to_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_LITERATURE_CANDIDATES.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(logs).to_csv(O/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_QUERY_LOG.csv",index=False,encoding="utf-8-sig")
after20=check_manifest(P20,"PHASE_20_SHA256_MANIFEST.json")
after21=check_manifest(P21,"PHASE_21_SHA256_MANIFEST.json")
if not all(x["pass"] for x in after20+after21):raise RuntimeError("Upstream files changed during Phase22")

sum0={"phase":22,"phase_name":"Ecological Evidence Discovery and Regional Source Framework","created_utc":datetime.now(timezone.utc).isoformat(),"phase20_manifest_entries_before_after":[len(p20_before),len(after20)],"phase21_manifest_entries_before_after":[len(p21_before),len(after21)],"phase20_failures_before_after":[sum(not x["pass"] for x in p20_before),sum(not x["pass"] for x in after20)],"phase21_failures_before_after":[sum(not x["pass"] for x in p21_before),sum(not x["pass"] for x in after21)],"unique_taxa_input":len(tax),"species_rank_taxa":len(species),"nonmatched_taxa_in_review_queue":len(unresolved),"focal_species_selected":len(selected),"focal_species_with_unverified_conservation_leads":int(selected.has_unverified_threat_lead.sum()),"openalex_queries_attempted":len(logs),"openalex_queries_succeeded":sum(x["status"]=="QUERIED" for x in logs),"openalex_queries_failed":sum(x["status"]!="QUERIED" for x in logs),"literature_candidate_rows":len(lit),"literature_hits_with_exact_canonical_name_in_title":sum(x["exact_canonical_name_in_title"] for x in lit),"ecological_traits_independently_verified":0,"iucn_assessments_independently_verified":0,"status":"PARTIAL_EVIDENCE_DISCOVERY_ONLY","interpretation":"This phase produces a transparent literature-discovery queue and group-specific source framework. OpenAlex metadata hits are not ecological evidence until full-text and geographic relevance are screened. GBIF IUCN category values remain unverified leads. No site/species priority or field approval is inferred."}
(O/"05_REPORTS"/"PHASE22_SUMMARY.json").write_text(json.dumps(sum0,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 22 — Ecological Evidence Discovery and Regional Source Framework

## Status
{sum0['status']}

## Purpose
Build a reproducible discovery workflow for ecological, distributional and conservation evidence without converting occurrence counts or unverified GBIF category strings into ecological conclusions.

## Taxonomic scope
- COL XR taxa carried forward: {len(tax):,}
- Species-rank taxa: {len(species):,}
- Non-direct COL XR matches placed in taxonomic review queue: {len(unresolved):,}
- Focal species selected for bounded literature discovery: {len(selected):,}
- Focal taxa carrying unverified CR/EN/VU/NT/DD GBIF field leads: {int(selected.has_unverified_threat_lead.sum()):,}

## Literature discovery
OpenAlex queries attempted: {len(logs)}; successful: {sum(x['status']=='QUERIED' for x in logs)}; failed: {sum(x['status']!='QUERIED' for x in logs)}. Candidate work records: {len(lit):,}; exact canonical-name title matches: {sum(x['exact_canonical_name_in_title'] for x in lit):,}. These are bibliographic discovery hits only. They have not been read or screened for taxonomic identity, Syria/Jordan/Levant relevance, methods, or trait validity. No habitat/diet/reproduction/range trait is independently verified by this phase.

## Source framework
A taxon-group source matrix maps plants, birds, mammals, reptiles, amphibians, fishes, aquatic invertebrates, fungi, spiders, and other arthropods to relevant specialist taxonomic or ecological resources. The matrix records limitations and directs reviewers to primary references. IUCN API and spatial data are not queried/downloaded in this phase; API access requires a token and spatial data use has specific conditions.

## Priority-score interpretation
The literature-discovery score orders review effort only. It uses site-count and occurrence-record coverage plus GBIF conservation-category strings as unverified leads. It is not a biodiversity, rarity, extinction-risk, habitat-suitability, or field-site priority score.

## Integrity
Phase 20 manifest: {len(p20_before)} entries before and after; failures {sum(not x['pass'] for x in p20_before)} / {sum(not x['pass'] for x in after20)}.
Phase 21 manifest: {len(p21_before)} entries before and after; failures {sum(not x['pass'] for x in p21_before)} / {sum(not x['pass'] for x in after21)}.
"""
(O/"05_REPORTS"/"PHASE_22_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":22,"status":sum0["status"],"species_queue_unique_keys":int(species.source_taxon_key.nunique()),"review_queue_unique_keys":int(unresolved.source_taxon_key.nunique()),"focal_species_unique_keys":int(selected.source_taxon_key.nunique()),"literature_rows":len(lit),"query_log_rows":len(logs),"all_literature_rows_labeled_unscreened":bool(all(x["evidence_status"]=="LITERATURE_CANDIDATE_NOT_SCREENED" for x in lit)),"ecological_traits_verified":0,"iucn_verified":0,"phase20_unchanged":all(x["pass"] for x in after20),"phase21_unchanged":all(x["pass"] for x in after21)}
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
valid=all(sha(O[x["path"]])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE22_COMPLETE",json.dumps({"status":sum0["status"],"species_rank_taxa":len(species),"review_queue":len(unresolved),"focal_species":len(selected),"focal_with_unverified_threat_leads":int(selected.has_unverified_threat_lead.sum()),"openalex_success":sum(x["status"]=="QUERIED" for x in logs),"openalex_errors":sum(x["status"]!="QUERIED" for x in logs),"literature_candidates":len(lit),"exact_name_title_hits":sum(x["exact_canonical_name_in_title"] for x in lit),"phase20_unchanged":qa["phase20_unchanged"],"phase21_unchanged":qa["phase21_unchanged"],"manifest_entries":len(files),"manifest_valid":valid},ensure_ascii=False),flush=True)
