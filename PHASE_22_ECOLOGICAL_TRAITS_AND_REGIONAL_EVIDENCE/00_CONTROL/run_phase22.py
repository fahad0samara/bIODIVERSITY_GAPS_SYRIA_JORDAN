from pathlib import Path
import pandas as pd,json,hashlib,time,requests
from concurrent.futures import ThreadPoolExecutor,as_completed
from threading import local
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P21=R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE"; O=R/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
COL="7ddf754f-d193-4cc9-b351-99906754a03b"; BASE="https://api.gbif.org/v2/experimental/taxon/"+COL
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
m=json.loads((P21/"PHASE_21_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
def check21():return [{"path":x["path"],"pass":(P21/x["path"]).exists() and sha(P21/x["path"])==x["sha256"]} for x in m["files"]]
before=check21()
if not all(x["pass"] for x in before):raise RuntimeError("Phase 21 manifest failed before Phase 22")
src=pd.read_csv(P21/"01_TAXONOMY"/"PHASE21_UNIQUE_TAXON_COLXR_REGISTER.csv",low_memory=False)
src["colxr_usage_key"]=src["colxr_usage_key"].fillna("").astype(str).str.strip()
work=src[src["colxr_usage_key"].ne("")].copy()
tls=local()
def session():
 if not hasattr(tls,"s"):
  tls.s=requests.Session();tls.s.headers.update({"User-Agent":"SyriaJordanBiodiversityResearch-Phase22/1.0","Accept":"application/json"})
 return tls.s
def fetch(row):
 k=str(row["source_taxon_key"]);uk=str(row["colxr_usage_key"]);url=BASE+"/"+uk+"/info";err=""
 for a in range(4):
  try:
   r=session().get(url,timeout=35)
   if r.status_code==429 or r.status_code>=500:err="HTTP_"+str(r.status_code);time.sleep((2**a)*1.5);continue
   if r.status_code==404:return {"source_taxon_key":k,"usage_key":uk,"status":"NOT_FOUND","http_status":404,"url":url,"data":None,"error":"ChecklistBank taxon info not found"}
   r.raise_for_status();return {"source_taxon_key":k,"usage_key":uk,"status":"OK","http_status":r.status_code,"url":url,"data":r.json(),"error":""}
  except Exception as e:err=type(e).__name__+":"+str(e)[:180];time.sleep((2**a)*1.2)
 return {"source_taxon_key":k,"usage_key":uk,"status":"API_ERROR","http_status":None,"url":url,"data":None,"error":err}
results=[]
with ThreadPoolExecutor(max_workers=5) as pool:
 fs=[pool.submit(fetch,r) for r in work.to_dict("records")]
 for i,f in enumerate(as_completed(fs),1):
  results.append(f.result())
  if i%100==0:print(f"CHECKLISTBANK_INFO {i}/{len(fs)}",flush=True)
results.sort(key=lambda x:x["source_taxon_key"])
raw=O/"01_TAXON_ECOLOGY"/"PHASE22_CHECKLISTBANK_TAXON_INFO_RAW.jsonl"
with raw.open("w",encoding="utf-8") as f:
 for x in results:f.write(json.dumps({"source_taxon_key":x["source_taxon_key"],"usage_key":x["usage_key"],"status":x["status"],"url":x["url"],"data":x["data"],"error":x["error"]},ensure_ascii=False)+"\n")
flat=[];dist=[];refs=[];facts=[];syns=[];vern=[]
for x in results:
 j=x["data"] or {};k=x["source_taxon_key"];cl=j.get("classification") or []
 flat.append({"source_taxon_key":k,"usage_key":x["usage_key"],"api_status":x["status"],"http_status":x["http_status"],"api_url":x["url"],
 "returned_scientific_name":j.get("scientificName",""),"scientific_name_authorship":j.get("scientificNameAuthorship",""),"returned_rank":j.get("taxonRank",""),
 "taxonomic_status":j.get("taxonomicStatus",""),"taxonomic_group_verbatim":j.get("taxonomicGroup",""),"environment_categories_verbatim":";".join(j.get("environment") or []),
 "parent_name_usage_id":j.get("parentNameUsageID",""),"nomenclatural_code":j.get("nomenclaturalCode",""),"checklistbank_url":j.get("checklistbankURL",""),
 "external_taxon_references":j.get("references",""),"classification_path":" > ".join([str(z.get("scientificName","")) for z in cl if z.get("scientificName")]),
 "distribution_record_count":len(j.get("distributions") or []),"bibliography_record_count":len(j.get("bibliography") or []),
 "measurement_fact_count":len(j.get("measurementOrFacts") or []),"vernacular_name_count":len(j.get("vernacularNames") or []),
 "synonym_count":sum(len(v) if isinstance(v,list) else sum(len(q) for q in v if isinstance(q,list)) for v in (j.get("synonyms") or {}).values()),
 "ecological_metadata_scope":"ChecklistBank/COL XR taxon metadata; source-provided, not independently field-verified","error":x["error"]})
 for z in j.get("distributions") or []:
  dist.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"source":z.get("source",""),"country":z.get("country",""),"location_id":z.get("locationID",""),"locality":z.get("locality",""),"status":z.get("status",""),"establishment_means":z.get("establishmentMeans",""),"threat_status_verbatim":z.get("threatStatus",""),"temporal":z.get("temporal",""),"remarks":z.get("remarks","")})
 for z in j.get("bibliography") or []:refs.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"reference_id":z.get("referenceID",""),"doi":z.get("doi",""),"citation":z.get("citation","")})
 for z in j.get("measurementOrFacts") or []:facts.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"measurement_type":z.get("measurementType",""),"measurement_value":z.get("measurementValue",""),"measurement_unit":z.get("measurementUnit",""),"source":z.get("source",""),"reference":z.get("reference","")})
 for group,vals in (j.get("synonyms") or {}).items():
  if isinstance(vals,list):
   for z in vals:
    if isinstance(z,dict):syns.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"synonym_group":group,"synonym_taxon_id":z.get("taxonID",""),"synonym_name":z.get("scientificName",""),"synonym_rank":z.get("taxonRank",""),"synonym_status":z.get("taxonomicStatus","")})
    elif isinstance(z,list):
     for zz in z:
      if isinstance(zz,dict):syns.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"synonym_group":group,"synonym_taxon_id":zz.get("taxonID",""),"synonym_name":zz.get("scientificName",""),"synonym_rank":zz.get("taxonRank",""),"synonym_status":zz.get("taxonomicStatus","")})
 for z in j.get("vernacularNames") or []:vern.append({"source_taxon_key":k,"usage_key":x["usage_key"],"taxon_name":j.get("scientificName",""),"vernacular_name":z.get("vernacularName",""),"language":z.get("language",""),"country_code":z.get("countryCode",""),"locality":z.get("locality",""),"source_remarks":z.get("remarks","")})
