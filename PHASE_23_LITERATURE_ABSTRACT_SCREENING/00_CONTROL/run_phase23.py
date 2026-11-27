from pathlib import Path
import pandas as pd,json,hashlib,requests,time,re
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P20=R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE";P21=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE";P22=R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY";O=R/"PHASE_23_LITERATURE_ABSTRACT_SCREENING"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def verify(folder,name):
 m=json.loads((folder/name).read_text(encoding="utf-8"));z=[]
 for x in m["files"]:
  f=folder/x["path"];z.append({"path":x["path"],"pass":f.exists() and sha(f)==x["sha256"] and f.stat().st_size==x["bytes"]})
 return z
before={20:verify(P20,"PHASE_20_SHA256_MANIFEST.json"),21:verify(P21,"PHASE_21_SHA256_MANIFEST.json"),22:verify(P22,"PHASE_22_SHA256_MANIFEST.json")}
if not all(x["pass"] for v in before.values() for x in v):raise RuntimeError("Upstream manifest failure before Phase23")
c=pd.read_csv(P22/"03_LITERATURE_DISCOVERY"/"PHASE22_OPENALEX_TITLE_SEARCH_CANDIDATES.csv",low_memory=False)
c=c.drop_duplicates(["source_taxon_key","openalex_work_id"]).copy()
focal=pd.read_csv(P22/"02_SPECIES_PRIORITIZATION"/"PHASE22_FOCAL_SPECIES_40.csv",low_memory=False)
c=c.merge(focal[["source_taxon_key","site_count","unverified_conservation_leads"]],on="source_taxon_key",how="left")
ids=sorted(c.openalex_work_id.dropna().astype(str).unique())
s=requests.Session();s.headers["User-Agent"]="SyriaJordanBiodiversityResearch/Phase23"
meta={};logs=[]
for i,wid in enumerate(ids,1):
 short=wid.rsplit("/",1)[-1]
 try:
  r=s.get("https://api.openalex.org/works/"+short,timeout=30)
  if r.status_code==429:
   time.sleep(float(r.headers.get("Retry-After","2")));r=s.get("https://api.openalex.org/works/"+short,timeout=30)
  r.raise_for_status();j=r.json()
  inv=j.get("abstract_inverted_index") or {}
  toks=[]
  for token,positions in inv.items():
   for pos in positions:toks.append((int(pos),token))
  abstract=" ".join(t for _,t in sorted(toks))
  best=j.get("best_oa_location") or {};primary=j.get("primary_location") or {}
  loc=best or primary;src0=loc.get("source") or {}
  oa=j.get("open_access") or {}
  meta[wid]={"openalex_work_id":wid,"metadata_status":"FETCHED","title":j.get("title",""),"publication_year":j.get("publication_year"),
   "doi":j.get("doi"),"type":j.get("type"),"abstract_available":bool(abstract),"abstract_word_count":len(abstract.split()),
   "abstract_text_internal":abstract,"is_oa":bool(oa.get("is_oa")),"oa_status":oa.get("oa_status"),
   "best_oa_pdf_url":loc.get("pdf_url"),"best_oa_landing_page_url":loc.get("landing_page_url"),
   "oa_license":loc.get("license"),"journal_or_source":src0.get("display_name"),"openalex_api_url":j.get("id")}
  logs.append({"openalex_work_id":wid,"http_status":r.status_code,"status":"FETCHED","abstract_available":bool(abstract),"is_oa":bool(oa.get("is_oa"))})
 except Exception as e:
  meta[wid]={"openalex_work_id":wid,"metadata_status":"API_ERROR","abstract_text_internal":""}
  logs.append({"openalex_work_id":wid,"http_status":None,"status":"ERROR","error":type(e).__name__+":"+str(e)[:160]})
 time.sleep(.12)
 if i%20==0:print(f"WORK_METADATA {i}/{len(ids)}",flush=True)

region_strong=["Syria","Syrian","Jordan","Jordanian","Levant","Palestine","Palestinian","Israel","Israeli","Lebanon","Lebanese","Iraq","Iraqi"]
region_broad=["Middle East","Eastern Mediterranean","Mediterranean","Anatolia","Türkiye","Turkey"]
eco_terms=["habitat","ecology","distribution","range","breeding","nesting","migration","diet","prey","food","host plant","pollination","vegetation","freshwater","river","stream","wetland","marsh","lake","forest","woodland","steppe","grassland","shrubland","desert","arid","endemic","population","conservation"]
def find_terms(txt,terms):
 low=txt.casefold()
 return sorted([x for x in terms if x.casefold() in low])
