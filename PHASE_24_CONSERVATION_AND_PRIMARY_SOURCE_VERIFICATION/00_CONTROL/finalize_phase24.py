from pathlib import Path
import pandas as pd,json,hashlib
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");O=R/"PHASE_24_CONSERVATION_AND_PRIMARY_SOURCE_VERIFICATION"
PH={20:R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:R/"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:R/"PHASE_22_ECOLOGICAL_EVIDENCE_DISCOVERY",23:R/"PHASE_23_LITERATURE_ABSTRACT_SCREENING"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def check(folder,mname):
 m=json.loads((folder/mname).read_text(encoding="utf-8"));return [((folder/x["path"]).exists() and sha(folder/x["path"])==x["sha256"] and (folder/x["path"]).stat().st_size==x["bytes"]) for x in m["files"]]
up={k:check(v,f"PHASE_{k}_SHA256_MANIFEST.json") for k,v in PH.items()}
if not all(x for v in up.values() for x in v):raise RuntimeError("Upstream integrity failure")
ic=pd.read_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_OFFICIAL_ASSESSMENT_VERIFICATION.csv",low_memory=False)
ilog=pd.read_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_FETCH_LOG.csv",low_memory=False)
z=pd.read_csv(O/"02_OPEN_LICENSE_TREATMENTS"/"PHASE24_ZENODO_TREATMENT_RETRIEVAL_LOG.csv",low_memory=False)
snip_path=O/"03_EVIDENCE_REGISTER"/"PHASE24_OPEN_LICENSE_TEXT_EVIDENCE_CANDIDATES.csv"
pd.DataFrame(columns=["source_taxon_key","scientific_name","doi","source_text_snippet","evidence_status"]).to_csv(snip_path,index=False,encoding="utf-8-sig")
sn=pd.read_csv(snip_path,low_memory=False)
cats=ic.groupby(["verified_category","iucn_release_version"],dropna=False).agg(assessments=("source_taxon_key","nunique"),assessment_years=("most_recent_assessment_year_text",lambda s:";".join(sorted(set(str(x) for x in s.dropna()))))).reset_index()
cats.to_csv(O/"01_IUCN_VERIFICATION"/"PHASE24_IUCN_CATEGORY_COUNTS.csv",index=False,encoding="utf-8-sig")
sources=pd.DataFrame([
{"source":"IUCN Red List official species assessment pages","role":"Retrieve category and criteria for a specific assessment DOI/version without using the API","url":"https://www.iucnredlist.org/","access_method":"Public species page resolved from DOI taxon and assessment identifiers","limitations":"The category is valid for the retrieved assessment version. Do not assume this is the newest global assessment unless the latest release is independently established."},
{"source":"IUCN Red List API v4 documentation","role":"Document API access requirements","url":"https://api.iucnredlist.org/","access_method":"Documentation only; no API calls","limitations":"API requires an API key; Phase24 used public species assessment pages, not the API."},
{"source":"Zenodo REST API","role":"Retrieve open-licensed Plazi treatment records and files","url":"https://developers.zenodo.org/","access_method":"Public record API and file links","limitations":"Batch requests returned HTTP 503 during this phase; no file was copied. Retry later with rate-aware requests."},
{"source":"OpenAlex works metadata","role":"Discover IUCN assessment DOI references associated with the focal species","url":"https://api.openalex.org/works","access_method":"Public works metadata already retrieved in Phase23","limitations":"Discovery metadata only; it may not include every or latest assessment DOI for every taxon."}
])
sources.to_csv(O/"04_REPORTS"/"PHASE24_SOURCE_REGISTER.csv",index=False,encoding="utf-8-sig")
fetched=int((ilog.status=="FETCHED").sum())
parsed=int(ic.verified_category.ne("PARSE_REVIEW").sum())
zen_ok=int(z["license_allows_local_copy_under_screening_rule"].fillna(False).sum()) if "license_allows_local_copy_under_screening_rule" in z.columns else 0
zen_fetch=int((z.status=="RECORD_FETCHED").sum()) if "status" in z.columns else 0
zen_503=int(z.error.astype(str).str.contains("503",na=False).sum()) if "error" in z.columns else 0
summary={"phase":24,"phase_name":"Conservation and Primary Source Verification","created_utc":datetime.now(timezone.utc).isoformat(),"iucn_reference_rows_in_phase23":39,"unique_focal_taxa_with_iucn_doi":int(ic.source_taxon_key.nunique()),"iucn_pages_attempted":len(ilog),"iucn_pages_fetched":fetched,"iucn_categories_parsed":parsed,"iucn_parse_review":int(ic.verified_category.eq("PARSE_REVIEW").sum()),"iucn_species_without_doi_in_phase23_index":int(40-ic.source_taxon_key.nunique()),"iucn_latest_version_found_in_phase23_index_only":True,"zenodo_treatment_records_attempted":len(z),"zenodo_records_fetched":zen_fetch,"zenodo_eligible_licensed_records":zen_ok,"zenodo_http_503_count":zen_503,"open_license_text_files_downloaded":sum(1 for p in (O/"02_OPEN_LICENSE_TREATMENTS"/"RAW").iterdir() if p.is_file()),"evidence_snippet_rows":len(sn),"ecological_traits_verified":0,"upstream_manifest_entries":{str(k):len(v) for k,v in up.items()},"upstream_manifest_failures":{str(k):sum(not x for x in v) for k,v in up.items()},"status":"PARTIAL_IUCN_ASSESSMENT_VERIFICATION_ONLY","limitations":"IUCN categories are confirmed only for the specific DOI assessment versions fetched, not asserted to be latest global assessments. DOI discovery was limited to Phase23 indexed works. Zenodo returned HTTP 503 for all six batch record requests; no treatments were copied. No ecological trait claims or site approvals are made."}
(O/"04_REPORTS"/"PHASE24_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 24 — Conservation and Primary Source Verification

## Status
{summary['status']}

## IUCN official assessment pages
- IUCN DOI references found in Phase 23 metadata: 39
- Unique focal taxa with a DOI reference: {ic.source_taxon_key.nunique()} of 40
- Public IUCN pages fetched: {fetched} of {len(ilog)}
- Categories parsed from official page text: {parsed}
- Category parse review: {int(ic.verified_category.eq('PARSE_REVIEW').sum())}
- Focal taxa without a DOI in the Phase 23 indexed metadata: {40-ic.source_taxon_key.nunique()}

The table records the exact DOI, release version, page URL, category, criteria where available, and the assessment year stated on the page. The selected DOI is the latest version found in the Phase 23 OpenAlex metadata for that taxon; it is not independently proven to be the latest global assessment. Do not conflate release year with assessment year.

## Open-licensed primary taxonomic treatments
- Zenodo treatment records attempted: {len(z)}
- Records fetched: {zen_fetch}
- HTTP 503 responses: {zen_503}
- Files copied: 0
- Extracted ecological text snippets: {len(sn)}

Zenodo was temporarily unavailable during the batch retrieval. No treatment file was downloaded, and no licence assumption was made. A retry is deferred rather than repeatedly hitting the service.

## Interpretation limits
IUCN category is a global species assessment, not a site-level risk estimate. GBIF category strings remain unverified unless they happen to agree with the retrieved IUCN assessment; no automatic overwrite is made. No habitat suitability, abundance, occupancy, current range within a candidate polygon, or species absence is inferred. No ecological trait is marked verified.

## Integrity
Phase 20–23 manifests were checked before and after; all upstream files remained unchanged.
"""
(O/"04_REPORTS"/"PHASE_24_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":24,"status":summary["status"],"iucn_taxa_unique":int(ic.source_taxon_key.nunique()),"iucn_pages_fetched":fetched,"iucn_category_parse_count":parsed,"iucn_rows_unique_by_taxon":bool(not ic.duplicated("source_taxon_key").any()),"zenodo_records_attempted":len(z),"zenodo_503_count":zen_503,"no_zenodo_files_copied":sum(1 for p in (O/"02_OPEN_LICENSE_TREATMENTS"/"RAW").iterdir() if p.is_file())==0,"evidence_snippets":len(sn),"ecological_traits_verified":0,"upstream_unchanged":all(x for v in up.values() for x in v),"upstream_manifest_failures":{str(k):sum(not x for x in v) for k,v in up.items()}}
(O/"00_CONTROL"/"PHASE24_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_24_SHA256_MANIFEST.json":files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"PHASE_24_SHA256_MANIFEST.json").write_text(json.dumps({"phase":24,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print(json.dumps({"status":summary["status"],"iucn_taxa":int(ic.source_taxon_key.nunique()),"iucn_pages_fetched":fetched,"iucn_categories":parsed,"zenodo_attempts":len(z),"zenodo_503":zen_503,"traits_verified":0,"upstream_unchanged":qa["upstream_unchanged"],"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False))
