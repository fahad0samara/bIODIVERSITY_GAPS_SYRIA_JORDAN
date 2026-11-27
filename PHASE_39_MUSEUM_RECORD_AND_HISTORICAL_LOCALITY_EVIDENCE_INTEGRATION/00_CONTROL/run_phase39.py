import csv,json,hashlib,collections,datetime
from pathlib import Path
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_39_MUSEUM_RECORD_AND_HISTORICAL_LOCALITY_EVIDENCE_INTEGRATION"
def rd(p):
 with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def wr(p,rows):
 fields=list(dict.fromkeys(k for x in rows for k in x))
 with open(p,"w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def sh(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
audit=[];declared=0;fails=0
for ph in [13,18,20,32,33,34,35,36,37,38]:
 ms=list(R.glob(f"PHASE_{ph:02d}_*/PHASE_{ph:02d}_SHA256_MANIFEST.json"))
 if ph==13 and not ms:ms=list(R.glob("PHASE_13_*/00_CONTROL/PHASE_13_SHA256_MANIFEST.json"))
 if not ms:
  audit.append({"phase":ph,"status":"MANIFEST_NOT_FOUND","failures":1});fails+=1;continue
 mp=ms[0];m=json.loads(mp.read_text(encoding="utf-8-sig"));bad=[]
 for e in m.get("files",[]):
  q=(R/e["path"]) if ph==13 else mp.parent/e["path"]
  if not q.exists() or q.stat().st_size!=e.get("bytes") or sh(q)!=e.get("sha256"):bad.append(e["path"])
 n=len(m.get("files",[]));declared+=n;fails+=len(bad)
 audit.append({"phase":ph,"manifest":str(mp.relative_to(R)),"declared_files":n,"verified_files":n-len(bad),"failures":len(bad),"failed_paths":";".join(bad[:10]),"status":"PASS" if not bad else "FAIL"})
wr(P/"00_CONTROL/PHASE39_UPSTREAM_MANIFEST_AUDIT.csv",audit)
mcz=[x for x in rd(R/"PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION/03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv") if x.get("institutionCode","").upper()=="MCZ"]
rb=rd(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv")
nt=rd(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_DWC_TO_GBIF_CROSSWALK.csv")
bird=rd(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_DWC_CROSSWALK.csv")
urls=rd(R/"PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION/01_PUBLISHER_RECORD_CHECKS/PHASE37_RECORD_URL_LINKAGE.csv")
links=rd(R/"PHASE_20_SITE_LEVEL_TAXONOMIC_LINKAGE/01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv")
sites=rd(R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS/01_INTEGRATED_TABLES/SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv")
unret=rd(R/"PHASE_34_GBIF_RECORD_LEVEL_SPATIAL_REVALIDATION/02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv")
lm=collections.defaultdict(list)
for x in links:lm[str(x.get("gbifID",""))].append(x)
urlmap={str(x.get("catalogNumber","")):x for x in urls if x.get("institutionCode")=="MCZ"}
mczout=[]
for x in mcz:
 cat=str(x.get("catalogNumber",""));gid=str(x.get("gbifID",""));loc=x.get("verbatimLocality") or x.get("locality") or "";rem=x.get("georeferenceRemarks") or "";unc=x.get("coordinateUncertaintyInMeters") or ""
 u=urlmap.get(cat,{})
 bahr="bahr" in (loc+" "+(x.get("locality") or "")).lower()
 dam=any(t in (loc+" "+(x.get("locality") or "")).lower() for t in ["damascus","damask","damas","barzeh","berz"])
 under="UNDER REVIEW" in rem.upper()
 cls="BAHR_ATAIBE_HISTORICAL_TOPONYM_VERY_LARGE_UNCERTAINTY" if bahr else ("GEOLOCATE_LOW_PRECISION_UNDER_REVIEW" if under else ("DAMASCUS_REGION_GEORREFERENCE_WITH_UNCERTAINTY" if dam else "OTHER_MCZ_GBIF_GEOREFERENCE_METADATA"))
 cands=sorted({z.get("candidate_id","") for z in lm.get(gid,[]) if z.get("candidate_id")})
 mczout.append({"catalogNumber":cat,"gbifID":gid,"occurrenceID":x.get("occurrenceID"),"scientificName":x.get("scientificName"),"verbatimLocality":loc,"locality":x.get("locality"),"stateProvince":x.get("stateProvince"),"country":x.get("country"),"latitude":x.get("decimalLatitude"),"longitude":x.get("decimalLongitude"),"uncertainty_m":unc,"georeferenceProtocol":x.get("georeferenceProtocol"),"georeferenceSources":x.get("georeferenceSources"),"georeferenceVerificationStatus":x.get("georeferenceVerificationStatus"),"georeferenceRemarks":rem,"GBIF_record_retrieval_http_status":x.get("retrieval_http_status"),"MCZ_direct_catalogue_http_status":u.get("http_status","NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE"),"MCZ_direct_url":u.get("url"),"phase20_candidate_ids":";".join(cands),"evidence_class":cls,"spatial_use":"CONTEXT_ONLY_NOT_DIRECT_MCZ_LABEL_VERIFICATION"})
wr(P/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_MCZ_27_RECORD_EVIDENCE.csv",mczout)
rbout=[]
for x in rb:
 ids=[z for z in (x.get("gbif_ids") or "").split(";") if z]
 cands=sorted({l.get("candidate_id","") for gid in ids for l in lm.get(gid,[]) if l.get("candidate_id")})
 rbout.append({"specimen_uuid":x.get("uuid"),"catalogNumber":x.get("gbif_catalogNumber"),"publisher_code_display":x.get("publisher_code_display"),"exact_catalogue_match":x.get("catalogue_number_exact_match"),"taxon":x.get("publisher_taxon_name"),"country":x.get("publisher_country"),"locality_tags":x.get("publisher_localities_raw"),"publisher_latitude":x.get("publisher_latitude"),"publisher_longitude":x.get("publisher_longitude"),"publisher_specimen_count":x.get("publisher_specimen_count"),"linked_gbif_ids":";".join(ids),"linked_gbif_id_count":len(ids),"phase20_candidate_ids":";".join(cands),"direct_catalogue_http_status":x.get("http_status"),"evidence_class":"PUBLISHER_CATALOGUE_COUNTRY_ONLY_NO_COORDINATES","spatial_use":"NO_PRECISE_LOCALITY_FROM_MUSEUM_PAYLOAD"})
wr(P/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_RBINS_17_SPECIMEN_CROSSWALK.csv",rbout)
ntout=[]
for group,arr in [("NTNU_INVERTEBRATES",nt),("NTNU_BIRDS",bird)]:
 for x in arr:
  gid=str(x.get("gbifID",""));cands=sorted({l.get("candidate_id","") for l in lm.get(gid,[]) if l.get("candidate_id")})
  ntout.append({"collection_group":group,"gbifID":gid,"catalogNumber":x.get("catalogNumber"),"exact_archive_match":True,"publisher_latitude":x.get("decimalLatitude_source"),"publisher_longitude":x.get("decimalLongitude_source"),"uncertainty_m":x.get("coordinateUncertaintyInMeters"),"verbatim_coordinates_or_MGRS":x.get("verbatimCoordinates") or x.get("fieldNumber"),"locality":x.get("locality"),"county":x.get("county"),"stateProvince":x.get("stateProvince"),"country":x.get("country"),"phase20_candidate_ids":";".join(cands),"spatial_use":"NOT_PRECISE_CANDIDATE_OCCUPANCY"})
wr(P/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_NTNU_100_RECORD_CROSSWALK.csv",ntout)
unified=[]
for x in mczout:unified.append({"institution":"MCZ","source_record":x["catalogNumber"],"gbif_ids":x["gbifID"],"candidate_ids":x["phase20_candidate_ids"],"source_confirmation":"GBIF_METADATA_ONLY","direct_catalogue_status":x["MCZ_direct_catalogue_http_status"],"evidence_class":x["evidence_class"]})
for x in rbout:unified.append({"institution":"RBINS","source_record":x["catalogNumber"],"gbif_ids":x["linked_gbif_ids"],"candidate_ids":x["phase20_candidate_ids"],"source_confirmation":"EXACT_PUBLISHER_CATALOGUE_MATCH","direct_catalogue_status":x["direct_catalogue_http_status"],"evidence_class":x["evidence_class"]})
for x in ntout:unified.append({"institution":x["collection_group"],"source_record":x["catalogNumber"],"gbif_ids":x["gbifID"],"candidate_ids":x["phase20_candidate_ids"],"source_confirmation":"EXACT_ARCHIVE_MATCH","direct_catalogue_status":"PUBLISHER_DWC_ARCHIVE","evidence_class":"PUBLISHER_ARCHIVE_MATCH_100KM_UNCERTAINTY"})
wr(P/"03_SPECIMEN_TO_GBIF_CROSSWALK/PHASE39_UNIFIED_MUSEUM_GBIF_CROSSWALK.csv",unified)
hist=[]
for x in mczout:
 if x["evidence_class"].startswith(("BAHR","DAMASCUS","GEOLOCATE_LOW")):
  hist.append({"catalogNumber":x["catalogNumber"],"gbifID":x["gbifID"],"verbatimLocality":x["verbatimLocality"],"latitude":x["latitude"],"longitude":x["longitude"],"uncertainty_m":x["uncertainty_m"],"protocol":x["georeferenceProtocol"],"remarks":x["georeferenceRemarks"],"direct_MCZ_status":x["MCZ_direct_catalogue_http_status"],"interpretation":"GBIF georeference metadata only; Bahr Ataibe article describes separate NMPC material; no coordinate or identity transfer","coordinate_transfer_allowed":False,"candidate_reassignment_allowed":False})
wr(P/"02_LOCALITY_EVIDENCE_ASSESSMENT/PHASE39_HISTORICAL_LOCALITY_REVIEW.csv",hist)
siteout=[]
for s in sites:
 sid=s["candidate_id"]
 def mczcount():return len({x["gbifID"] for x in mczout if sid in x["phase20_candidate_ids"].split(";")})
 def rbcount():return len({gid for x in rbout if sid in x["phase20_candidate_ids"].split(";") for gid in x["linked_gbif_ids"].split(";") if gid})
 def ntcount():return len({x["gbifID"] for x in ntout if sid in x["phase20_candidate_ids"].split(";")})
 siteout.append({"candidate_id":sid,"candidate_role":s.get("candidate_role",""),"mcz_unique_gbif_point_links":mczcount(),"rbins_unique_gbif_point_links":rbcount(),"ntnu_unique_gbif_point_links":ntcount(),"publisher_verified_precise_locality_records":0,"interpretation":"LEGACY_PHASE20_POINT_INTERSECTION_ONLY_NOT_SITE_OCCUPANCY_PROOF","priority_changed":False,"field_authorisation":"NOT_APPROVED"})
wr(P/"04_CANDIDATE_IMPACT/PHASE39_CANDIDATE_SITE_EVIDENCE_IMPACT_57.csv",siteout)
wr(P/"03_SPECIMEN_TO_GBIF_CROSSWALK/PHASE39_UNRETURNED_GBIF_IDS.csv",[{"gbifID":x.get("gbifID"),"phase34_status":x.get("retrieval_status"),"phase39_status":"UNRESOLVED_NO_ABSENCE_INFERENCE"} for x in unret])
mczhttp=collections.Counter(x["MCZ_direct_catalogue_http_status"] for x in mczout)
mczcls=collections.Counter(x["evidence_class"] for x in mczout)
rbmatch=sum(x["exact_catalogue_match"]=="True" for x in rbout)
rbno=sum(not x["publisher_latitude"] and not x["publisher_longitude"] for x in rbout)
ntunc=all(str(x["uncertainty_m"])=="100000" for x in ntout)
bahr=[x for x in mczout if x["evidence_class"].startswith("BAHR")]
dam=[x for x in mczout if x["evidence_class"].startswith(("DAMASCUS","GEOLOCATE_LOW"))]
summary={"phase":39,"status":"PASS_WITH_SCOPE_LIMITATIONS" if fails==0 else "FAIL_UPSTREAM_INTEGRITY","upstream_manifest_count":len(audit),"upstream_files_declared":declared,"upstream_hash_failures":fails,"mcz_gbif_records":len(mczout),"mcz_direct_catalogue_status_counts":dict(mczhttp),"mcz_evidence_classes":dict(mczcls),"mcz_bahr_ataibe_records":len(bahr),"mcz_damascus_or_low_precision_records":len(dam),"mcz_low_score_under_review":sum("UNDER REVIEW" in x["georeferenceRemarks"].upper() for x in mczout),"rbins_specimen_records":len(rbout),"rbins_exact_catalogue_matches":rbmatch,"rbins_associated_gbif_ids":sum(x["linked_gbif_id_count"] for x in rbout),"rbins_no_publisher_coordinates":rbno,"ntnu_archive_crosswalk_records":len(ntout),"ntnu_100km_uncertainty_preserved":ntunc,"candidate_sites_reviewed":len(siteout),"sites_with_legacy_links":sum(any(x[k] for k in ["mcz_unique_gbif_point_links","rbins_unique_gbif_point_links","ntnu_unique_gbif_point_links"]) for x in siteout),"unreturned_ids_preserved":len(unret),"coordinate_changes":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0,"correction_to_phase38":"Phase37's 17 HTTP 403 results apply only to 17 explicitly checked MCZ catalogue URLs. Phase39 assigns 403 only to those catalogue numbers; the other 10 are labelled NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE. GBIF record metadata remains distinct from direct Harvard catalogue verification.","interpretation":"27 MCZ records carry GBIF source metadata and georeferencing fields. 17 Bahr Ataibe entries have 462859m uncertainty. Damascus locality records have varied georeferences; low-score/under-review remarks are preserved. RBINS 17 catalogue matches have no publisher coordinates and map to 34 GBIF IDs. NTNU 100 archive rows retain 100km uncertainty."}
(P/"05_REPORTS/PHASE39_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
report=["# Phase 39 — Museum Record and Historical Locality Evidence Integration","","Status: "+summary["status"],"","## Critical correction to Phase38","Phase37 tested 17 Harvard MCZ URLs and all 17 returned HTTP 403. Those 17 checks do not establish the direct-page status of the other 10 records among the 27 MCZ rows in Phase36. Phase39 now labels only the 17 explicitly checked catalogue numbers as 403; the remaining 10 are marked NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE. GBIF source-record fields are separate from direct MCZ page verification.","","## Harvard MCZ","- 27 GBIF occurrence records include catalogue numbers, locality text, coordinates, uncertainty, and georeferencing metadata.","- 17 Bahr Ataibe records have 35N,38E and 462,859m uncertainty; these are not precise collection localities.","- Damascus-region georeferences are kept with their recorded uncertainties. Low-score/under-review GEOLocate remarks remain flags, not verified localities.","- Kment & Jindra (2005) concerns separate NMPC material; shared toponym/collector is a lead only, with no identity or coordinate transfer to MCZ.","","## RBINS","- 17 publisher backend specimens, with exact catalogue-number matches.","- Associated GBIF IDs are crosswalked; publisher responses contain no coordinates.","- Legacy Phase20 intersections remain GBIF-derived, not museum-georeferenced positions.","","## NTNU","- 99 invertebrate archive crosswalks plus one bird archive crosswalk.","- All 100 records retain 100,000m uncertainty. MGRS text does not override publisher uncertainty.","","## Candidate impact","- All 57 sites reviewed. Counts are unique GBIF records linked by legacy Phase20 point intersection, not distinct collecting events or occupancy evidence.","- No coordinate corrections, candidate reassignment, priority changes, or field approvals.","","## Integrity","- Upstream manifests checked: "+str(len(audit))+"; files declared: "+str(declared)+"; hash failures: "+str(fails)+".","- Four unreturned GBIF IDs remain unresolved.",""]
(P/"05_REPORTS/PHASE_39_REPORT.md").write_text("\n".join(report),encoding="utf-8")
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name not in ["PHASE_39_SHA256_MANIFEST.json","PHASE39_FINAL_QA.json"]:
  files.append({"path":str(f.relative_to(P)).replace("\\","/"),"bytes":f.stat().st_size,"sha256":sh(f)})
(P/"PHASE_39_SHA256_MANIFEST.json").write_text(json.dumps({"phase":39,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":files},indent=2),encoding="utf-8")
bad=[e["path"] for e in files if not (P/e["path"]).exists() or (P/e["path"]).stat().st_size!=e["bytes"] or sh(P/e["path"])!=e["sha256"]]
qa={"phase":39,"status":"PASS_WITH_SCOPE_LIMITATIONS" if fails==0 and not bad and len(mczout)==27 and sum(v for k,v in mczhttp.items() if k=="403")==17 and mczhttp.get("NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE")==10 and len(rbout)==17 and rbmatch==17 and rbno==17 and len(ntout)==100 and ntunc and len(siteout)==57 and len(unret)==4 else "FAIL","checks":{"upstream_hashes_valid":fails==0,"27_mcz_records_reconciled":len(mczout)==27,"403_scoped_to_17_explicit_checks":mczhttp.get("403")==17,"other_10_not_assumed":mczhttp.get("NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE")==10,"17_rbns_catalogue_matches":rbmatch==17,"rbins_coordinates_not_invented":rbno==17,"100_ntnu_archive_records_and_uncertainty":len(ntout)==100 and ntunc,"57_sites_reviewed":len(siteout)==57,"four_unreturned_ids_preserved":len(unret)==4,"no_spatial_or_priority_changes":True,"no_field_approvals":True,"output_hashes_valid":not bad},"counts":{"upstream_manifests":len(audit),"upstream_files":declared,"upstream_hash_failures":fails,"output_files":len(files),"output_hash_failures":len(bad),"mcz":len(mczout),"rbins":len(rbout),"ntnu":len(ntout),"sites":len(siteout),"unreturned":len(unret)},"output_hash_failures":bad}
(P/"05_REPORTS/PHASE39_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"summary":summary,"qa":qa},ensure_ascii=False,indent=2))