flatdf=pd.DataFrame(flat);flatdf.to_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_TAXON_ECOLOGICAL_METADATA.csv",index=False,encoding="utf-8-sig")
def write_rows(name,rows,cols):pd.DataFrame(rows,columns=cols).to_csv(O/name,index=False,encoding="utf-8-sig")
write_rows("02_DISTRIBUTION_EVIDENCE/PHASE22_TAXON_DISTRIBUTION_RECORDS.csv",dist,["source_taxon_key","usage_key","taxon_name","source","country","location_id","locality","status","establishment_means","threat_status_verbatim","temporal","remarks"])
write_rows("03_REFERENCE_EVIDENCE/PHASE22_TAXON_BIBLIOGRAPHY.csv",refs,["source_taxon_key","usage_key","taxon_name","reference_id","doi","citation"])
write_rows("01_TAXON_ECOLOGY/PHASE22_TAXON_MEASUREMENT_FACTS.csv",facts,["source_taxon_key","usage_key","taxon_name","measurement_type","measurement_value","measurement_unit","source","reference"])
write_rows("01_TAXON_ECOLOGY/PHASE22_TAXON_SYNONYMS.csv",syns,["source_taxon_key","usage_key","taxon_name","synonym_group","synonym_taxon_id","synonym_name","synonym_rank","synonym_status"])
write_rows("01_TAXON_ECOLOGY/PHASE22_TAXON_VERNACULAR_NAMES.csv",vern,["source_taxon_key","usage_key","taxon_name","vernacular_name","language","country_code","locality","source_remarks"])
site=pd.read_csv(P21/"03_SITE_EVIDENCE"/"PHASE21_SITE_TAXON_EVIDENCE_WITH_COLXR.csv",low_memory=False)
joined=site.merge(flatdf,on="source_taxon_key",how="left",suffixes=("","_phase22"))
joined.to_csv(O/"01_TAXON_ECOLOGY"/"PHASE22_SITE_TAXON_ECOLOGICAL_CONTEXT.csv",index=False,encoding="utf-8-sig")
after=check21()
if not all(x["pass"] for x in after):raise RuntimeError("Phase 21 changed during Phase 22")
counts=flatdf.api_status.value_counts(dropna=False).to_dict()
summary={"phase":22,"phase_name":"Ecological Traits and Regional Evidence Extraction","created_utc":datetime.now(timezone.utc).isoformat(),
 "source_unique_taxa":len(src),"taxa_with_colxr_usage_key":len(work),"checklistbank_info_status_counts":{str(k):int(v) for k,v in counts.items()},
 "taxa_with_environment_metadata":int(flatdf.environment_categories_verbatim.fillna("").ne("").sum()),
 "taxa_with_taxonomic_group_metadata":int(flatdf.taxonomic_group_verbatim.fillna("").ne("").sum()),
 "taxa_with_distribution_records":int(flatdf.distribution_record_count.gt(0).sum()),"total_distribution_records":len(dist),
 "total_bibliography_records":len(refs),"taxa_with_measurement_facts":int(flatdf.measurement_fact_count.gt(0).sum()),
 "total_measurement_facts":len(facts),"total_synonym_records":len(syns),"total_vernacular_name_records":len(vern),
 "site_taxon_rows_linked":len(joined),"iucn_independent_verification":"NOT_PERFORMED_NO_API_KEY",
 "ecological_interpretation":"Environment and taxonomicGroup are verbatim ChecklistBank metadata categories, not detailed habitat suitability or local ecological validation. Distribution records are retained with their source and status. Missing records mean no metadata returned by this checklist, not absence from a country or habitat.",
 "phase21_manifest_entries_before":len(before),"phase21_manifest_failures_before":sum(not x["pass"] for x in before),
 "phase21_manifest_entries_after":len(after),"phase21_manifest_failures_after":sum(not x["pass"] for x in after),
 "status":"PASS_WITH_METADATA_COVERAGE_LIMITATIONS" if counts.get("API_ERROR",0)==0 and counts.get("NOT_FOUND",0)==0 and all(x["pass"] for x in after) else "PARTIAL_REVIEW"}
