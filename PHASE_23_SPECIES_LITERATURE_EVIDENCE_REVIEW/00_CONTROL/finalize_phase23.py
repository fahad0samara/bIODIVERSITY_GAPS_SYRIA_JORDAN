import csv,json,hashlib,pathlib,collections,sys
ROOT=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P22=ROOT/"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE"
P=ROOT/"PHASE_23_SPECIES_LITERATURE_EVIDENCE_REVIEW"
def readcsv(p):
 with p.open("r",encoding="utf-8-sig",newline="") as f: return list(csv.DictReader(f))
def writecsv(p,rows,fields):
 with p.open("w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def verify_manifest(folder,name):
 m=json.loads((folder/name).read_text(encoding="utf-8-sig")); bad=[]
 for x in m["files"]:
  f=folder/x["path"]; actual=hashlib.sha256(f.read_bytes()).hexdigest()
  exp=x.get("sha256") or x.get("sha256_hash") or x.get("hash")
  if exp and actual.lower()!=exp.lower(): bad.append(x["path"])
 return m,bad
m22,bad22=verify_manifest(P22,"PHASE_22_SHA256_MANIFEST.json")
summary=json.loads((P/"05_REPORTS"/"PHASE23_SUMMARY.json").read_text(encoding="utf-8-sig"))
bib=readcsv(P/"01_BIBLIOGRAPHY"/"PHASE23_DEDUPLICATED_BIBLIOGRAPHY.csv")
cross=readcsv(P/"01_BIBLIOGRAPHY"/"PHASE23_SOURCE_ROW_TO_REFERENCE_CROSSWALK.csv")
reg=readcsv(P/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_KEYWORD_SCREENING.csv")
queue=readcsv(P/"03_REGIONAL_SCREENING"/"PHASE23_REGIONAL_REVIEW_QUEUE.csv")
links=readcsv(P/"04_TAXON_EVIDENCE"/"PHASE23_TAXON_REFERENCE_REGIONAL_EVIDENCE.csv")
sources=[
 {"source_id":"SRC23-01","source":"Crossref REST API","role":"DOI-based bibliographic metadata enrichment","endpoint":"https://api.crossref.org/works/{doi}","access_mode":"Public REST API; sequential cached DOI lookups","coverage":"Unique DOI-bearing references only","limitations":"Metadata depends on publisher deposits; abstracts and fields may be absent; not full-text review","documentation":"https://www.crossref.org/documentation/retrieve-metadata/rest-api/"},
 {"source_id":"SRC23-02","source":"GBIF ChecklistBank Taxon API / COL XR","role":"Upstream source of taxon bibliography and usage-key context","endpoint":"https://api.gbif.org/v2/experimental/taxon/7ddf754f-d193-4cc9-b351-99906754a03b/{taxonKey}/info","access_mode":"Inherited Phase22 outputs; not re-queried in Phase23","coverage":"2,258 taxon usage keys in Phase22; bibliography rows supplied as input","limitations":"Bibliography associations do not independently establish study site, taxon presence or ecological relevance","documentation":"https://techdocs.gbif.org/en/openapi/v2/species"},
 {"source_id":"SRC23-03","source":"OpenAlex","role":"Potential future complementary metadata source; not queried","endpoint":"https://api.openalex.org/works","access_mode":"Not used in this phase","coverage":"None","limitations":"Not part of Phase23 evidence counts","documentation":"https://help.openalex.org/api/"}]
writecsv(P/"05_REPORTS"/"PHASE23_SOURCE_REGISTER.csv",sources,list(sources[0].keys()))
m22_after,bad22_after=verify_manifest(P22,"PHASE_22_SHA256_MANIFEST.json")
checks={
 "phase22_manifest_valid_before":len(bad22)==0,
 "phase22_manifest_valid_after":len(bad22_after)==0,
 "phase22_manifest_entry_count_before":len(m22["files"]),
 "phase22_manifest_entry_count_after":len(m22_after["files"]),
 "phase22_manifest_file_list_unchanged":[x["path"] for x in m22["files"]]==[x["path"] for x in m22_after["files"]],
 "source_row_crosswalk_matches_input":len(cross)==summary["source_bibliography_rows"],
 "deduplicated_reference_count_matches_summary":len(bib)==summary["unique_reference_entities"],
 "regional_screen_rows_match_deduplicated":len(reg)==len(bib),
 "review_queue_matches_summary":len(queue)==summary["regional_review_queue_references"],
 "taxon_reference_links_match_input_rows":len(links)==summary["source_bibliography_rows"],
 "deduplicated_keys_unique":len({r["dedup_key"] for r in bib})==len(bib),
 "no_phase22_manifest_failures":not bad22 and not bad22_after}
qa={"phase":23,"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"failed_checks":[k for k,v in checks.items() if not v],
 "phase22_modified":False if not bad22_after else "UNKNOWN_OR_CHANGED","phase22_manifest_failures":bad22_after,
 "counts":{"source_bibliography_rows":len(cross),"unique_reference_entities":len(bib),"regional_review_queue":len(queue),"taxon_reference_links":len(links)}}
(P/"00_CONTROL"/"PHASE23_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
scope=collections.Counter(r["regional_scope_screen"] for r in reg)
api=collections.Counter(r["crossref_status"] for r in bib)
report=f"""# Phase 23 — Species Literature Evidence Review

## Status
{qa["status"]} — bibliographic metadata enrichment and regional keyword screening completed.

## Scope and inputs
- Input: Phase22 ChecklistBank/COL XR bibliography, {len(cross):,} taxon-reference association rows.
- Phase22 manifest: {len(m22["files"])} files verified before and after processing; no upstream files were modified.
- Deduplicated bibliographic entities: {len(bib):,}.
- DOI-bearing unique works: {summary["unique_doi"]:,}.
- Unique DOI metadata retrieval status: {dict(api)}.
- Taxon-reference association rows retained: {len(links):,}.

## Regional keyword screening
| Screening class | References |
|---|---:|
"""
for k,v in sorted(scope.items()): report+=f"| {k} | {v:,} |\n"
report+=f"""
- Regional review queue: {len(queue):,} unique references.
- Searchable metadata/citation fields: citation, Crossref title, abstract (when deposited) and subject terms; journal names are excluded to avoid false country matches.
- Abstract present in enriched metadata: {summary["references_with_abstract"]:,}; absent: {summary["references_without_abstract"]:,}.

## Interpretation rules
- Syria/Jordan keyword hits are bibliographic leads, not confirmation that the work's study area was in that country.
- A taxon-to-reference association in ChecklistBank is not proof of current occurrence, occupancy, abundance, habitat use or conservation status.
- Broader Levant/neighbour references are kept separate from explicit Syria/Jordan mentions.
- Citation-only hits and title/abstract hits remain screening signals and require human verification.
- This phase did not conduct a full-text review, expert taxonomic review, or independent IUCN assessment.
- No DOI does not invalidate a reference; Crossref's absence of metadata is not evidence that a work does not exist.

## Files produced
- 01_BIBLIOGRAPHY/PHASE23_DEDUPLICATED_BIBLIOGRAPHY.csv
- 01_BIBLIOGRAPHY/PHASE23_SOURCE_ROW_TO_REFERENCE_CROSSWALK.csv
- 02_METADATA_ENRICHMENT/PHASE23_REFERENCE_METADATA_ENRICHED.csv
- 02_METADATA_ENRICHMENT/PHASE23_CROSSREF_RAW_CACHE.jsonl
- 03_REGIONAL_SCREENING/PHASE23_REGIONAL_KEYWORD_SCREENING.csv
- 03_REGIONAL_SCREENING/PHASE23_REGIONAL_REVIEW_QUEUE.csv
- 04_TAXON_EVIDENCE/PHASE23_TAXON_REFERENCE_REGIONAL_EVIDENCE.csv
- 05_REPORTS/PHASE23_SOURCE_REGISTER.csv
- 05_REPORTS/PHASE23_SUMMARY.json
- 00_CONTROL/PHASE23_QA.json

## Reproducibility
Main pipeline: 00_CONTROL/run_phase23.py. Finalization and integrity checks: 00_CONTROL/finalize_phase23.py.
"""
(P/"05_REPORTS"/"PHASE_23_REPORT.md").write_text(report,encoding="utf-8")
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_23_SHA256_MANIFEST.json":
  files.append({"path":f.relative_to(P).as_posix(),"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),"size_bytes":f.stat().st_size})
manifest={"phase":23,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files}
(P/"PHASE_23_SHA256_MANIFEST.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for x in files:
 if hashlib.sha256((P/x["path"]).read_bytes()).hexdigest()!=x["sha256"]: bad.append(x["path"])
print(json.dumps({"qa":qa,"phase23_manifest_count":len(files),"phase23_manifest_failures":bad,"regional_counts":dict(scope),"crossref_counts":dict(api)},ensure_ascii=False,indent=2))
if bad or qa["status"]!="PASS": sys.exit(2)
