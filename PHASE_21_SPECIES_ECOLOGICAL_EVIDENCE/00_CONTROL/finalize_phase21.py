from pathlib import Path
import pandas as pd,json,hashlib
O=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE")
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
q=O/"02_CONSERVATION_CONTEXT"/"PHASE21_IUCN_VERIFICATION_QUEUE.csv"
d=pd.read_csv(q,low_memory=False)
d["ecological_trait_evidence_status"]="NOT_ASSESSED_IN_PHASE21"
d["habitat_association_verified"]="";d["diet_or_trophic_role_verified"]="";d["reproductive_ecology_verified"]="";d["regional_distribution_verified"]=""
d.to_csv(q,index=False,encoding="utf-8-sig")
src=pd.DataFrame([
 {"source":"GBIF Species API v2","purpose":"Taxonomic name reconciliation against Catalogue of Life eXtended Release","endpoint":"https://api.gbif.org/v2/species/match","checklist_key":"7ddf754f-d193-4cc9-b351-99906754a03b","access_date_utc":"2026-11-26","access_status":"QUERIED_FOR_2262_UNIQUE_SOURCE_TAXON_KEYS","limitations":"Automated matching only; not expert taxonomic validation or ecological trait evidence.","documentation":"https://techdocs.gbif.org/en/openapi/v1/species"},
 {"source":"IUCN Red List API v4","purpose":"Independent conservation assessment verification","endpoint":"https://api.iucnredlist.org/","checklist_key":"","access_date_utc":"2026-11-26","access_status":"NOT_QUERIED_API_KEY_REQUIRED","limitations":"No API key available/used; GBIF embedded category fields remain unverified leads; IUCN API is non-commercial under its terms.","documentation":"https://api.iucnredlist.org/api-docs/index.html"},
 {"source":"GBIF taxonomy interpretation documentation","purpose":"Interpretation of COL XR and GBIF Backbone matching","endpoint":"https://techdocs.gbif.org/en/data-processing/taxonomy-interpretation","checklist_key":"","access_date_utc":"2026-11-26","access_status":"DOCUMENTATION_REVIEWED","limitations":"GBIF describes automated matching and flags fuzzy/higher-rank cases; results require expert review.","documentation":"https://techdocs.gbif.org/en/data-processing/taxonomy-interpretation"}
])
src.to_csv(O/"02_CONSERVATION_CONTEXT"/"PHASE21_SOURCE_REGISTER.csv",index=False,encoding="utf-8-sig")
sp=O/"04_REPORTS"/"PHASE21_SUMMARY.json";s=json.loads(sp.read_text(encoding="utf-8"))
s["phase_name"]="Taxonomic Reconciliation and Conservation Evidence Readiness"
s["ecological_trait_evidence_status"]="NOT_ASSESSED_IN_PHASE21"
s["ecological_trait_records_verified"]=0
s["scope_clarification"]="Phase 21 performs taxonomic reconciliation and establishes a conservation verification queue. It does not yet validate habitat, diet, reproduction, or regional ecological traits; these require a separate ecological evidence phase."
sp.write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding="utf-8")
rp=O/"04_REPORTS"/"PHASE_21_REPORT.md";t=rp.read_text(encoding="utf-8")
t=t.replace("# Phase 21 — Species Ecological Evidence and Conservation Context","# Phase 21 — Taxonomic Reconciliation and Conservation Evidence Readiness")
t=t.replace("## IUCN limitation","## Ecological evidence scope\nThis phase does not yet verify habitat associations, diet/trophic roles, reproductive ecology, or regional distribution for the taxa. These fields are explicitly marked NOT_ASSESSED_IN_PHASE21 in the conservation queue and require a dedicated follow-on evidence review.\n\n## IUCN limitation")
t=t.replace("## Integrity","## Source register\nThe source register records the GBIF COL XR matching endpoint, the GBIF taxonomy interpretation documentation, and the IUCN API access limitation.\n\n## Integrity")
rp.write_text(t,encoding="utf-8")
qp=O/"00_CONTROL"/"PHASE21_QA.json";qa=json.loads(qp.read_text(encoding="utf-8"))
qa["ecological_traits_explicitly_unassessed"]=bool((d["ecological_trait_evidence_status"]=="NOT_ASSESSED_IN_PHASE21").all())
qa["source_register_present"]=(O/"02_CONSERVATION_CONTEXT"/"PHASE21_SOURCE_REGISTER.csv").exists()
qp.write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_21_SHA256_MANIFEST.json":
  files.append({"path":f.relative_to(O).as_posix(),"bytes":f.stat().st_size,"sha256":sha(f)})
mp=O/"PHASE_21_SHA256_MANIFEST.json"
mp.write_text(json.dumps({"phase":21,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},ensure_ascii=False,indent=2),encoding="utf-8")
ok=all(sha(O/x["path"])==x["sha256"] and (O/x["path"]).stat().st_size==x["bytes"] for x in files)
print(json.dumps({"phase":21,"status":s["status"],"manifest_entries":len(files),"manifest_valid":ok,"ecological_traits_explicitly_unassessed":qa["ecological_traits_explicitly_unassessed"],"source_register_present":qa["source_register_present"]},ensure_ascii=False))
