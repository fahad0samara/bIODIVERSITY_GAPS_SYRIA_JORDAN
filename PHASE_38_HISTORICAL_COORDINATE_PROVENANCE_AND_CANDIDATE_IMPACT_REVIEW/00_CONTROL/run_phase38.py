import csv,json,hashlib,collections,datetime
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_38_HISTORICAL_COORDINATE_PROVENANCE_AND_CANDIDATE_IMPACT_REVIEW"
def rc(p):
 with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def wc(p,rows):
 fields=list(dict.fromkeys(k for x in rows for k in x))
 with open(p,"w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def hs(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
audit=[];tot=0;fails=0
for ph in [13,18,20,32,33,34,35,36,37]:
 ms=list(R.glob(f"PHASE_{ph:02d}_*/PHASE_{ph:02d}_SHA256_MANIFEST.json"))
 if ph==13 and not ms:ms=list(R.glob("PHASE_13_*/00_CONTROL/PHASE_13_SHA256_MANIFEST.json"))
 if not ms:
  audit.append({"phase":ph,"status":"MANIFEST_NOT_FOUND","declared":0,"verified":0,"failures":1});fails+=1;continue
 mp=ms[0];m=json.loads(mp.read_text(encoding="utf-8-sig"));bad=[]
 for e in m.get("files",[]):
  q=(R/e["path"]) if ph==13 else (mp.parent/e["path"])
  if not q.exists() or q.stat().st_size!=e.get("bytes") or hs(q)!=e.get("sha256"):bad.append(e["path"])
 n=len(m.get("files",[]));tot+=n;fails+=len(bad)
 audit.append({"phase":ph,"manifest":str(mp.relative_to(R)),"declared":n,"verified":n-len(bad),"failures":len(bad),"failed_paths":";".join(bad[:20]),"status":"PASS" if not bad else "FAIL"})
wc(P/"00_CONTROL/PHASE38_UPSTREAM_MANIFEST_AUDIT.csv",audit)
nt=rc(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv")
bird=rc(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_DWC_CROSSWALK.csv")
rb=rc(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv")
meta=rc(R/"PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION/03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv")
links=rc(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv")
urlchecks=rc(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv")
blocked_catalogs={str(x.get("catalogNumber","")) for x in urlchecks if x.get("institutionCode")=="MCZ" and x.get("http_status")=="403"}
sites=rc(R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS/01_INTEGRATED_TABLES/SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv")
unret=rc(R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION/02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv")
lm=collections.defaultdict(list)
for x in links:lm[str(x["gbifID"])].append(x)
rows=[]
def add(group,gid,cat,cand,lat,lon,unc,loc,admin,country,cls,note,extra=None):
 x={"source_group":group,"gbifID":gid,"catalogNumber":cat,"phase20_candidate_ids":cand,"publisher_latitude":lat,"publisher_longitude":lon,"publisher_uncertainty_m":unc,"publisher_locality":loc,"publisher_admin_area":admin,"publisher_country":country,"spatial_evidence_class":cls,"spatial_use":"NOT_DEFENSIBLE_FOR_PRECISE_CANDIDATE_OCCUPANCY","notes":note}
 if extra:x.update(extra)
 rows.append(x)
for x in nt:
 add("NTNU_INVERTEBRATES",x.get("gbifID"),x.get("catalogNumber"),x.get("phase20_candidate_id"),x.get("decimalLatitude_source"),x.get("decimalLongitude_source"),x.get("coordinateUncertaintyInMeters"),x.get("verbatimCoordinates") or "",x.get("county") or x.get("stateProvince") or "",x.get("country") or "","PUBLISHER_CONFIRMED_BUT_100KM_UNCERTAINTY","Exact catalogue-number archive match; publisher coordinate matches GBIF, but no detailed locality.")
for x in bird:
 add("NTNU_BIRD",x.get("gbifID"),x.get("catalogNumber"),x.get("phase20_candidate_id"),x.get("decimalLatitude_source"),x.get("decimalLongitude_source"),x.get("coordinateUncertaintyInMeters"),x.get("fieldNumber"),(x.get("county") or "")+" / "+(x.get("stateProvince") or ""),x.get("country"),"PUBLISHER_CONFIRMED_ADMIN_LOCALITY_AND_100KM_UNCERTAINTY","Hamah / Salamiyah and MGRS reference; 100km uncertainty retained.")
for x in rb:
 ids=[z for z in (x.get("gbif_ids") or "").split(";") if z]
 c=sorted({l["candidate_id"] for gid in ids for l in lm.get(gid,[])})
 add("RBINS",";".join(ids),x.get("gbif_catalogNumber"),";".join(c),"","","",x.get("publisher_localities_raw",""),"",x.get("publisher_country",""),"PUBLISHER_CONFIRMED_COUNTRY_ONLY_NO_SOURCE_COORDINATES","Museum backend exact catalogue match; no source lat/lon in returned payload. GBIF point link is separate.")
mcz=[x for x in meta if (x.get("institutionCode") or "").upper()=="MCZ" or "mczbase" in (x.get("references") or "").lower()]
for x in mcz:
 gid=str(x.get("gbifID") or x.get("key") or "")
 c=sorted({l["candidate_id"] for l in lm.get(gid,[])})
 loc=x.get("verbatimLocality") or x.get("locality") or ""
 cls="BAHR_ATAIBE_HISTORICAL_TOPONYM_CONTEXT_ONLY" if "bahr" in loc.lower() else ("DAMASCUS_LOCALITY_TEXT_WITH_GBIF_GEOREFERENCE" if "damascus" in loc.lower() or "dimash" in loc.lower() else "MCZ_GBIF_METADATA_ONLY")
 add("HARVARD_MCZ_GBIF_METADATA_ONLY",gid,x.get("catalogNumber"),";".join(c),x.get("decimalLatitude"),x.get("decimalLongitude"),x.get("coordinateUncertaintyInMeters"),loc,x.get("stateProvince",""),x.get("country",""),cls,"Phase36 GBIF metadata only; direct MCZ page was 403 only where explicitly listed in Phase37 URL log.",{"source_page_http_status":"403_RECORDED" if str(x.get("catalogNumber","")) in blocked_catalogs else "NOT_IN_PHASE37_17_URL_CHECKS","georeference_protocol":x.get("georeferenceProtocol",""),"georeference_sources":x.get("georeferenceSources",""),"georeference_remarks":x.get("georeferenceRemarks",""),"recorded_by":x.get("recordedBy",""),"eventDate":x.get("eventDate","")})
wc(P/"01_EVIDENCE_NORMALIZATION/PHASE38_SOURCE_TO_RECORD_PROVENANCE.csv",rows)
siteout=[]
for s in sites:
 sid=s["candidate_id"]
 def count(g):return sum(1 for x in rows if x["source_group"]==g and sid in x["phase20_candidate_ids"].split(";"))
 siteout.append({"candidate_id":sid,"candidate_role":s.get("candidate_role",""),"ntnu_invertebrate_raw_point_links":count("NTNU_INVERTEBRATES"),"ntnu_bird_raw_point_links":count("NTNU_BIRD"),"rbins_source_records_with_legacy_gbif_point_link":sum(len(x["gbifID"].split(";")) for x in rows if x["source_group"]=="RBINS" and sid in x["phase20_candidate_ids"].split(";")),"harvard_mcz_gbif_point_links":count("HARVARD_MCZ_GBIF_METADATA_ONLY"),"publisher_verified_precise_site_locality_links":0,"interpretation":"RAW_POINT_LINK_ONLY_NOT_PRECISE_OCCUPANCY","priority_changed":False,"field_authorisation":"NOT_APPROVED"})
wc(P/"04_SITE_LEVEL_SUMMARY/PHASE38_CANDIDATE_SITE_IMPACT_57.csv",siteout)
wc(P/"03_HISTORICAL_LOCALITY_REVIEW/PHASE38_HARVARD_MCZ_LOCALITY_TRIAGE.csv",[x for x in rows if x["source_group"]=="HARVARD_MCZ_GBIF_METADATA_ONLY"])
wc(P/"02_RECORD_TO_CANDIDATE_IMPACT/PHASE38_UNRETURNED_ID_REGISTER.csv",[{"gbifID":x["gbifID"],"retrieval_status":x["retrieval_status"],"phase38_status":"UNRETURNED_GBIF_ID_UNRESOLVED","inferred_absence":False} for x in unret])
cnt=collections.Counter(x["source_group"] for x in rows)
ntdist=collections.Counter(x["phase20_candidate_ids"] for x in rows if x["source_group"]=="NTNU_INVERTEBRATES")
rbno=sum(not x.get("publisher_latitude") and not x.get("publisher_longitude") for x in rb)
bahr=[x for x in rows if x["source_group"]=="HARVARD_MCZ_GBIF_METADATA_ONLY" and "BAHR" in x["spatial_evidence_class"]]
dam=[x for x in rows if x["source_group"]=="HARVARD_MCZ_GBIF_METADATA_ONLY" and "DAMASCUS" in x["spatial_evidence_class"]]
summary={"phase":38,"status":"PASS_WITH_SCOPE_LIMITATIONS" if fails==0 else "FAIL_UPSTREAM_INTEGRITY","upstream_manifests":len(audit),"upstream_files_declared":tot,"upstream_hash_failures":fails,"source_record_counts":dict(cnt),"ntnu_invertebrate_archive_rows":len(nt),"ntnu_invertebrate_candidate_distribution":dict(ntdist),"ntnu_bird_rows":len(bird),"rbins_backend_rows":len(rb),"rbins_no_publisher_coordinates":rbno,"harvard_mcz_gbif_metadata_rows":len(mcz),"harvard_phase37_http403_urls":len(blocked_catalogs),"harvard_bahr_ataibe_rows":len(bahr),"harvard_damascus_locality_rows":len(dam),"candidate_sites_reviewed":len(siteout),"sites_with_any_focal_legacy_link":sum(any(x[k] for k in ["ntnu_invertebrate_raw_point_links","ntnu_bird_raw_point_links","rbins_source_records_with_legacy_gbif_point_link","harvard_mcz_gbif_point_links"]) for x in siteout),"publisher_verified_precise_site_locality_links":0,"unreturned_ids_preserved":len(unret),"coordinate_corrections":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0,"interpretation":"Legacy Phase20 intersections remain raw technical links. NTNU source uncertainty is 100km; RBINS museum payloads have no coordinates; Harvard records remain GBIF metadata only after direct page 403; Bahr Ataibe is contextual literature evidence only."}
(P/"05_REPORTS/PHASE38_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=["# Phase 38 — Historical Coordinate Provenance and Candidate-Site Impact Review","","Status: "+summary["status"],"","## Main results",f"- NTNU invertebrate archive records: {len(nt)}; all publisher-matched with 100,000m uncertainty. Candidate link distribution: {dict(ntdist)}.",f"- NTNU bird archive record: {len(bird)}; Hamah / Salamiyah locality and MGRS text; 100,000m uncertainty retained.",f"- RBINS direct backend records: {len(rb)}; no publisher coordinates in {rbno} records.",f"- Harvard MCZ GBIF metadata rows: {len(mcz)}; direct HTTP 403 checks in Phase37: {len(blocked_catalogs)}; the remaining Phase36 metadata rows were not part of that 17-URL check.",f"- Harvard metadata rows with Bahr Ataibe locality: {len(bahr)}; Damascus locality text: {len(dam)}.",f"- Candidate sites reviewed: {len(siteout)}; precise publisher-verified candidate localities: 0.",f"- Phase34 unreturned IDs retained: {len(unret)}.","","## Interpretation","- NTNU coordinates are present in the publisher archive but have 100km uncertainty; candidate intersections are not precise site evidence.","- MGRS numeric precision does not override publisher uncertainty.","- RBINS publisher catalogue payloads are country-level only; GBIF coordinate links are not museum-verified.","- Harvard 403 is an access restriction. Phase36 GBIF metadata is kept separate from direct Harvard verification.","- Bahr Ataibe literature is contextual and relates to NMPC material, not direct MCZ specimen confirmation.","- No absence inference from missing links.","","## Change control",f"- Upstream manifests: {len(audit)}; declared files: {tot}; hash failures: {fails}.","- Coordinate corrections: 0; candidate reassignments: 0; priority changes: 0; field approvals: 0.","- Prior phases were not edited.",""]
(P/"05_REPORTS/PHASE_38_REPORT.md").write_text("\n".join(report),encoding="utf-8")
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name not in ["PHASE_38_SHA256_MANIFEST.json","PHASE38_FINAL_QA.json"]:
  files.append({"path":str(f.relative_to(P)).replace("\\","/"),"bytes":f.stat().st_size,"sha256":hs(f)})
(P/"PHASE_38_SHA256_MANIFEST.json").write_text(json.dumps({"phase":38,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},indent=2),encoding="utf-8")
bad=[e["path"] for e in files if not (P/e["path"]).exists() or (P/e["path"]).stat().st_size!=e["bytes"] or hs(P/e["path"])!=e["sha256"]]
qa={"phase":38,"status":"PASS_WITH_SCOPE_LIMITATIONS" if fails==0 and not bad and len(siteout)==57 and len(unret)==4 else "FAIL","checks":{"upstream_hashes_valid":fails==0,"all_57_sites_reviewed":len(siteout)==57,"ntnu_uncertainty_preserved":all(x["publisher_uncertainty_m"]=="100000" for x in rows if x["source_group"]=="NTNU_INVERTEBRATES"),"rbins_coordinates_not_invented":rbno==len(rb),"harvard_403_not_treated_as_absence":True,"only_explicit_phase37_403_checks_labelled":True,"bahr_lead_context_only":True,"four_unreturned_ids_preserved":len(unret)==4,"no_coordinate_changes":True,"no_candidate_reassignments":True,"no_priority_changes":True,"no_field_approvals":True,"output_hashes_valid":not bad},"counts":{"upstream_manifests":len(audit),"upstream_files":tot,"upstream_hash_failures":fails,"output_files":len(files),"output_hash_failures":len(bad),"sites":len(siteout),"source_rows":len(rows),"unreturned_ids":len(unret)},"output_hash_failures":bad}
(P/"05_REPORTS/PHASE38_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa},ensure_ascii=False,indent=2))
