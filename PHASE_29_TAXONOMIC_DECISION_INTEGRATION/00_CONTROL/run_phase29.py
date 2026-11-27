import csv,json,hashlib
from pathlib import Path
from collections import defaultdict
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_29_TAXONOMIC_DECISION_INTEGRATION"
for d in ["01_INTEGRATED_DECISIONS","02_SITE_LINKAGE_REASSESSMENT","03_SITE_SUMMARY","04_REPORTS"]:(OUT/d).mkdir(parents=True,exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
def readcsv(p):
 with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def writecsv(p,rows):
 if not rows: raise RuntimeError("Refusing empty CSV: "+str(p))
 with open(p,"w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0].keys()),extrasaction="ignore");w.writeheader();w.writerows(rows)
up=[("PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE","PHASE_20_SHA256_MANIFEST.json"),("PHASE_21_SPECIES_ECOLOGICAL_EVIDENCE","PHASE_21_SHA256_MANIFEST.json"),("PHASE_22_ECOLOGICAL_TRAITS_AND_REGIONAL_EVIDENCE","PHASE_22_SHA256_MANIFEST.json"),("PHASE_24_REGIONAL_LITERATURE_VERIFICATION","PHASE_24_SHA256_MANIFEST.json"),("PHASE_25_HISTORICAL_EVIDENCE_RECONCILIATION","PHASE_25_SHA256_MANIFEST.json"),("PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION","PHASE_26_SHA256_MANIFEST.json"),("PHASE_27_UNRESOLVED_TAXON_EVIDENCE_INVESTIGATION","PHASE_27_SHA256_MANIFEST.json"),("PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION","PHASE_28_SHA256_MANIFEST.json")]
checks=[]
for folder,mn in up:
 m=json.loads((ROOT/folder/mn).read_text(encoding="utf-8-sig")); entries=m.get("files",m.get("entries",[])); bad=[]
 for e in entries:
  fp=ROOT/folder/Path(e["path"].replace("\\","/"))
  if not fp.exists() or sha(fp)!=e["sha256"]:bad.append(e["path"])
  n=e.get("bytes",e.get("size_bytes"))
  if fp.exists() and n is not None and fp.stat().st_size!=n:bad.append(e["path"]+" [SIZE]")
 checks.append({"phase":folder,"entries":len(entries),"failures":bad})
if any(x["failures"] for x in checks):raise SystemExit("UPSTREAM_MANIFEST_FAILURE "+json.dumps(checks))
p26=readcsv(ROOT/"PHASE_26_TAXONOMIC_SYNONYM_RECONCILIATION"/"01_RECONCILIATION"/"PHASE26_ALL_TAXON_RECONCILIATION.csv")
p28=readcsv(ROOT/"PHASE_28_EXTERNAL_TAXONOMIC_AUTHORITY_VERIFICATION"/"01_AUTHORITY_VERIFICATION"/"PHASE28_EXTERNAL_AUTHORITY_REGISTER.csv")
p20=readcsv(ROOT/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"/"02_SITE_TAXA"/"PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv")
sitebase=readcsv(ROOT/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE"/"01_SPATIAL_LINKAGE"/"PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv")
if len(p26)!=30 or len(p28)!=18:raise SystemExit(f"Unexpected inputs: Phase26={len(p26)} Phase28={len(p28)}")
idx=defaultdict(list)
for r in p20:
 n=(r.get("species_name_field") or "").strip().casefold()
 if n:idx[n].append(r)
explicit_alias={}
for r in p26:
 if r.get("reconciliation_status")=="DOCUMENTED_SYNONYM_AND_SITE_MATCH":
  accepted=[x.strip().casefold() for x in (r.get("synonym_accepted_names") or "").split(";") if x.strip()]
  if len(accepted)==1:explicit_alias[r["scientific_name_in_source"].casefold()]=accepted[0]
explicit_alias["coluber nummifer"]="hemorrhois nummifer"
p28map={r["scientific_name_in_source"].strip().casefold():r for r in p28}
integrated=[];links=[]
for b in p26:
 name=b["scientific_name_in_source"]; key=name.strip().casefold(); ext=p28map.get(key)
 accepted=[explicit_alias[key]] if key in explicit_alias else [key]
 matched={}
 for a in accepted:
  for hit in idx.get(a,[]):matched[(hit["candidate_id"],hit["taxon_key"])]=hit
 matched_rows=list(matched.values()); candidate_ids=sorted({x["candidate_id"] for x in matched_rows})
 occurrence_count=sum(int(float(x.get("occurrence_records_in_polygon") or 0)) for x in matched_rows)
 unique_gbif=sum(int(float(x.get("unique_gbif_ids") or 0)) for x in matched_rows)
 p26status=b.get("reconciliation_status","")
 if ext and ext.get("external_verification_status")=="TAXON_NAME_VALID_BUT_LEVANT_RECORDS_REJECTED":
  decision="REGIONAL_SOURCE_CLAIM_REJECTED_BY_TAXONOMIC_REVISION"; linkage="DO_NOT_USE_AS_CONFIRMED_LEVANT_SOURCE_EVIDENCE"
 elif matched_rows and key in explicit_alias:
  decision="DOCUMENTED_SYNONYM_TO_PHASE20_ACCEPTED_NAME"; linkage="GBIF_ACCEPTED_CONCEPT_SITE_LINK"
 elif key in explicit_alias:
  decision="DOCUMENTED_SYNONYM_NO_PHASE20_SITE_LINK"; linkage="NO_SITE_MATCH_FOUND"
 elif matched_rows and p26status=="EXACT_NAME_SITE_MATCH":
  decision="EXACT_NAME_PHASE20_SITE_LINK"; linkage="GBIF_EXACT_NAME_SITE_LINK"
 elif matched_rows and p26status=="DOCUMENTED_SYNONYM_AND_SITE_MATCH":
  decision="UPSTREAM_DOCUMENTED_SYNONYM_SITE_LINK_RETAINED"; linkage="GBIF_ACCEPTED_CONCEPT_SITE_LINK"
 elif ext and ext.get("external_verification_status") in ("UNRESOLVED_NAME","UNRESOLVED_HISTORICAL_COMBINATION","SPELLING_OR_COMBINATION_VARIANT"):
  decision="MANUAL_TAXONOMIC_REVIEW_REQUIRED"; linkage="NO_AUTOMATIC_SITE_LINK"
 elif ext:
  decision="NAME_SUPPORTED_EXTERNALLY_BUT_NO_PHASE20_SITE_LINK"; linkage="NO_SITE_MATCH_FOUND"
 elif p26status=="EXACT_NAME_SITE_MATCH":
  decision="EXACT_NAME_PHASE20_SITE_LINK"; linkage="GBIF_EXACT_NAME_SITE_LINK"
 elif p26status=="DOCUMENTED_SYNONYM_AND_SITE_MATCH":
  decision="UPSTREAM_DOCUMENTED_SYNONYM_SITE_LINK_RETAINED"; linkage="GBIF_ACCEPTED_CONCEPT_SITE_LINK"
 else:
  decision="UNRESOLVED_NO_SITE_LINK"; linkage="NO_SITE_MATCH_FOUND"
 accepted_display="; ".join(sorted({x["species_name_field"] for x in matched_rows if x.get("species_name_field")}))
 alias_display=(b.get("synonym_accepted_names") or "").strip()
 if key=="coluber nummifer": alias_display="Hemorrhois nummifer"
 integrated.append({"source_id":b["source_id"],"scientific_name_in_source":name,"source_country_scope":b.get("country_scope",""),"phase26_reconciliation_status":p26status,"phase28_external_authority_status":ext.get("external_verification_status","NOT_IN_PHASE28_SCOPE") if ext else "NOT_IN_PHASE28_SCOPE","authority_strength":ext.get("evidence_strength","") if ext else "","authority_source_urls":ext.get("authority_source_urls","") if ext else "","accepted_name_candidate_from_explicit_synonym":(accepted_display or alias_display) if key in explicit_alias else "","phase20_matched_species_name_fields":accepted_display,"decision_status":decision,"site_linkage_status":linkage,"phase20_candidate_site_ids":";".join(candidate_ids),"phase20_taxon_site_rows":len(matched_rows),"phase20_occurrence_records_raw_sum_not_deduplicated":occurrence_count,"phase20_unique_gbif_ids_raw_sum_not_deduplicated":unique_gbif,"interpretation":"Phase20 GBIF taxon/site evidence only; not the historical source locality, not proof of present occupancy, and not evidence that a source-country claim applies to a Syrian candidate site."})
 for hit in matched_rows:
  links.append({"source_id":b["source_id"],"source_taxon_name":name,"source_country_scope":b.get("country_scope",""),"phase20_candidate_id":hit["candidate_id"],"phase20_taxon_key":hit["taxon_key"],"phase20_species_name_field":hit.get("species_name_field",""),"phase20_taxon_name":hit.get("taxon_name",""),"phase20_occurrence_records_in_polygon":hit.get("occurrence_records_in_polygon",""),"phase20_unique_gbif_ids":hit.get("unique_gbif_ids",""),"link_basis":"EXPLICIT_SYNONYM" if key in explicit_alias else "EXACT_NAME","evidence_boundary":"GBIF records within candidate polygon; not historical source-site georeferencing or current occupancy."})
site_map={r.get("candidate_id"):r for r in sitebase}; per=defaultdict(list)
for l in links:per[l["phase20_candidate_id"]].append(l)
site_summary=[]
for sid,s in site_map.items():
 ls=per.get(sid,[])
 site_summary.append({"candidate_id":sid,"phase20_linked_historical_source_taxa_count":len({x["source_taxon_name"] for x in ls}),"linked_source_taxa":"; ".join(sorted({x["source_taxon_name"] for x in ls})),"phase20_gbif_taxon_site_link_rows":len(ls),"summary_interpretation":"Taxonomic overlap between historical source names and Phase20 GBIF taxon records inside this candidate polygon; not historical locality evidence, occupancy, abundance, or field priority."})
if not site_summary:raise SystemExit("No candidate site rows found")
writecsv(OUT/"01_INTEGRATED_DECISIONS"/"PHASE29_INTEGRATED_TAXON_DECISIONS.csv",integrated)
linkpath=OUT/"02_SITE_LINKAGE_REASSESSMENT"/"PHASE29_TAXON_TO_CANDIDATE_SITE_LINKS.csv"
if links:writecsv(linkpath,links)
else:
 with open(linkpath,"w",encoding="utf-8-sig",newline="") as f:csv.writer(f).writerow(["source_id","source_taxon_name","source_country_scope","phase20_candidate_id","phase20_taxon_key","phase20_species_name_field","phase20_taxon_name","phase20_occurrence_records_in_polygon","phase20_unique_gbif_ids","link_basis","evidence_boundary"])
writecsv(OUT/"03_SITE_SUMMARY"/"PHASE29_CANDIDATE_TAXON_OVERLAP_SUMMARY.csv",site_summary)
counts={}
for r in integrated:counts[r["decision_status"]]=counts.get(r["decision_status"],0)+1
summary={"phase":29,"title":"Taxonomic Decision Integration and Site-Linkage Reassessment","phase26_input_rows":len(p26),"phase28_external_authority_rows":len(p28),"integrated_source_taxa":len(integrated),"phase20_taxon_site_link_rows":len(links),"candidate_site_rows":len(site_summary),"decision_counts":counts,"upstream_manifest_checks":checks,"upstream_manifest_entries_verified":sum(x["entries"] for x in checks),"status":"PASS_WITH_SCOPE_LIMITATIONS","rules":["Only literal species_name_field matches and explicitly documented synonym-to-accepted-name links were used.","No fuzzy matching, substring matching, or inferred synonyms.","Source-country evidence is not transferred to Phase20 candidate polygons.","Phase20 links represent GBIF occurrence taxon evidence within candidate polygons only; row-level record sums are not deduplicated across taxonomic ranks.","No current occupancy, abundance, ecological suitability, or field priority inferred.","No upstream phase files modified."]}
(OUT/"04_REPORTS"/"PHASE29_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 29 — Taxonomic Decision Integration and Site-Linkage Reassessment

**Status: PASS_WITH_SCOPE_LIMITATIONS**

Integrated all 30 source-taxon rows from Phase26 with the 18 external authority decisions in Phase28. Reassessed links against Phase20 taxon/site evidence using literal species_name_field matches and explicit synonym relations only.

Decision counts:
"""+ "\n".join(f"- {k}: {v}" for k,v in sorted(counts.items()))+f"""

- Integrated historical source taxa: {len(integrated)}
- Phase20 taxon-to-candidate link rows: {len(links)}
- Candidate polygons summarized: {len(site_summary)}

## Interpretation safeguards
A Phase20 link means GBIF taxon records occur inside a candidate polygon. It does not mean the historical source locality was georeferenced to that polygon, that the source country applies to the candidate, or that the species currently occupies the site. Country scope is retained separately.

No fuzzy, substring, or speculative synonym matching was performed. Names requiring manual taxonomic review remain flagged. The Lacon graecus Levant reports rejected by the 2019 revision are not counted as confirmed regional source evidence.

## Integrity
Eight upstream manifests (Phases 20, 21, 22, 24, 25, 26, 27, 28) were verified before processing. No upstream files were modified.
"""
(OUT/"04_REPORTS"/"PHASE_29_REPORT.md").write_text(report,encoding="utf-8")
items=[OUT/"00_CONTROL"/"run_phase29.py",OUT/"00_CONTROL"/"patch_phase29.py",OUT/"01_INTEGRATED_DECISIONS"/"PHASE29_INTEGRATED_TAXON_DECISIONS.csv",linkpath,OUT/"03_SITE_SUMMARY"/"PHASE29_CANDIDATE_TAXON_OVERLAP_SUMMARY.csv",OUT/"04_REPORTS"/"PHASE29_SUMMARY.json",OUT/"04_REPORTS"/"PHASE_29_REPORT.md"]
entries=[{"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)} for p in items]
(OUT/"PHASE_29_SHA256_MANIFEST.json").write_text(json.dumps({"phase":29,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(entries),"files":entries},ensure_ascii=False,indent=2),encoding="utf-8")
bad=[e["path"] for e in entries if sha(OUT/e["path"])!=e["sha256"] or (OUT/e["path"]).stat().st_size!=e["bytes"]]
if bad:raise SystemExit("OUTPUT_HASH_FAILURE "+str(bad))
print(json.dumps({"phase":29,"status":summary["status"],"integrated_taxa":len(integrated),"phase20_taxon_site_link_rows":len(links),"candidate_sites":len(site_summary),"decision_counts":counts,"upstream_manifests_verified":len(checks),"upstream_entries_verified":sum(x["entries"] for x in checks),"output_manifest_entries":len(entries),"output_hash_failures":bad,"folder":str(OUT)},ensure_ascii=False,indent=2))
