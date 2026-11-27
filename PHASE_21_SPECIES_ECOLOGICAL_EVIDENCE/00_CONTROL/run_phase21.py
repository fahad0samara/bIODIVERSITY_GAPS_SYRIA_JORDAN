from pathlib import Path
import pandas as pd,json,hashlib,time,requests
from concurrent.futures import ThreadPoolExecutor,as_completed
from datetime import datetime,timezone
from threading import local
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); P=R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"; O=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
m=json.loads((P/"PHASE_20_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
def verify():
 return [{"path":x["path"],"pass":(P/x["path"]).exists() and sha(P/x["path"])==x["sha256"]} for x in m["files"]]
before=verify()
if not all(x["pass"] for x in before):raise RuntimeError("Phase20 baseline manifest failure")
d=pd.read_csv(P/"02_SITE_TAXA"/"PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv",low_memory=False)
d["taxon_key"]=d.taxon_key.astype(str);d["occurrence_records_in_polygon"]=pd.to_numeric(d.occurrence_records_in_polygon,errors="coerce").fillna(0)
def uj(s):return ";".join(sorted({str(v).strip() for v in s.dropna() if str(v).strip() and str(v).lower()!="nan"}))
rows=[]
for k,g in d.groupby("taxon_key"):
 rows.append({"source_taxon_key":k,"source_taxon_name":g.taxon_name.dropna().iloc[0] if g.taxon_name.notna().any() else "",
 "source_taxon_rank_values":uj(g.taxon_rank),"source_kingdom_values":uj(g.kingdom),"source_family_values":uj(g.family),
 "site_count":g.candidate_id.nunique(),"site_taxon_pair_count":len(g),"linked_occurrence_record_count_sum":int(g.occurrence_records_in_polygon.sum()),
 "first_record_year_min":pd.to_numeric(g.first_record_year,errors="coerce").min(),"last_record_year_max":pd.to_numeric(g.last_record_year,errors="coerce").max(),
 "gbif_iucn_field_values_unverified":uj(g.gbif_iucn_categories),"occurrence_taxonomic_status_values":uj(g.taxonomic_status_values),"taxonomic_issue_flags":uj(g.taxonomic_issue_flags)})
t=pd.DataFrame(rows)
COL="7ddf754f-d193-4cc9-b351-99906754a03b";API="https://api.gbif.org/v2/species/match";tls=local()
def sess():
 if not hasattr(tls,"s"):tls.s=requests.Session();tls.s.headers["User-Agent"]="SyriaJordanBiodiversityResearch-Phase21"
 return tls.s
def match(x):
 k=x["source_taxon_key"];n=str(x["source_taxon_name"] or "").strip()
 if not n:return {"source_taxon_key":k,"colxr_match_status":"NO_SOURCE_NAME"}
 err="API retries exhausted"
 for a in range(4):
  try:
   z=sess().get(API,params={"scientificName":n,"checklistKey":COL},timeout=30)
   if z.status_code==429 or z.status_code>=500:time.sleep(2**a*1.5);continue
   z.raise_for_status();j=z.json();u=j.get("usage") or {};q=j.get("diagnostics") or {};c={str(y.get("rank","")).lower():y.get("name","") for y in j.get("classification",[])}
   mt=q.get("matchType","");st="MATCHED" if u else "NO_MATCH"
   if mt in ("FUZZY","HIGHERRANK") or (u and u.get("rank") not in ("SPECIES","SUBSPECIES","VARIETY","FORM")):st="REVIEW_MATCH"
   if u and u.get("status")=="SYNONYM":st="SYNONYM_MATCH_REVIEW"
   return {"source_taxon_key":k,"colxr_match_status":st,"colxr_match_type":mt,"colxr_confidence":q.get("confidence"),"colxr_usage_key":u.get("key",""),"colxr_match_name":u.get("name",""),"colxr_canonical_name":u.get("canonicalName",""),"colxr_rank":u.get("rank",""),"colxr_taxonomic_status":u.get("status",""),"colxr_kingdom":c.get("kingdom",""),"colxr_phylum":c.get("phylum",""),"colxr_class":c.get("class",""),"colxr_order":c.get("order",""),"colxr_family":c.get("family",""),"colxr_genus":c.get("genus",""),"colxr_species":c.get("species",""),"colxr_match_note":q.get("note","")}
  except Exception as e:err=type(e).__name__+":"+str(e)[:160];time.sleep(2**a*1.2)
 return {"source_taxon_key":k,"colxr_match_status":"API_ERROR","colxr_match_note":err}
mm=[]
with ThreadPoolExecutor(max_workers=3) as pool:
 fs=[pool.submit(match,x) for x in t.to_dict("records")]
 for i,f in enumerate(as_completed(fs),1):
  mm.append(f.result())
  if i%100==0:print(f"COLXR {i}/{len(fs)}",flush=True)
md=pd.DataFrame(mm);t=t.merge(md,on="source_taxon_key",how="left")
t.to_csv(O/"01_TAXONOMY"/"PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv",index=False,encoding="utf-8-sig")
s=d.merge(md.rename(columns={"source_taxon_key":"taxon_key"}),on="taxon_key",how="left")
s.to_csv(O/"03_SITE_EVIDENCE"/"PHASE21_SITE_TAXON_EVIDENCE_WITH_COLXR.csv",index=False,encoding="utf-8-sig")
q=t[t.colxr_match_status.isin(["REVIEW_MATCH","SYNONYM_MATCH_REVIEW","NO_MATCH","API_ERROR","NO_SOURCE_NAME"])].copy()
q.to_csv(O/"01_TAXONOMY"/"PHASE21_TAXONOMIC_REVIEW_QUEUE.csv",index=False,encoding="utf-8-sig")
t.groupby("colxr_match_status").agg(unique_taxa=("source_taxon_key","nunique"),site_taxon_pairs=("site_taxon_pair_count","sum"),linked_records=("linked_occurrence_record_count_sum","sum")).reset_index().to_csv(O/"01_TAXONOMY"/"PHASE21_COLXR_MATCH_STATUS_COUNTS.csv",index=False,encoding="utf-8-sig")
t.groupby("source_taxon_rank_values").agg(unique_taxa=("source_taxon_key","nunique"),site_taxon_pairs=("site_taxon_pair_count","sum")).reset_index().to_csv(O/"01_TAXONOMY"/"PHASE21_SOURCE_RANK_COUNTS.csv",index=False,encoding="utf-8-sig")
c=t[["source_taxon_key","source_taxon_name","source_taxon_rank_values","source_kingdom_values","site_count","linked_occurrence_record_count_sum","gbif_iucn_field_values_unverified","colxr_canonical_name","colxr_rank","colxr_taxonomic_status","colxr_match_status"]].copy()
c["iucn_independent_verification_status"]="NOT_VERIFIED_NO_IUCN_API_CREDENTIAL";c["iucn_assessment_category_verified"]="";c["iucn_assessment_year_verified"]="";c["iucn_scope_verified"]="";c["iucn_assessment_url"]=""
c["interpretation"]="GBIF occurrence field only; unverified lead, not current IUCN assessment."
c.to_csv(O/"02_CONSERVATION_CONTEXT"/"PHASE21_IUCN_VERIFICATION_QUEUE.csv",index=False,encoding="utf-8-sig")
after=verify()
if not all(x["pass"] for x in after):raise RuntimeError("Phase20 changed during Phase21")
counts=t.colxr_match_status.value_counts().to_dict();errs=int((t.colxr_match_status=="API_ERROR").sum())
status="PASS_WITH_TAXONOMIC_AND_IUCN_LIMITATIONS" if errs==0 else "PARTIAL_REVIEW"
summary={"phase":21,"phase_name":"Species Ecological Evidence and Conservation Context","created_utc":datetime.now(timezone.utc).isoformat(),"source_site_taxon_rows":len(d),"unique_source_taxon_keys":len(t),"site_taxon_rows_with_colxr":len(s),"colxr_checklist":"Catalogue of Life eXtended Release","colxr_checklist_key":COL,"colxr_api":API,"colxr_match_status_counts":{str(k):int(v) for k,v in counts.items()},"taxonomic_review_queue_taxa":len(q),"iucn_independently_verified_taxa":0,"iucn_limitation":"IUCN API requires a registered API key; none was available or used. GBIF category fields are unverified leads only.","phase20_manifest_entries_before":len(before),"phase20_failures_before":sum(not x["pass"] for x in before),"phase20_manifest_entries_after":len(after),"phase20_failures_after":sum(not x["pass"] for x in after),"interpretation":"COL XR name reconciliation is not expert taxonomic validation or ecological evidence. Historical GBIF records do not prove current occupancy, abundance, habitat use, or absence.","status":status}
(O/"04_REPORTS"/"PHASE21_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 21 â€” Species Ecological Evidence and Conservation Context

## Status
{status}

## Method
Deduplicated Phase 20 siteâ€“taxon evidence by source taxon key and reconciled each unique source name against Catalogue of Life eXtended Release through the GBIF Species API v2. COL XR checklist key: {COL}. Match results are linked back to all siteâ€“taxon rows.

## Results
- Source siteâ€“taxon rows: {len(d):,}
- Unique source taxon keys: {len(t):,}
- Siteâ€“taxon rows with reconciliation: {len(s):,}
- COL XR match status counts: {json.dumps({str(k):int(v) for k,v in counts.items()},ensure_ascii=False)}
- Taxonomic review queue: {len(q):,} taxa
- Independently verified IUCN assessments: 0

## IUCN limitation
The IUCN Red List API requires a registered API key. No key was available or used. GBIF occurrence fields with IUCN-like codes are retained as unverified leads, not current assessments. NE means Not Evaluated in the category vocabulary; blank means no value supplied.

## Interpretation limits
COL XR matching is nomenclatural reconciliation, not expert validation. Fuzzy, higher-rank, synonym, unmatched, and API-error results require review. Historical GBIF points intersecting candidate polygons do not establish current occupancy, abundance, habitat use, breeding, or field detection. Zero linked points do not establish absence. No site is field-approved by this phase.

## Integrity
Phase 20 manifest verified before and after processing: {len(before)} entries; failures before={sum(not x['pass'] for x in before)}, after={sum(not x['pass'] for x in after)}. Phase 20 files remained byte-identical.
"""
(O/"04_REPORTS"/"PHASE_21_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":21,"status":status,"unique_taxon_keys":int(t.source_taxon_key.nunique()),"site_taxon_rows":len(s),"site_taxon_rows_unique_by_candidate_and_key":bool(not s.duplicated(["candidate_id","taxon_key"]).any()),"one_match_per_taxon":bool(len(md)==len(t) and md.source_taxon_key.nunique()==len(t)),"api_error_count":errs,"review_queue_count":len(q),"iucn_verified_count":0,"phase20_unchanged":all(x["pass"] for x in after),"phase20_manifest_before":before,"phase20_manifest_after":after}
(O/"00_CONTROL"/"PHASE21_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for p in sorted(O.rglob("*")):
 if p.is_file() and p.name!="PHASE_21_SHA256_MANIFEST.json":files.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(O/"PHASE_21_SHA256_MANIFEST.json").write_text(json.dumps({"phase":21,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE21_COMPLETE",json.dumps({"status":status,"unique_taxa":len(t),"match_counts":{str(k):int(v) for k,v in counts.items()},"review_queue":len(q),"iucn_verified":0,"phase20_unchanged":all(x["pass"] for x in after),"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False),flush=True)