out=[]
for _,x in c.iterrows():
 wid=str(x.openalex_work_id);m=meta.get(wid,{})
 ab=m.get("abstract_text_internal","");title=str(m.get("title") or x.get("title") or "")
 name=str(x.focal_scientific_name or "").strip()
 species_in_abs=bool(name and name.casefold() in ab.casefold())
 strong=find_terms(ab+" "+title,region_strong);broad=find_terms(ab+" "+title,region_broad)
 eco=find_terms(ab+" "+title,eco_terms)
 if species_in_abs and strong:cl="ABSTRACT_TAXON_AND_STRONG_REGIONAL_SIGNAL"
 elif species_in_abs and broad:cl="ABSTRACT_TAXON_AND_BROAD_REGIONAL_SIGNAL"
 elif species_in_abs:cl="ABSTRACT_TAXON_NO_REGIONAL_SIGNAL"
 elif strong:cl="REGIONAL_SIGNAL_NO_EXACT_TAXON_IN_ABSTRACT"
 elif broad:cl="BROAD_REGION_SIGNAL_NO_EXACT_TAXON_IN_ABSTRACT"
 elif not ab:cl="NO_ABSTRACT_AVAILABLE"
 else:cl="NO_EXACT_TAXON_OR_REGION_SIGNAL"
 out.append({"source_taxon_key":x.source_taxon_key,"focal_scientific_name":name,"site_count":x.site_count,
 "unverified_conservation_leads":x.unverified_conservation_leads,"openalex_work_id":wid,
 "title":m.get("title",title),"publication_year":m.get("publication_year",x.publication_year),"doi":m.get("doi",x.doi),
 "abstract_available":m.get("abstract_available",False),"abstract_word_count":m.get("abstract_word_count",0),
 "exact_taxon_name_in_title":bool(x.canonical_name_literal_in_title),"exact_taxon_name_in_abstract":species_in_abs,
 "strong_regional_terms_found":";".join(strong),"broad_regional_terms_found":";".join(broad),
 "ecological_topic_terms_found":";".join(eco),"screening_class":cl,"is_oa":m.get("is_oa",False),
 "oa_status":m.get("oa_status"),"oa_license":m.get("oa_license"),"pdf_url":m.get("best_oa_pdf_url"),
 "landing_page_url":m.get("best_oa_landing_page_url"),"journal_or_source":m.get("journal_or_source"),
 "screening_status":"ABSTRACT_SCREEN_AUTOMATED_REQUIRES_HUMAN_FULLTEXT_REVIEW",
 "interpretation":"Keyword and exact-name flags are screening aids only; they do not establish trait validity, current distribution, local occupancy or conservation status."})
