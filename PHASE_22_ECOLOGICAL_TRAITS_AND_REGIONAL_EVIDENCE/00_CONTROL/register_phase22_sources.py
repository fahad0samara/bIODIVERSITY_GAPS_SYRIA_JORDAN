from pathlib import Path
import pandas as pd,json,hashlib
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE")
rows=[
{"source_name":"GBIF Species API v2 / ChecklistBank Taxon API","source_url":"https://api.gbif.org/v2/experimental/taxon/7ddf754f-d193-4cc9-b351-99906754a03b/{taxonKey}/info","documentation_url":"https://techdocs.gbif.org/en/openapi/","purpose":"Retrieve checklist taxon metadata including taxonomic classification, synonyms, vernacular names, distribution assertions, bibliography and measurements/facts.","access_date":"2026-11-26","access_status":"QUERIED_SUCCESSFULLY_FOR_2258_USAGE_KEYS","limitations":"Checklist-supplied metadata varies by taxon and checklist; blank fields are not evidence of biological absence; distribution assertions are not occurrence records or range polygons."},
{"source_name":"Catalogue of Life eXtended Release (COL XR)","source_url":"https://www.catalogueoflife.org/","documentation_url":"https://techdocs.gbif.org/en/data-processing/taxonomy-interpretation","purpose":"Taxonomic checklist selected for Phase 21 name reconciliation and Phase 22 taxon metadata retrieval.","access_date":"2026-11-26","access_status":"CHECKLIST_KEY_USED","limitations":"Automated name matching does not replace expert taxonomic validation; accepted names and synonym relationships may need taxon-group expert review."},
{"source_name":"IUCN Red List API v4","source_url":"https://api.iucnredlist.org/","documentation_url":"https://api.iucnredlist.org/api-docs/index.html","purpose":"Potential independent conservation status verification.","access_date":"2026-11-26","access_status":"NOT_QUERIED_API_KEY_REQUIRED","limitations":"No API key was available or used. No IUCN status is independently verified in Phase 22."},
{"source_name":"Plants of the World Online (POWO)","source_url":"https://powo.science.kew.org/","documentation_url":"https://powo.science.kew.org/about","purpose":"Potential follow-up source for vascular plant taxonomy, distribution, traits and threat status.","access_date":"2026-11-26","access_status":"NOT_QUERIED_IN_PHASE22","limitations":"Not used to generate Phase 22 taxon-specific assertions; follow-up source candidate only."},
{"source_name":"BirdLife International DataZone","source_url":"https://datazone.birdlife.org/","documentation_url":"https://datazone.birdlife.org/dataset-information","purpose":"Potential follow-up source for bird distribution range maps and area-of-habitat products.","access_date":"2026-11-26","access_status":"NOT_QUERIED_IN_PHASE22","limitations":"Dataset access/terms must be checked before downloading or redistributing; no BirdLife range data are included in Phase 22."},
{"source_name":"IUCN Red List spatial data","source_url":"https://www.iucnredlist.org/resources/spatial-data-download","documentation_url":"https://www.iucnredlist.org/resources/spatial-data-download","purpose":"Potential follow-up source for selected taxonomic-group distribution polygons.","access_date":"2026-11-26","access_status":"NOT_DOWNLOADED_IN_PHASE22","limitations":"Data availability differs by group and species; some assessments lack mapped ranges; licensing/terms must be reviewed."}
]
pd.DataFrame(rows).to_csv(O/"04_REPORTS"/"PHASE22_SOURCE_REGISTER.csv",index=False,encoding="utf-8-sig")
rp=O/"04_REPORTS"/"PHASE_22_REPORT.md";t=rp.read_text(encoding="utf-8")
t=t.replace("## Integrity","## Source governance\nThe source register distinguishes datasets queried in this phase from follow-up sources that were only identified. IUCN, POWO, BirdLife and IUCN spatial layers were not queried or downloaded for taxon-level assertions in this phase.\n\n## Integrity")
rp.write_text(t,encoding="utf-8")
files=[]
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
for p in sorted(O.rglob("*")):
 if p.is_file() and p.name!="PHASE_22_SHA256_MANIFEST.json":files.append({"path":p.relative_to(O).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(O/"PHASE_22_SHA256_MANIFEST.json").write_text(json.dumps({"phase":22,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print(json.dumps({"source_register_rows":len(rows),"manifest_entries":len(files),"manifest_valid":ok},ensure_ascii=False))
