import json,hashlib,csv
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
ROOT=B.parent
targets=["843621","843622","843623","843624","843625","843626"]
items=[json.loads((B/"03_TARGETED_SEARCH_TESTS"/f"mczbase_media_{cat}.json").read_text(encoding="utf-8")) for cat in targets]
checks=[]
for x in items:
 qs=x.get("media_queries",[])
 checks.append({"catalog_number":x["catalog_number"],"guid":x["autocomplete_matches"][0]["value"] if x.get("autocomplete_matches") else None,"collection_object_id":x.get("collection_object_id"),"autocomplete_http":x.get("autocomplete_status"),"all_media_http":next((q["status"] for q in qs if q["query"]=="all_media"),None),"all_media_count":next((q["result_count"] for q in qs if q["query"]=="all_media"),None),"image_http":next((q["status"] for q in qs if q["query"]=="image_only"),None),"image_count":next((q["result_count"] for q in qs if q["query"]=="image_only"),None)})
complete=all(x["autocomplete_http"]==200 and x["collection_object_id"] and x["all_media_http"]==200 and x["image_http"]==200 for x in checks)
no_media=complete and all(x["all_media_count"]==0 and x["image_count"]==0 for x in checks)
p47=ROOT/"PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY"; mp=p47/"PHASE_47_SHA256_MANIFEST.json"
up={"manifest_available":mp.exists(),"entries":0,"verified":0,"failures":[]}
if mp.exists():
 m=json.loads(mp.read_text(encoding="utf-8")); up["entries"]=len(m["files"])
 for e in m["files"]:
  f=p47/e["path"]
  if not f.exists(): up["failures"].append({"path":e["path"],"reason":"MISSING"}); continue
  b=f.read_bytes()
  if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: up["failures"].append({"path":e["path"],"reason":"HASH_OR_SIZE_MISMATCH"})
  else: up["verified"]+=1
qa={"phase":49,"status":"PASS_WITH_SCOPE_LIMITATIONS" if complete else "INCOMPLETE","target_count":6,"autocomplete_successes":sum(1 for x in checks if x["autocomplete_http"]==200 and x["collection_object_id"]),"all_media_queries_successful":sum(1 for x in checks if x["all_media_http"]==200),"image_queries_successful":sum(1 for x in checks if x["image_http"]==200),"all_media_results_total":sum(x["all_media_count"] or 0 for x in checks),"image_results_total":sum(x["image_count"] or 0 for x in checks),"all_six_have_zero_linked_media":no_media,"record_checks":checks,"phase47_upstream_manifest":up,"interpretation":"MCZbase autocomplete resolved all six exact catalogue numbers to unique internal collection_object_id values. The native media service returned HTTP 200 with an empty JSON array for unrestricted and image-only queries for every specimen. This shows that MCZbase currently exposes no media associations for these six records through this service. It does not prove physical labels or unlinked/unpublished scans do not exist.","no_coordinates_changed":True,"no_candidate_site_assignments_changed":True,"no_priority_changes":True,"no_field_authorization_changes":True,"previous_phases_modified":False}
(B/"04_REPORTS"/"PHASE49_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
with (B/"04_REPORTS"/"PHASE49_SPECIMEN_MEDIA_AUDIT.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(checks[0].keys())); w.writeheader(); w.writerows(checks)
lines=["# Phase 49 — MCZbase Native Media Search Audit","",f'**Status: {qa["status"]}**',"","## Objective","Search the native MCZbase media service for the six exact MCZ Ent catalogue records carrying the historical locality string Bahr Ataibe 135-c.","","## Method","The public MCZbase autocomplete endpoint was queried using each exact catalogue number. The returned canonical GUID and internal collection_object_id were then passed to the native media component endpoint (method=getMedia). Two searches were made per specimen: unrestricted media and image-only media. Raw JSON responses were preserved individually.","","## Results",f'- Exact specimen autocomplete matches: {qa["autocomplete_successes"]}/6.',f'- Successful unrestricted media queries: {qa["all_media_queries_successful"]}/6.',f'- Successful image-only queries: {qa["image_queries_successful"]}/6.',f'- Total unrestricted media results: {qa["all_media_results_total"]}.',f'- Total image-only media results: {qa["image_results_total"]}.',f'- All six have zero linked media returned by the native service: {no_media}.',"","| MCZ catalogue | Internal collection_object_id | All media | Images |","|---|---:|---:|---:|"]
for x in checks: lines.append(f'| MCZ:Ent:{x["catalog_number"]} | {x["collection_object_id"]} | {x["all_media_count"]} | {x["image_count"]} |')
lines += ["","## Interpretation","This is a direct negative result from MCZbase itself: the public media service returns an empty array for both all-media and image-only queries for each of the six records. There are currently no media associations exposed through the tested public service.","","It does not establish that original paper labels do not exist, that unlinked or unpublished scans do not exist, or that MCZ staff cannot retrieve archival images outside the public media association table. A targeted request to MCZ Collections Operations/database staff remains the route for original labels.","","## Safeguards","- All six remain identified only to genus (Monomorium).","- Bahr Ataibe 135-c remains un-georeferenced.","- 135-c remains separate from MCZ Ent 543980 (235-b) and Hoberlandt's 1983 235-c Patapius spinosus series.","- No coordinate corrections, candidate-site reassignments, site priorities, or field authorisations were made.","- No previous phase files were modified.","",f'## Upstream integrity',"Phase47 manifest verification: "+str(up["verified"])+"/"+str(up["entries"])+" verified; "+str(len(up["failures"]))+" failures."]
(B/"04_REPORTS"/"PHASE_49_REPORT.md").write_text("\n".join(lines),encoding="utf-8")
entries=[]
for f in sorted(B.rglob("*")):
 if f.is_file() and f.name!="PHASE_49_SHA256_MANIFEST.json":
  b=f.read_bytes(); entries.append({"path":str(f.relative_to(B)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(B/"PHASE_49_SHA256_MANIFEST.json").write_text(json.dumps({"phase":49,"algorithm":"SHA-256","file_count":len(entries),"files":entries},ensure_ascii=False,indent=2),encoding="utf-8")
bad=[]
for e in entries:
 b=(B/e["path"]).read_bytes()
 if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: bad.append(e["path"])
print(json.dumps({"status":qa["status"],"specimens":len(checks),"autocomplete":qa["autocomplete_successes"],"media_ok":qa["all_media_queries_successful"],"image_ok":qa["image_queries_successful"],"total_media":qa["all_media_results_total"],"phase47_manifest":up,"phase49_manifest_entries":len(entries),"phase49_manifest_failures":len(bad)},ensure_ascii=False,indent=2))