(O/"04_REPORTS"/"PHASE22_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 22 — Ecological Traits and Regional Evidence Extraction

## Status
{summary['status']}

## Method
For each of {len(work):,} source taxa with a COL XR usage key, queried the GBIF Species API v2 ChecklistBank taxon info endpoint. Raw JSON responses are retained. Extracted only fields supplied by the checklist: environment categories, taxonomic group, distribution records, bibliography, measurement/fact records, synonyms and vernacular names. Results are joined to Phase 21 site–taxon evidence rows.

## Results
- Unique source taxon keys in Phase 21: {len(src):,}
- Taxa with a COL XR usage key queried: {len(work):,}
- API status counts: {json.dumps({str(k):int(v) for k,v in counts.items()},ensure_ascii=False)}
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
qa={"phase":22,"status":summary["status"],"source_unique_taxa":len(src),"queried_usage_keys":len(work),
 "unique_source_taxon_keys_in_response":int(flatdf.source_taxon_key.nunique()),"site_taxon_rows":len(joined),
 "site_rows_all_linked":bool(len(joined)==len(site)),"api_errors":int((flatdf.api_status=="API_ERROR").sum()),
 "not_found":int((flatdf.api_status=="NOT_FOUND").sum()),"raw_response_lines":sum(1 for _ in raw.open(encoding="utf-8")),
 "phase21_unchanged":all(x["pass"] for x in after),"phase21_manifest_before":before,"phase21_manifest_after":after}
(O/"00_CONTROL"/"PHASE22_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for p in sorted(O.rglob("*")):
 if p.is_file() and p.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
valid=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE22_COMPLETE",json.dumps({"status":summary["status"],"unique_taxa":len(src),"queried":len(work),"api_status":{str(k):int(v) for k,v in counts.items()},"environment_taxa":summary["taxa_with_environment_metadata"],"distribution_taxa":summary["taxa_with_distribution_records"],"distribution_records":len(dist),"bibliography_records":len(refs),"facts":len(facts),"site_taxon_rows":len(joined),"phase21_unchanged":all(x["pass"] for x in after),"manifest_entries":len(files),"manifest_valid":valid},ensure_ascii=False),flush=True)
