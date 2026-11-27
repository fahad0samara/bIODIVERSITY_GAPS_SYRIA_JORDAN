from pathlib import Path
import pandas as pd,json,hashlib,requests,re,time,html
from html.parser import HTMLParser
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH={20:R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY",23:R/"PHASE_23_LITERATURE_ABSTRACT_SCREENING"}
O=R/"PHASE_24_CONSERVATION_AND_PRIMARY_SOURCE_VERIFICATION"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def verify(folder,mname):
 m=json.loads((folder/mname).read_text(encoding="utf-8"));z=[]
 for x in m["files"]:
  f=folder/x["path"];z.append(f.exists() and sha(f)==x["sha256"] and f.stat().st_size==x["bytes"])
 return z
before={20:verify(PH[20],"PHASE_20_SHA256_MANIFEST.json"),21:verify(PH[21],"PHASE_21_SHA256_MANIFEST.json"),22:verify(PH[22],"PHASE_22_SHA256_MANIFEST.json"),23:verify(PH[23],"PHASE_23_SHA256_MANIFEST.json")}
if not all(x for v in before.values() for x in v):raise RuntimeError("Upstream manifest failure before Phase24")

focus=pd.read_csv(PH[22]/"02_SPECIES_PRIORITIZATION"/"PHASE22_FOCAL_SPECIES_40.csv",low_memory=False)
focus["source_taxon_key"]=focus["source_taxon_key"].astype(str)
md=pd.read_csv(PH[23]/"01_WORK_METADATA"/"PHASE23_UNIQUE_WORK_METADATA.csv",low_memory=False)
iucn=md[md.journal_or_source.astype(str).str.contains("IUCN Red List",case=False,na=False)].copy()
iucn["taxon_prefix"]=iucn.title.astype(str).str.split(":").str[0].str.strip()
keymap={str(n).casefold():str(k) for k,n in zip(focus.source_taxon_key,focus.colxr_canonical_name)}
iucn["source_taxon_key"]=iucn.taxon_prefix.str.casefold().map(keymap)
iucn=iucn.dropna(subset=["source_taxon_key","doi"]).copy()
def version(doi):
 m=re.search(r"iucn(?:\.uk)?\.(\d{4})(?:-(\d+))?\.rlts",str(doi),re.I)
 return (int(m.group(1)),int(m.group(2) or 0)) if m else (0,0)
iucn["release_tuple"]=iucn.doi.apply(version)
latest=iucn.sort_values("release_tuple").groupby("source_taxon_key",as_index=False).tail(1).copy()
latest=latest.merge(focus[["source_taxon_key","colxr_canonical_name","unverified_conservation_leads"]],on="source_taxon_key",how="left")
class TextParser(HTMLParser):
 def __init__(self):
  super().__init__();self.parts=[];self.blocks=[];self.capture=False;self.buf=[]
 def handle_starttag(self,tag,attrs):
  if tag in ("p","li","h1","h2","h3","h4"):self.capture=True;self.buf=[]
 def handle_endtag(self,tag):
  if tag in ("p","li","h1","h2","h3","h4") and self.capture:
   t=" ".join(" ".join(self.buf).split())
   if t:self.blocks.append(t)
   self.capture=False;self.buf=[]
 def handle_data(self,data):
  if self.capture and data.strip():self.buf.append(data.strip())
def parse_page(raw):
 p=TextParser();p.feed(raw);return " ".join(p.blocks),p.blocks
sess=requests.Session();sess.headers["User-Agent"]="SyriaJordanBiodiversityResearch/Phase24 (non-commercial conservation research)"
iucn_rows=[];iucn_logs=[]
for i,x in enumerate(latest.to_dict("records"),1):
 doi=str(x["doi"]);m=re.search(r"rlts\.t(\d+)a(\d+)\.en",doi,re.I)
 if not m:
  iucn_logs.append({"source_taxon_key":x["source_taxon_key"],"doi":doi,"status":"DOI_PATTERN_NOT_RECOGNISED"});continue
 url=f"https://www.iucnredlist.org/species/{m.group(1)}/{m.group(2)}"
 try:
  r=sess.get(url,timeout=30);r.raise_for_status()
  text,blocks=parse_page(r.text)
  cat=re.search(r"is listed as\s+(Critically Endangered|Endangered|Vulnerable|Near Threatened|Least Concern|Data Deficient|Extinct in the Wild|Extinct)\b",text,re.I)
  crit=re.search(r"is listed as\s+(?:Critically Endangered|Endangered|Vulnerable|Near Threatened|Least Concern|Data Deficient|Extinct in the Wild|Extinct)\s+under criteria\s+([A-Z0-9\(\)]+)",text,re.I)
  assessed=re.search(r"has most recently been assessed.*?in\s+(\d{4})",text,re.I)
  ctitle=re.search(r'<meta\s+name="citation_title"\s+content="([^"]+)"',r.text,re.I)
  cdate=re.search(r'<meta\s+name="citation_publication_date"\s+content="([^"]+)"',r.text,re.I)
  iucn_rows.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":x["colxr_canonical_name"],"iucn_doi":doi,"iucn_release_version":f"{x['release_tuple'][0]}-{x['release_tuple'][1]}","iucn_species_page":url,"http_status":r.status_code,"verified_category":cat.group(1) if cat else "PARSE_REVIEW","assessment_criteria":crit.group(1) if crit else "","most_recent_assessment_year_text":assessed.group(1) if assessed else "","citation_title":html.unescape(ctitle.group(1)) if ctitle else "","citation_publication_year":cdate.group(1) if cdate else "","access_date_utc":datetime.now(timezone.utc).date().isoformat(),"verification_status":"OFFICIAL_IUCN_PAGE_FETCHED_CATEGORY_PARSED" if cat else "OFFICIAL_IUCN_PAGE_FETCHED_CATEGORY_PARSE_REVIEW","gbif_iucn_field_lead_unverified":";".join(x["unverified_conservation_leads"] if isinstance(x["unverified_conservation_leads"],list) else []),"method_note":"Public official IUCN species assessment page, not API; record exact assessment DOI/version and assessment year. Verify currentness before manuscript use."})
  iucn_logs.append({"source_taxon_key":x["source_taxon_key"],"doi":doi,"url":url,"http_status":r.status_code,"status":"FETCHED","category_parsed":bool(cat)})
 except Exception as e:iucn_logs.append({"source_taxon_key":x["source_taxon_key"],"doi":doi,"url":url,"status":"ERROR","error":type(e).__name__+":"+str(e)[:160]})
 time.sleep(.2)
 if i%10==0:print(f"IUCN_PUBLIC_PAGE {i}/{len(latest)}",flush=True)
pd.DataFrame(iucn_rows).to_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_OFFICIAL_ASSESSMENT_VERIFICATION.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(iucn_logs).to_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_FETCH_LOG.csv",index=False,encoding="utf-8-sig")

# Retrieve CC0/open-licensed Plazi treatments via public Zenodo records, with licence check before file retrieval.
reg=pd.read_csv(PH[23]/"03_REGIONAL_EVIDENCE"/"PHASE23_REGIONAL_TAXON_MATCH_CANDIDATES.csv",low_memory=False)
z=reg[reg.doi.astype(str).str.contains("zenodo",case=False,na=False)].drop_duplicates(["source_taxon_key","doi"])
zrows=[];snips=[]
region_terms=["Syria","Syrian","Jordan","Jordanian","Levant","Palestine","Israel","Lebanon","Euphrates","Tigris","Orontes","Hauran","Golan"]
eco_terms=["habitat","ecology","distribution","river","stream","lake","spring","wetland","marsh","freshwater","altitude","elevation","tributary","basin","locality","collected","type locality"]
for i,x in enumerate(z.to_dict("records"),1):
 dm=re.search(r"zenodo\.(\d+)",str(x["doi"]),re.I)
 if not dm:
  zrows.append({"source_taxon_key":x["source_taxon_key"],"doi":x["doi"],"status":"ZENODO_ID_NOT_FOUND"});continue
 recid=dm.group(1)
 try:
  rr=sess.get(f"https://zenodo.org/api/records/{recid}",timeout=35);rr.raise_for_status();j=rr.json()
  lic=((j.get("metadata") or {}).get("license") or {}).get("id","")
  title=(j.get("metadata") or {}).get("title","")
  files=j.get("files") or []
  eligible=lic.casefold() in {"cc-zero","cc-by","cc-by-sa","cc-by-4.0","cc-by-sa-4.0","public-domain"}
  zrows.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":x["focal_scientific_name"],"doi":x["doi"],"zenodo_record_requested":recid,"zenodo_record_resolved":j.get("id"),"record_title":title,"license_id":lic,"license_allows_local_copy_under_screening_rule":eligible,"file_count":len(files),"status":"RECORD_FETCHED"})
  if eligible:
   for f in files:
    key=f.get("key","")
    if key.lower().endswith((".html",".htm",".xml")):
     furl=(f.get("links") or {}).get("self") or (f.get("links") or {}).get("content")
     if not furl:continue
     fr=sess.get(furl,timeout=35);fr.raise_for_status()
     raw=fr.text
     safe=re.sub(r"[^A-Za-z0-9_-]+","_",str(x["focal_scientific_name"]))[:70]
     rawpath=O/"02_OPEN_LICENSE_TREATMENTS"/"RAW"/f"{safe}_{recid}_{key.replace('/','_')}"
     rawpath.write_text(raw,encoding="utf-8")
     text,blocks=parse_page(raw)
     (O/"02_OPEN_LICENSE_TREATMENTS"/"EXTRACTED"/f"{safe}_{recid}.txt").write_text("\n\n".join(blocks),encoding="utf-8")
     for bi,b in enumerate(blocks):
      rt=[t for t in region_terms if t.casefold() in b.casefold()]
      et=[t for t in eco_terms if t.casefold() in b.casefold()]
      if rt or et:
       snips.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":x["focal_scientific_name"],"doi":x["doi"],"zenodo_record":j.get("id"),"license_id":lic,"source_file":key,"block_index":bi,"region_terms":";".join(rt),"ecology_terms":";".join(et),"source_text_snippet":b[:1200],"evidence_status":"CC0_OR_OPEN_SOURCE_TEXT_CANDIDATE_REQUIRES_HUMAN_REVIEW"})
     zrows[-1]["downloaded_text_files"]=zrows[-1].get("downloaded_text_files",0)+1
 except Exception as e:zrows.append({"source_taxon_key":x["source_taxon_key"],"scientific_name":x["focal_scientific_name"],"doi":x["doi"],"zenodo_record_requested":recid,"status":"ERROR","error":type(e).__name__+":"+str(e)[:180]})
 time.sleep(.3)
 if i%3==0:print(f"ZENODO_CC0_TREATMENTS {i}/{len(z)}",flush=True)
pd.DataFrame(zrows).to_csv(O/"02_OPEN_LICENSE_TREATMENTS"/"PHASE24_ZENODO_TREATMENT_RETRIEVAL_LOG.csv",index=False,encoding="utf-8-sig")
pd.DataFrame(snips).to_csv(O/"03_EVIDENCE_REGISTER"/"PHASE24_OPEN_LICENSE_TEXT_EVIDENCE_CANDIDATES.csv",index=False,encoding="utf-8-sig")

after={20:verify(PH[20],"PHASE_20_SHA256_MANIFEST.json"),21:verify(PH[21],"PHASE_21_SHA256_MANIFEST.json"),22:verify(PH[22],"PHASE_22_SHA256_MANIFEST.json"),23:verify(PH[23],"PHASE_23_SHA256_MANIFEST.json")}
if not all(x for v in after.values() for x in v):raise RuntimeError("Upstream phase changed during Phase24")
ic=pd.DataFrame(iucn_rows);zc=pd.DataFrame(zrows)
summary={"phase":24,"phase_name":"Conservation and Primary Source Verification","created_utc":datetime.now(timezone.utc).isoformat(),"iucn_reference_rows_in_phase23":len(iucn),"unique_focal_taxa_with_iucn_doi":int(latest.source_taxon_key.nunique()),"iucn_pages_attempted":len(iucn_logs),"iucn_pages_fetched":sum(x.get("status")=="FETCHED" for x in iucn_logs),"iucn_categories_parsed":int(ic.verified_category.ne("PARSE_REVIEW").sum()) if len(ic) else 0,"iucn_parse_review":int(ic.verified_category.eq("PARSE_REVIEW").sum()) if len(ic) else 0,"iucn_species_without_doi_in_phase23_index":int(40-latest.source_taxon_key.nunique()),"zenodo_treatment_records_attempted":len(z),"zenodo_records_fetched":int(zc.status.eq("RECORD_FETCHED").sum()) if len(zc) else 0,"zenodo_eligible_licensed_records":int(zc.license_allows_local_copy_under_screening_rule.fillna(False).sum()) if len(zc) else 0,"open_license_text_files_downloaded":sum(1 for p in (O/"02_OPEN_LICENSE_TREATMENTS"/"RAW").iterdir() if p.is_file()),"evidence_snippet_rows":len(snips),"ecological_traits_verified":0,"upstream_manifest_failures_before":{str(k):sum(not x for x in v) for k,v in before.items()},"upstream_manifest_failures_after":{str(k):sum(not x for x in v) for k,v in after.items()},"status":"PARTIAL_CONSERVATION_AND_PRIMARY_SOURCE_REVIEW","limitations":"IUCN pages are verified only for the specific DOI assessment version retrieved; assessment year may predate current release. GBIF field values remain unverified. Zenodo text is copied only when record metadata declares an accepted open licence. Automated snippets require manual contextual review; no trait claims or field approvals are made."}
(O/"04_REPORTS"/"PHASE24_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 24 — Conservation and Primary Source Verification

## Status
{summary['status']}

## IUCN official assessment pages
- IUCN DOI references found in Phase 23 metadata: {len(iucn):,}
- Unique focal taxa with a DOI reference: {summary['unique_focal_taxa_with_iucn_doi']:,} of 40
- Public IUCN pages fetched: {summary['iucn_pages_fetched']:,}
- Categories parsed from official page text: {summary['iucn_categories_parsed']:,}
- Category parse review: {summary['iucn_parse_review']:,}
- Focal taxa without a DOI in the Phase 23 indexed metadata: {summary['iucn_species_without_doi_in_phase23_index']:,}

Each category is linked to a specific assessment DOI and release version. The assessment year shown on the IUCN page is retained separately. An older assessment is not represented as a recent assessment merely because its page remains accessible.

## Open-licensed primary taxonomic treatments
- Zenodo treatment records identified: {len(z):,}
- Zenodo records fetched: {summary['zenodo_records_fetched']:,}
- Records meeting the local-copy licence allowlist: {summary['zenodo_eligible_licensed_records']:,}
- HTML/XML files downloaded: {summary['open_license_text_files_downloaded']:,}
- Keyword-bearing text blocks extracted for human review: {len(snips):,}

Only record files with an explicitly accepted open licence were copied. Snippets are discovery candidates, not verified ecological conclusions. The retrieved treatments may be taxonomic descriptions or locality notes rather than ecological studies.

## Interpretation limits
No habitat suitability, abundance, occupancy, current range within a candidate polygon, or species absence is inferred. IUCN global category is not a site-level risk assessment. No ecological trait is marked verified until full context, locality, date, source purpose and methods are reviewed.

## Integrity
Phase 20–23 manifests were checked before and after this phase; no upstream changes detected.
"""
(O/"04_REPORTS"/"PHASE_24_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":24,"status":summary["status"],"iucn_rows_unique_by_taxon":bool(not ic.duplicated("source_taxon_key").any()) if len(ic) else True,"iucn_categories_only_from_official_pages":True,"iucn_category_parse_count":summary["iucn_categories_parsed"],"zenodo_license_check_before_file_copy":True,"all_extracted_text_rows_labeled_review_required":bool(all(x["evidence_status"]=="CC0_OR_OPEN_SOURCE_TEXT_CANDIDATE_REQUIRES_HUMAN_REVIEW" for x in snips)),"ecological_traits_verified":0,"upstream_unchanged":all(x for v in after.values() for x in v),"upstream_failures":{str(k):sum(not x for x in v) for k,v in after.items()}}
(O/"00_CONTROL"/"PHASE24_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_24_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_24_SHA256_MANIFEST.json").write_text(json.dumps({"phase":24,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print("PHASE24_COMPLETE",json.dumps({"status":summary["status"],"iucn_taxa":summary["unique_focal_taxa_with_iucn_doi"],"iucn_pages":summary["iucn_pages_fetched"],"iucn_categories":summary["iucn_categories_parsed"],"zenodo_records":summary["zenodo_records_fetched"],"open_licensed_records":summary["zenodo_eligible_licensed_records"],"text_files":summary["open_license_text_files_downloaded"],"evidence_snippets":len(snips),"traits_verified":0,"upstream_unchanged":qa["upstream_unchanged"],"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False),flush=True)