res=pd.DataFrame(out)
res.to_csv(O/"02_ABSTRACT_SCREENING"/"PHASE23_ABSTRACT_SCREENING_RESULTS.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(logs).to_csv(O/"01_WORK_METADATA"/"PHASE23_OPENALEX_METADATA_FETCH_LOG.csv",index=False,encoding="utf-8-sig")
# Preserve one row per unique work metadata, without the abstract text.
mdrows=[]
for wid,m in meta.items():
 x={k:v for k,v in m.items() if k!="abstract_text_internal"}
 mdrows.append(x)
pd.DataFrame(mdrows).to_csv(O/"01_WORK_METADATA"/"PHASE23_UNIQUE_WORK_METADATA.csv",index=False,encoding="utf-8-sig")
reg=res[res.screening_class.isin(["ABSTRACT_TAXON_AND_STRONG_REGIONAL_SIGNAL","ABSTRACT_TAXON_AND_BROAD_REGIONAL_SIGNAL"])].copy()
reg.to_csv(O/"03_REGIONAL_EVIDENCE"/"PHASE23_REGIONAL_TAXON_MATCH_CANDIDATES.csv",index=False,encoding="utf-8-sig")
oa=reg[reg.is_oa.astype(bool)&reg.pdf_url.notna()&reg.pdf_url.astype(str).str.startswith("http")].copy()
oa.to_csv(O/"04_OPEN_ACCESS_QUEUE"/"PHASE23_OPEN_ACCESS_FULLTEXT_REVIEW_QUEUE.csv",index=False,encoding="utf-8-sig")
taxsum=res.groupby("source_taxon_key").agg(scientific_name=("focal_scientific_name","first"),candidate_works=("openalex_work_id","nunique"),abstracts_available=("abstract_available","sum"),taxon_abstract_matches=("exact_taxon_name_in_abstract","sum"),strong_regional_candidates=("screening_class",lambda s:int(s.eq("ABSTRACT_TAXON_AND_STRONG_REGIONAL_SIGNAL").sum())),broad_regional_candidates=("screening_class",lambda s:int(s.eq("ABSTRACT_TAXON_AND_BROAD_REGIONAL_SIGNAL").sum())),oa_pdf_candidates=("pdf_url",lambda s:int(s.notna().sum()))).reset_index()
taxsum.to_csv(O/"03_REGIONAL_EVIDENCE"/"PHASE23_TAXON_LEVEL_EVIDENCE_DISCOVERY_SUMMARY.csv",index=False,encoding="utf-8-sig")
after={20:verify(P20,"PHASE_20_SHA256_MANIFEST.json"),21:verify(P21,"PHASE_21_SHA256_MANIFEST.json"),22:verify(P22,"PHASE_22_SHA256_MANIFEST.json")}
if not all(x["pass"] for v in after.values() for x in v):raise RuntimeError("Upstream phase changed during Phase23")
counts=res.screening_class.value_counts().to_dict()
summary={"phase":23,"phase_name":"Literature Abstract Screening and Regional Evidence Triage","created_utc":datetime.now(timezone.utc).isoformat(),"title_candidate_rows":len(c),"unique_openalex_works":len(ids),"metadata_fetch_success":sum(x["status"]=="FETCHED" for x in logs),"metadata_fetch_errors":sum(x["status"]!="FETCHED" for x in logs),"abstracts_available":int(res.abstract_available.sum()),"abstract_taxon_exact_matches":int(res.exact_taxon_name_in_abstract.sum()),"screening_class_counts":{str(k):int(v) for k,v in counts.items()},"regional_taxon_match_candidate_rows":len(reg),"regional_taxon_match_unique_taxa":int(reg.source_taxon_key.nunique()) if len(reg) else 0,"open_access_pdf_review_candidates":len(oa),"taxa_with_any_regional_taxon_match":int(reg.source_taxon_key.nunique()) if len(reg) else 0,"ecological_traits_verified":0,"iucn_assessments_verified":0,"full_text_downloaded":0,"upstream_manifest_entries":{str(k):len(v) for k,v in before.items()},"upstream_manifest_failures_before":{str(k):sum(not x["pass"] for x in v) for k,v in before.items()},"upstream_manifest_failures_after":{str(k):sum(not x["pass"] for x in v) for k,v in after.items()},"status":"PARTIAL_AUTOMATED_ABSTRACT_SCREEN_ONLY","limitations":"OpenAlex abstracts are metadata summaries, not necessarily primary sources. Automated exact-name/region/keyword flags require manual full-text and locality review. Open-access PDF links are queued only; no PDF was downloaded or redistributed. No habitat, diet, range, threat status or site occupancy is asserted."}
(O/"05_REPORTS"/"PHASE23_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 23 — Literature Abstract Screening and Regional Evidence Triage

## Status
{summary['status']}

## Processing
- Phase 22 title candidate rows: {len(c):,}
- Unique OpenAlex works: {len(ids):,}
- Metadata fetches successful: {summary['metadata_fetch_success']:,}; errors: {summary['metadata_fetch_errors']:,}
- Abstracts available: {summary['abstracts_available']:,}
- Exact canonical taxon-name matches in abstract: {summary['abstract_taxon_exact_matches']:,}
- Automated screening classes: {json.dumps(summary['screening_class_counts'],ensure_ascii=False)}
- Regional taxon-match candidate rows: {len(reg):,}; unique taxa: {summary['regional_taxon_match_unique_taxa']:,}
- Open-access PDF links queued for review: {len(oa):,}

## Screening logic
Abstract text was reconstructed from OpenAlex's inverted-index metadata in memory and not stored in the output files. Candidate flags test exact canonical name strings, strong regional terms (Syria, Jordan, Levant, Palestine, Israel, Lebanon, Iraq), broader regional terms (Mediterranean, Eastern Mediterranean, Anatolia, Türkiye/Turkey), and ecological vocabulary. These are triage indicators, not validated findings.

## Evidence restrictions
A work is not accepted as ecological evidence until a reviewer checks the full source, taxonomic identity, study locality, dates, methods and whether the statement is primary evidence. Regional context alone is not proof that the focal taxon occurs in Syria or Jordan. No PDF was downloaded. OA PDF URLs are queued for later licence and source review. No trait or IUCN status was verified.

## Integrity
Upstream manifests verified before and after processing. Phase 20, 21 and 22 outputs were not modified.
"""
(O/"05_REPORTS"/"PHASE_23_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":23,"status":summary["status"],"candidate_rows":len(c),"unique_works":len(ids),"metadata_fetches_complete":len(logs)==len(ids),"metadata_errors":summary["metadata_fetch_errors"],"screening_rows_reconciled":len(res)==len(c),"regional_candidates_reconciled":len(reg),"oa_queue_reconciled":len(oa),"abstract_text_not_persisted":True,"no_fulltext_downloaded":True,"traits_verified":0,"iucn_verified":0,"phase20_unchanged":all(x["pass"] for x in after[20]),"phase21_unchanged":all(x["pass"] for x in after[21]),"phase22_unchanged":all(x["pass"] for x in after[22])}
(O/"00_CONTROL"/"PHASE23_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_23_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_23_SHA256_MANIFEST.json").write_text(json.dumps({"phase":23,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE23_COMPLETE",json.dumps({"status":summary["status"],"unique_works":len(ids),"metadata_errors":summary["metadata_fetch_errors"],"abstracts":summary["abstracts_available"],"taxon_abstract_matches":summary["abstract_taxon_exact_matches"],"regional_candidates":len(reg),"regional_taxa":summary["regional_taxon_match_unique_taxa"],"oa_pdf_queue":len(oa),"phase20_unchanged":qa["phase20_unchanged"],"phase21_unchanged":qa["phase21_unchanged"],"phase22_unchanged":qa["phase22_unchanged"],"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False),flush=True)
