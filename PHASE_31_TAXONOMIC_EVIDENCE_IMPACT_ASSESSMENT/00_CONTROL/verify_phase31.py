import csv,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");OUT=ROOT/"PHASE_31_TAXONOMIC_EVIDENCE_IMPACT_ASSESSMENT"
PHASES={20:"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE",21:"PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE",22:"PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE",24:"PHASE_24_REGIONAL_LITERATURE_VERIFICATION",25:"PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION",26:"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION",27:"PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION",28:"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION",29:"PHASE_29_TAXONOMIC_DECISION_INTEGRATION",30:"PHASE_30_LIVE_GBIF_COL_TAXONOMIC_RECONCILIATION"}
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def rows(p):return list(csv.DictReader(p.open(encoding="utf-8-sig",newline="")))
up=[]
for n,folder in PHASES.items():
 base=ROOT/folder;m=json.loads((base/f"PHASE_{n}_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"));es=m.get("files",m.get("entries",[]));bad=[]
 for e in es:
  p=base/e["path"].replace("\\","/")
  if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=int(e.get("bytes",e.get("size_bytes",p.stat().st_size))):bad.append(e["path"])
 up.append({"phase":n,"entries":len(es),"failures":bad})
source=rows(OUT/"01_SOURCE_IMPACT/PHASE31_SOURCE_TAXON_IMPACT_REGISTER.csv")
links=rows(OUT/"02_SITE_LINK_IMPACT/PHASE31_EXISTING_SITE_LINK_IMPACT.csv")
sites=rows(OUT/"02_SITE_LINK_IMPACT/PHASE31_CANDIDATE_SITE_IMPACT_SUMMARY.csv")
cross=rows(OUT/"03_COUNTRY_SCOPE_AUDIT/PHASE31_CROSS_COUNTRY_EVIDENCE_GUARDRAILS.csv")
summary=json.loads((OUT/"04_REPORTS/PHASE31_SUMMARY.json").read_text(encoding="utf-8"))
checks={"source_rows_30":len(source)==30,"unique_taxa_29":len(set(x["source_scientific_name"] for x in source))==29,
"existing_site_links_32":len(links)==32,"candidate_sites_57":len(sites)==57,"cross_country_rows_12":len(cross)==12,
"jordan_source_to_syrian_candidate_rows_4":sum(1 for x in source if x["source_country_scope"]=="JORDAN" and x["phase29_candidate_site_ids"])==4,
"all_candidate_site_ids_unchanged":all(x["phase31_candidate_ids_unchanged"]=="True" for x in sites),
"no_nonexact_matches_added_as_site_links":all(x["phase31_linkage_handling"]!="NO AUTOMATIC TAXONOMIC PROMOTION; HUMAN REVIEW REQUIRED" for x in links),
"upstream_manifests_10":len(up)==10,"upstream_hashes_clean":all(not x["failures"] for x in up)}
qa={"phase":31,"qa_completed_utc":datetime.now(timezone.utc).isoformat(),"status":"PASS_WITH_SCOPE_LIMITATIONS" if all(checks.values()) else "FAIL",
"checks":checks,"upstream_manifest_entries_verified":sum(x["entries"] for x in up),"upstream_audits":up}
(OUT/"04_REPORTS/PHASE31_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
entries=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_31_SHA256_MANIFEST.json":entries.append({"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_31_SHA256_MANIFEST.json").write_text(json.dumps({"phase":31,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},indent=2),encoding="utf-8")
m=json.loads((OUT/"PHASE_31_SHA256_MANIFEST.json").read_text(encoding="utf-8"));bad=[]
for e in m["files"]:
 p=OUT/e["path"]
 if not p.is_file() or sha(p)!=e["sha256"] or p.stat().st_size!=e["bytes"]:bad.append(e["path"])
print(json.dumps({"qa_status":qa["status"],"checks":checks,"upstream_entries":qa["upstream_manifest_entries_verified"],"phase31_manifest_files":len(entries),"phase31_hash_failures":bad},ensure_ascii=False),flush=True)
