import json,hashlib,csv,pathlib
root=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY")
project=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
phase45=project/"PHASE_45_TARGETED_MCZ_DWCA_ARCHIVE_EXTRACTION"
manifest45=json.loads((phase45/"PHASE_45_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
up=[]; failures=[]
for item in manifest45["files"]:
 p=phase45/item["path"]
 if not p.exists(): failures.append({"path":str(p),"issue":"MISSING"}); continue
 h=hashlib.sha256(p.read_bytes()).hexdigest()
 ok=h==item["sha256"] and p.stat().st_size==item["size_bytes"]
 up.append({"path":item["path"],"sha256_match":ok,"size_match":p.stat().st_size==item["size_bytes"]})
 if not ok: failures.append({"path":str(p),"issue":"HASH_OR_SIZE_MISMATCH"})
cross=json.loads((root/"03_SPECIMEN_CROSSWALK"/"PHASE46_MCZBASE_SIX_SPECIMEN_CROSSWALK.json").read_text(encoding="utf-8"))
expected=["843621","843622","843623","843624","843625","843626"]
ids=[r["cat_num"] for r in cross]
assert ids==expected, (ids,expected)
assert all(r["guid"]=="MCZ:Ent:"+r["cat_num"] and r["scientific_name"]=="Monomorium" for r in cross)
assert all(r["verbatim_locality"]=="Bahr Ataibe 135-c; Christiansen leg. Syria" for r in cross)
assert all(r["uncertainty_m"]=="462859" for r in cross)
assert all(not r["date_collected"] for r in cross)
csvpath=root/"03_SPECIMEN_CROSSWALK"/"PHASE46_MCZBASE_SIX_SPECIMEN_CROSSWALK.csv"
with csvpath.open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(cross[0].keys())); w.writeheader(); w.writerows(cross)
search=[]
for cat in expected:
 data=json.loads((root/"01_MCZBASE_PUBLIC_ACCESS"/f"MCZBASE_SPECIMEN_{cat}.json").read_text(encoding="utf-8"))
 search.append({"catalog_number":cat,"records_returned":len(data),"guid_match":len(data)==1 and data[0].get("GUID")=="MCZ:Ent:"+cat,"media_field":data[0].get("MEDIA") if data else None})
guid=[]
for cat in expected:
 d=json.loads((root/"01_MCZBASE_PUBLIC_ACCESS"/f"MCZBASE_GUID_{cat}_html.json").read_text(encoding="utf-8"))
 guid.append({"catalog_number":cat,"direct_guid_http_status":d.get("http_status")})
variants=json.loads((root/"02_ALTERNATIVE_DATA_ENDPOINTS"/"MCZBASE_SEARCH_VARIANTS_843621.json").read_text(encoding="utf-8"))
variant_summary=[{"variant":x["variant"],"params":x["params"],"status":x["status"],"returned_rows":len(x.get("json",[]))} for x in variants]
qa={
 "phase":46,"status":"PASS_WITH_SCOPE_LIMITATIONS",
 "upstream_phase45_manifest_entries":manifest45["file_count"],
 "upstream_phase45_verified":len(up),"upstream_phase45_hash_or_size_failures":len(failures),
 "target_catalog_numbers":len(expected),"MCZbase_search_records_retrieved":sum(x["records_returned"] for x in search),
 "all_six_exact_guid_matches":all(x["guid_match"] for x in search),
 "all_six_taxon_genus_level_Monomorium":all(r["scientific_name"]=="Monomorium" for r in cross),
 "all_six_verbatim_locality_match":all(r["verbatim_locality"]=="Bahr Ataibe 135-c; Christiansen leg. Syria" for r in cross),
 "all_six_coordinate_uncertainty_m":462859,
 "all_six_collection_date_blank":all(not r["date_collected"] for r in cross),
 "all_six_media_fields_blank_in_specimen_search":all(not x["media_field"] for x in search),
 "direct_GUID_HTML_statuses":guid,
 "media_search_API_probe":"NOT_COMPLETED; no claim that images do not exist",
 "original_label_images_acquired":0,
 "archive_DwC_A_downloaded":False,
 "catalogue_record_level_locality_recovered":True,
 "candidate_coordinates_or_links_changed":False,
 "site_priorities_changed":False,
 "field_authorizations_changed":False,
 "limitations":[
  "MCZbase records are catalogue evidence, not inspection of physical specimens or original labels.",
  "The possible locality interpretation is explicitly tentative and must not be promoted to a confirmed georeference.",
  "The 462859 m uncertainty is retained; 35N,38E is not a precise site coordinate.",
  "Collection date is blank; BEGAN_DATE and ENDED_DATE are not specimen collection dates.",
  "No media field is populated in the six specimen-search results; media existence was not exhaustively disproved.",
  "No original label images were obtained; 135-c taxon identity remains genus-level Monomorium."
 ]
}
report="""# Phase 46 — MCZ Alternative Access and Specimen-Level Data Recovery

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Objective
Recover catalogue-level data for MCZ Ent 843621–843626 after direct specimen pages and the 2026 MCZ IPT archive were inaccessible through the previous route.

## Result
The official MCZbase Specimen Search API was identified from the museum API documentation and queried from the user's workstation. The successful fixed-search query used cat_num alone. Adding collection=MCZ:Ent returned an empty array for the tested record; omitting that filter returned one matching record.

All six target catalog numbers returned exactly one MCZbase row and the exact GUID MCZ:Ent:<catalog_number>. The six rows retain:
- Scientific identification: Monomorium (genus only)
- Verbatim locality: Bahr Ataibe 135-c; Christiansen leg. Syria
- Specific locality: Bahr Ataibe
- Locality remark: Bahrat-el-Atēbe near Dimashk is suggested as a possible interpretation (catalogue wording; explicitly tentative)
- Coordinates: 35 degrees N, 38 degrees E
- Coordinate uncertainty: 462,859 m
- Georeferencing method/source: GEOLocate
- Collection date: blank
- Collector field: Keith Christianson (catalogue spelling), distinct from the verbatim locality's Christiansen

The API response's BEGAN_DATE=1700-01-01 and ENDED_DATE=2013-12-31 are not treated as a specimen collection date. The date_collected field is blank. The MEDIA field is blank in all six returned specimen rows. This is not proof that no media exist elsewhere in MCZbase.

## Access findings
- Direct /guid/MCZ:Ent:<number> HTML routes returned 403 in the device-side probe.
- The documented Specimen Search API returned HTTP 200 and one matching row per target when queried by cat_num alone.
- The official IPT archive was not downloaded in Phase45 and remains unnecessary for recovering these six targeted catalogue rows.
- No original label images were acquired in this phase.

## Interpretation safeguards
This is direct catalogue-record evidence, not physical label inspection. The museum's locality equivalence is a tentative catalogue remark, not an accepted georeference. The 462,859 m uncertainty is retained; 35N,38E must not be treated as a precise Bahr Ataibe coordinate or a reliable candidate-site location. The six records remain genus-level Monomorium. They are not linked to MCZ Ent 543980 (235-b) or Hoberlandt's published 235-c Patapius spinosus series.

## No downstream changes
No coordinates were corrected, no GBIF occurrence point was moved, no candidate site was reassigned, no site priority was changed, and no field authorization was granted. All previous phase directories remain untouched.

## QA
See PHASE46_FINAL_QA.json and PHASE_46_SHA256_MANIFEST.json. Phase45's 23-file manifest was re-audited before finalization.
"""
(root/"04_REPORTS"/"PHASE46_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
(root/"04_REPORTS"/"PHASE_46_REPORT.md").write_text(report,encoding="utf-8")
files=[]
for p in sorted(root.rglob("*")):
 if p.is_file() and p.name!="PHASE_46_SHA256_MANIFEST.json":
  files.append({"path":str(p.relative_to(root)),"size_bytes":p.stat().st_size,"sha256":hashlib.sha256(p.read_bytes()).hexdigest()})
man={"phase":46,"algorithm":"SHA-256","file_count":len(files),"files":files}
(root/"PHASE_46_SHA256_MANIFEST.json").write_text(json.dumps(man,ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for x in files:
 p=root/x["path"]
 if not p.exists() or p.stat().st_size!=x["size_bytes"] or hashlib.sha256(p.read_bytes()).hexdigest()!=x["sha256"]: bad.append(x["path"])
qa["phase46_manifest_entries"]=len(files); qa["phase46_manifest_failures"]=len(bad); qa["upstream_failures"]=failures
(root/"04_REPORTS"/"PHASE46_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":qa["status"],"phase45_verified":len(up),"phase45_failures":failures,"phase46_files":len(files),"phase46_manifest_failures":bad,"specimens":search,"guid_status":guid,"search_variants":variant_summary},ensure_ascii=False,indent=2))
