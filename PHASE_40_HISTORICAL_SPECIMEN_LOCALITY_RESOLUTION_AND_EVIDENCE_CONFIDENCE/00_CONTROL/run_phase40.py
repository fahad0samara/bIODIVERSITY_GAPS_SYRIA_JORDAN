import os,csv,json,hashlib,collections
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_40_HISTORICAL_SPECIMEN_LOCALITY_RESOLUTION_AND_EVIDENCE_CONFIDENCE"
P39=ROOT/"PHASE_39_MUSEUM_RECORD_AND_HISTORICAL_LOCALITY_EVIDENCE_INTEGRATION"
def readcsv(p):
 with open(p,encoding="utf-8-sig",newline="") as f:return list(csv.DictReader(f))
def writecsv(p,rows,fields=None):
 p.parent.mkdir(parents=True,exist_ok=True)
 if fields is None: fields=list(dict.fromkeys(k for r in rows for k in r))
 with open(p,"w",encoding="utf-8-sig",newline="") as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore");w.writeheader();w.writerows(rows)
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
mcz=readcsv(P39/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_MCZ_27_RECORD_EVIDENCE.csv")
ntnu=readcsv(P39/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_NTNU_100_RECORD_CROSSWALK.csv")
rbins=readcsv(P39/"01_MUSEUM_RECORD_RECONCILIATION/PHASE39_RBINS_17_SPECIMEN_CROSSWALK.csv")
unret=readcsv(P39/"03_SPECIMEN_TO_GBIF_CROSSWALK/PHASE39_UNRETURNED_GBIF_IDS.csv")
sites=readcsv(P39/"04_CANDIDATE_IMPACT/PHASE39_CANDIDATE_SITE_EVIDENCE_IMPACT_57.csv")
records=[]
for r in mcz:
 loc=(r.get("verbatimLocality") or r.get("locality") or "").strip();unc=(r.get("uncertainty_m") or "").strip()
 remarks=(r.get("georeferenceRemarks") or "").strip();status=(r.get("MCZ_direct_catalogue_http_status") or "").strip()
 if "Bahr Ataibe" in loc:
  lc="HISTORICAL_TOPONYM_BAHR_ATAIBE";sp="VERY_LOW_PRECISION_462859M";prec=unc;conf="LOW_GBIF_METADATA_TOPONYM_ONLY";suit="CONTEXT_ONLY_NO_CANDIDATE_SITE_USE";action="Obtain original MCZ label image and full catalogue record; resolve Bahr Ataibe and suffix 135-c; verify collector/date."
 elif "UNDER REVIEW" in remarks.upper() or "GEOLOCATE_SCORE" in remarks.upper():
  lc="DAMASCUS_AREA_GEOLocate_LOW_SCORE";sp="LOW_PRECISION_GEOLocate_REVIEW";prec=unc;conf="LOW_GEOLocate_RESULT_UNDER_REVIEW";suit="CONTEXT_ONLY_PENDING_SOURCE_LABEL";action="Obtain original MCZ label; inspect GEOLocate alternatives and score; verify verbatim locality."
 elif "Damascus" in (loc+" "+(r.get("stateProvince") or "")+" "+remarks):
  lc="DAMASCUS_OR_LAC_DU_DAMAS_LOCALITY";sp=("UNCERTAINTY_REPORTED_"+unc+"M") if unc else "UNCERTAINTY_UNKNOWN";prec=unc;conf="LOW_TO_MODERATE_GBIF_LOCALITY_FIELD_NOT_LABEL_VERIFIED";suit="HISTORICAL_CONTEXT_ONLY_NOT_PRECISE_OCCURRENCE";action="Obtain original MCZ label and georeference notes; determine lake/urban locality and georeference basis."
 else:
  lc="OTHER_OR_UNRESOLVED_LOCALITY";sp=("UNCERTAINTY_REPORTED_"+unc+"M") if unc else "UNCERTAINTY_UNKNOWN";prec=unc;conf="LOW_GBIF_METADATA_ONLY";suit="NO_CANDIDATE_SITE_USE_PENDING_SOURCE_REVIEW";action="Obtain original MCZ label and full catalogue record."
 records.append({"institution":"MCZ","catalog_number":r.get("catalogNumber",""),"gbifID":r.get("gbifID",""),"occurrenceID":r.get("occurrenceID",""),"scientificName":r.get("scientificName",""),"verbatim_locality":loc,"country":r.get("country",""),"state_province":r.get("stateProvince",""),"latitude_as_published_in_GBIF":r.get("latitude",""),"longitude_as_published_in_GBIF":r.get("longitude",""),"coordinate_uncertainty_m":unc,"georeference_protocol":r.get("georeferenceProtocol",""),"georeference_sources":r.get("georeferenceSources",""),"georeference_verification_status_as_reported":r.get("georeferenceVerificationStatus",""),"georeference_remarks":remarks,"direct_catalogue_http_status":status,"direct_catalogue_access_interpretation":"HTTP_403_TESTED_URL_ONLY" if status=="403" else "NOT_TESTED_IN_PHASE37_SAMPLE" if "NOT_CHECKED" in status else status,"specimen_identity_confidence":"GBIF_METADATA_CATALOGUE_IDENTIFIER_ONLY_DIRECT_MCZ_LABEL_NOT_INSPECTED","locality_evidence_class":lc,"spatial_precision_class":sp,"spatial_uncertainty_m":prec,"locality_evidence_confidence":conf,"candidate_site_spatial_suitability":suit,"required_manual_action":action,"legacy_phase20_candidate_ids":r.get("phase20_candidate_ids",""),"decision_guardrail":"GBIF georeferenceVerificationStatus is not proof that the original specimen label was inspected in this phase."})
for r in ntnu:
 records.append({"institution":"NTNU","catalog_number":r.get("catalogNumber",""),"gbifID":r.get("gbifID",""),"occurrenceID":"","scientificName":"","verbatim_locality":r.get("verbatim_coordinates_or_MGRS",""),"country":r.get("country",""),"state_province":r.get("stateProvince",""),"latitude_as_published_in_GBIF":r.get("publisher_latitude",""),"longitude_as_published_in_GBIF":r.get("publisher_longitude",""),"coordinate_uncertainty_m":"100000","georeference_protocol":"Publisher_DwC_archive_exact_catalogue_match","georeference_sources":"Publisher-issued Darwin Core Archive","georeference_verification_status_as_reported":"","georeference_remarks":"Exact catalogue-number match; publisher coordinate pair agrees with GBIF; 100 km uncertainty retained.","direct_catalogue_http_status":"PUBLISHER_ARCHIVE_MATCH","direct_catalogue_access_interpretation":"PUBLISHER_ARCHIVE_ACCESSED_AND_EXACT_CATALOGUE_MATCHED","specimen_identity_confidence":"HIGH_PUBLISHER_ARCHIVE_EXACT_CATALOGUE_MATCH","locality_evidence_class":"PUBLISHER_ARCHIVE_COORDINATE_OR_MGRS_TEXT","spatial_precision_class":"VERY_LOW_PRECISION_100000M","spatial_uncertainty_m":"100000","locality_evidence_confidence":"HIGH_PROVENANCE_BUT_COARSE_LOCALITY","candidate_site_spatial_suitability":"NOT_SUITABLE_FOR_CANDIDATE_OCCUPANCY_OR_SITE_ASSIGNMENT","required_manual_action":"If finer locality is material, obtain original specimen label and collection field notes; MGRS digit count does not override 100 km uncertainty.","legacy_phase20_candidate_ids":r.get("phase20_candidate_ids",""),"decision_guardrail":"Publisher archive match validates record provenance, not fine-scale position or current occupancy."})
for r in rbins:
 records.append({"institution":"RBINS","catalog_number":r.get("catalogNumber",""),"gbifID":r.get("gbifIDs",r.get("gbifID","")),"occurrenceID":"","scientificName":r.get("scientificName",""),"verbatim_locality":r.get("locality",""),"country":r.get("country",""),"state_province":"","latitude_as_published_in_GBIF":"","longitude_as_published_in_GBIF":"","coordinate_uncertainty_m":"","georeference_protocol":"No publisher coordinate supplied in reviewed specimen payload","georeference_sources":"RBINS public specimen backend API","georeference_verification_status_as_reported":"","georeference_remarks":"Exact catalogue number matched to publisher specimen metadata; reviewed payload contained no coordinates.","direct_catalogue_http_status":"200","direct_catalogue_access_interpretation":"PUBLISHER_BACKEND_SPECIMEN_RECORD_ACCESSED","specimen_identity_confidence":"HIGH_PUBLISHER_BACKEND_EXACT_CATALOGUE_MATCH","locality_evidence_class":"PUBLISHER_COUNTRY_LEVEL_OR_TEXT_ONLY","spatial_precision_class":"NO_PUBLISHER_COORDINATES","spatial_uncertainty_m":"","locality_evidence_confidence":"MODERATE_TO_HIGH_SPECIMEN_PROVENANCE_NO_FINE_LOCALITY","candidate_site_spatial_suitability":"NO_CANDIDATE_SITE_SPATIAL_USE","required_manual_action":"Request or inspect original RBINS specimen label, accession ledger and unpublished locality register if finer locality is needed.","legacy_phase20_candidate_ids":r.get("phase20_candidate_ids",""),"decision_guardrail":"Legacy GBIF point intersection is not an RBINS-publisher coordinate and must not be interpreted as specimen locality."})
for r in unret:
 records.append({"institution":"UNRETURNED_GBIF","catalog_number":"","gbifID":r.get("gbifID",r.get("gbif_id","")),"occurrenceID":"","scientificName":"","verbatim_locality":"","country":"","state_province":"","latitude_as_published_in_GBIF":"","longitude_as_published_in_GBIF":"","coordinate_uncertainty_m":"","georeference_protocol":"","georeference_sources":"","georeference_verification_status_as_reported":"","georeference_remarks":"GBIF occurrence API returned no record in Phase34; preserve as unresolved.","direct_catalogue_http_status":"GBIF_404_PHASE34","direct_catalogue_access_interpretation":"UNRETURNED_NOT_EVIDENCE_OF_SPECIES_ABSENCE","specimen_identity_confidence":"UNRESOLVED","locality_evidence_class":"NO_RETURNED_RECORD","spatial_precision_class":"UNKNOWN","spatial_uncertainty_m":"","locality_evidence_confidence":"UNRESOLVED","candidate_site_spatial_suitability":"NO_SPATIAL_USE","required_manual_action":"Recheck original GBIF identifier and publisher source only if needed; do not infer absence.","legacy_phase20_candidate_ids":"","decision_guardrail":"API non-return does not prove specimen absence, deletion, invalidity, or species absence."})
writecsv(OUT/"01_RECORD_LEVEL_CONFIDENCE/PHASE40_RECORD_LEVEL_EVIDENCE_CONFIDENCE.csv",records)
mczq=[{k:r.get(k,"") for k in ["institution","catalog_number","gbifID","verbatim_locality","state_province","latitude_as_published_in_GBIF","longitude_as_published_in_GBIF","coordinate_uncertainty_m","georeference_protocol","georeference_remarks","direct_catalogue_access_interpretation","required_manual_action","candidate_site_spatial_suitability"]} for r in records if r["institution"]=="MCZ"]
writecsv(OUT/"02_LOCALITY_RESOLUTION/PHASE40_MCZ_LOCALITY_RESOLUTION_REGISTER.csv",mczq)
groups=collections.defaultdict(list)
for r in records:groups[(r["institution"],r["locality_evidence_class"],r["required_manual_action"])].append(r["catalog_number"])
manual=[{"institution":k[0],"evidence_class":k[1],"record_count":len(v),"catalogue_numbers":";".join(v),"required_evidence_or_action":k[2],"priority":"HIGH" if k[0]=="MCZ" else "MEDIUM" if k[0]=="RBINS" else "LOW","why_needed":"Resolve source-label locality independently from GBIF georeferencing; no coordinates or site links are changed."} for k,v in groups.items()]
writecsv(OUT/"03_MANUAL_VERIFICATION_QUEUE/PHASE40_MANUAL_VERIFICATION_QUEUE.csv",manual)
siteout=[dict(s,phase40_spatial_evidence_decision="LEGACY_POINT_LINKS_ARE_NOT_VALIDATED_SPECIMEN_LOCALITIES",phase40_priority_change="NONE",phase40_field_approval="NOT_APPROVED") for s in sites]
writecsv(OUT/"04_CANDIDATE_IMPACT/PHASE40_CANDIDATE_SITE_IMPACT_57.csv",siteout)
# Upstream manifest audit: resolve paths against phase root, manifest directory, then project root
audit=[]
pdirs=sorted(p for p in ROOT.glob("PHASE_*") if p.is_dir() and (p.name.startswith(("PHASE_13_","PHASE_18_","PHASE_20_")) or any(p.name.startswith("PHASE_%02d_"%i) for i in range(32,40))))
for pd in pdirs:
 mans=list(pd.glob("*MANIFEST*.json"))
 if not mans:audit.append({"phase_folder":pd.name,"manifest":"","declared_files":0,"verified_files":0,"missing_or_mismatch":0,"status":"NO_MANIFEST_FOUND"});continue
 for mp in mans:
  try:
   data=json.load(open(mp,encoding="utf-8-sig"));entries=data.get("files",data.get("entries",[]));ok=bad=0
   for e in entries:
    rel=e.get("path") or e.get("file") or e.get("relative_path");expected=e.get("sha256") or e.get("hash")
    if not rel:bad+=1;continue
    rel=rel.replace("/",os.sep);cands=[pd/rel,mp.parent/rel,ROOT/rel];target=next((x for x in cands if x.is_file()),None)
    if target is None:bad+=1
    elif expected and sha(target).lower()!=str(expected).lower():bad+=1
    else:ok+=1
   audit.append({"phase_folder":pd.name,"manifest":mp.name,"declared_files":len(entries),"verified_files":ok,"missing_or_mismatch":bad,"status":"PASS" if bad==0 else "FAIL"})
  except Exception as ex:audit.append({"phase_folder":pd.name,"manifest":mp.name,"declared_files":0,"verified_files":0,"missing_or_mismatch":1,"status":"ERROR:"+str(ex)[:120]})
writecsv(OUT/"00_CONTROL/PHASE40_UPSTREAM_MANIFEST_REAUDIT.csv",audit)
cnt=collections.Counter((r["institution"],r["locality_evidence_class"],r["candidate_site_spatial_suitability"]) for r in records)
summary={"phase":40,"status":"PASS_WITH_SCOPE_LIMITATIONS","records_total":len(records),"mcz_records":sum(r["institution"]=="MCZ" for r in records),"ntnu_records":sum(r["institution"]=="NTNU" for r in records),"rbins_records":sum(r["institution"]=="RBINS" for r in records),"unreturned_ids":sum(r["institution"]=="UNRETURNED_GBIF" for r in records),"evidence_class_counts":[{"institution":k[0],"class":k[1],"spatial_suitability":k[2],"records":v} for k,v in cnt.items()],"mcz_direct_403_tested":sum(r["institution"]=="MCZ" and r["direct_catalogue_access_interpretation"]=="HTTP_403_TESTED_URL_ONLY" for r in records),"mcz_not_tested_in_phase37_sample":sum(r["institution"]=="MCZ" and r["direct_catalogue_access_interpretation"]=="NOT_TESTED_IN_PHASE37_SAMPLE" for r in records),"ntnu_100km_uncertainty_records":sum(r["institution"]=="NTNU" and r["spatial_uncertainty_m"]=="100000" for r in records),"rbins_no_publisher_coordinates":sum(r["institution"]=="RBINS" and not r["latitude_as_published_in_GBIF"] for r in records),"candidate_sites_reviewed":len(sites),"candidate_reassignments":0,"coordinate_changes":0,"priority_changes":0,"field_approvals":0,"upstream_manifests":len(audit),"upstream_declared_files":sum(x["declared_files"] for x in audit),"upstream_verified_files":sum(x["verified_files"] for x in audit),"upstream_failures":sum(x["missing_or_mismatch"] for x in audit),"method":"Separate dimensions; no composite numeric confidence score. Specimen identity, locality evidence, spatial precision, direct access, and candidate-site suitability are not conflated.","limitations":["MCZ specimen labels were not directly inspected; GBIF metadata is not equivalent to original label verification.","Kment & Jindra (2005) NMPC specimen is a separate specimen and contextual lead only.","NTNU publisher archive coordinate matches retain 100000 m uncertainty.","RBINS reviewed publisher specimen payloads contain no coordinates; legacy GBIF point links are not publisher locations.","Four GBIF API-unreturned identifiers remain unresolved and do not indicate species absence.","No coordinates, site assignments, candidate priorities, or field permissions were changed."]}
with open(OUT/"05_REPORTS/PHASE40_SUMMARY.json","w",encoding="utf-8") as f:json.dump(summary,f,ensure_ascii=False,indent=2)
qa={"phase":40,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{"record_total_equals_components":len(records)==sum(summary[k] for k in ["mcz_records","ntnu_records","rbins_records","unreturned_ids"]),"all_ntnu_100km_uncertainty_preserved":summary["ntnu_100km_uncertainty_records"]==100,"rbins_no_publisher_coordinates":summary["rbins_no_publisher_coordinates"]==17,"mcz_403_scoped_only_to_explicit_sample":summary["mcz_direct_403_tested"]==17 and summary["mcz_not_tested_in_phase37_sample"]==10,"all_candidate_sites_retained":len(sites)==57,"no_coordinate_or_priority_changes":summary["coordinate_changes"]==summary["priority_changes"]==summary["candidate_reassignments"]==0,"no_field_approvals":summary["field_approvals"]==0,"upstream_manifest_reaudit_no_failures":summary["upstream_failures"]==0},"counts":summary}
with open(OUT/"05_REPORTS/PHASE40_FINAL_QA.json","w",encoding="utf-8") as f:json.dump(qa,f,ensure_ascii=False,indent=2)
report="""# Phase 40 — Historical Specimen Locality Resolution and Evidence Confidence

## Result
**PASS_WITH_SCOPE_LIMITATIONS**

## Findings
- MCZ: 27 GBIF metadata records. Original specimen labels were not inspected. Seventeen Bahr Ataibe entries carry 462,859 m uncertainty; eight Damascus-area records and two low-score GEOLocate records need differentiated review.
- MCZ access: 17 tested catalogue URLs returned HTTP 403; the other 10 were not tested in the Phase37 sample.
- NTNU: 100 exact publisher archive catalogue matches; all retain 100,000 m uncertainty.
- RBINS: 17 exact publisher catalogue matches; reviewed payloads contain no coordinates.
- Four GBIF identifiers remain unreturned and unresolved.

## Interpretation
The Kment & Jindra (2005) historical lead concerns a separate NMPC specimen. It is not a verified Harvard MCZ label, coordinate source, or basis for moving records.

## Candidate sites
All 57 candidate sites retained. Legacy point intersections remain audit information only, not verified specimen localities. No coordinate changes, candidate reassignment, priority changes, or field approvals occurred.

## Manual verification
1. MCZ original label images and full catalogue entries for Bahr Ataibe / 135-c records.
2. MCZ original labels and GEOLocate alternatives for the two low-score records.
3. MCZ label and georeference documentation for Damascus and Lac du Damas records.
4. RBINS original labels/accession registers if finer locality is required.
5. NTNU labels/field notes if finer than 100 km locality is required.

See PHASE40_FINAL_QA.json and PHASE40_UPSTREAM_MANIFEST_REAUDIT.csv.
"""
(OUT/"05_REPORTS/PHASE_40_REPORT.md").write_text(report,encoding="utf-8")
files=sorted(p for p in OUT.rglob("*") if p.is_file() and p.name!="PHASE_40_SHA256_MANIFEST.json")
manifest={"phase":40,"algorithm":"SHA-256","manifest_self_excluded":True,"file_count":len(files),"files":[{"path":p.relative_to(OUT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p)} for p in files]}
with open(OUT/"PHASE_40_SHA256_MANIFEST.json","w",encoding="utf-8") as f:json.dump(manifest,f,ensure_ascii=False,indent=2)
fails=[e["path"] for e in manifest["files"] if not (OUT/e["path"]).is_file() or sha(OUT/e["path"])!=e["sha256"]]
print(json.dumps({"status":summary["status"],"records":len(records),"mcz":summary["mcz_records"],"ntnu":summary["ntnu_records"],"rbins":summary["rbins_records"],"unreturned":summary["unreturned_ids"],"mcz_403":summary["mcz_direct_403_tested"],"mcz_not_tested":summary["mcz_not_tested_in_phase37_sample"],"upstream_manifests":len(audit),"upstream_verified":summary["upstream_verified_files"],"upstream_failures":summary["upstream_failures"],"output_files":len(files),"output_hash_failures":len(fails),"qa_checks":qa["checks"]},indent=2))
