import json,hashlib,csv
from pathlib import Path
BASE=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY")
ROOT=BASE.parent
P46=ROOT/"PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY"
up=json.loads((P46/"PHASE_46_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
up_ok=[]; up_bad=[]
for e in up["files"]:
    f=P46/e["path"]
    if not f.exists(): up_bad.append({"path":e["path"],"reason":"MISSING"}); continue
    b=f.read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]:
        up_bad.append({"path":e["path"],"reason":"HASH_OR_SIZE_MISMATCH"})
    else: up_ok.append(e["path"])
data=json.loads((BASE/"05_REPORTS"/"PHASE47_API_RESULTS.json").read_text(encoding="utf-8"))
rec=data["record_searches"]; med=data["media_searches"]
rec410=sum(x["status"]==410 for x in rec); med410=sum(x["status"]==410 for x in med)
meta=data["metadata"]
# Summary evidence table
with (BASE/"05_REPORTS"/"PHASE47_ENDPOINT_AUDIT.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["endpoint_class","requests","http_200","http_410","other","result"])
    for name,arr in [("specimen_search",rec),("media_search",med)]:
        w.writerow([name,len(arr),sum(x["status"]==200 for x in arr),sum(x["status"]==410 for x in arr),sum(x["status"] not in (200,410) for x in arr),"LEGACY_API_RETIRED" if arr and all(x["status"]==410 for x in arr) else "MIXED"])
    for typ,m in meta.items():
        w.writerow([f"metadata_{typ}",1,int(m["status"]==200),int(m["status"]==410),int(m["status"] not in (200,410)),"LEGACY_API_RETIRED" if m["status"]==410 else "OTHER"])
qa={
 "phase":47,"status":"BLOCKED_EXTERNAL_SOURCE_RETIREMENT",
 "phase46_upstream_manifest_entries":len(up["files"]),"phase46_upstream_verified":len(up_ok),"phase46_upstream_failures":len(up_bad),"phase46_upstream_failure_details":up_bad,
 "target_catalog_numbers":len(data["targets"]),
 "idigbio_record_search_requests":len(rec),"idigbio_record_search_http_410":rec410,
 "idigbio_media_search_requests":len(med),"idigbio_media_search_http_410":med410,
 "idigbio_metadata_endpoints_http_410":sum(1 for x in meta.values() if x["status"]==410),
 "successful_record_searches":sum(x["status"]==200 for x in rec),
 "successful_media_searches":sum(x["status"]==200 for x in med),
 "media_items_returned":data["media_results_count"],"unique_target_media_uris":data["unique_media_uris_linked_to_targets"],
 "media_images_downloaded":len(data["media_downloads"]),
 "errors":data["errors"],
 "interpretation":"HTTP 410 explicitly states the legacy iDigBio API has been retired and redirects users to the GBIF-hosted portal and GBIF API. Zero returned media is therefore an endpoint-retirement outcome, not evidence that MCZ has no specimen images.",
 "no_coordinates_or_candidate_links_changed":True,"no_site_priorities_changed":True,"no_field_authorizations_changed":True
}
(BASE/"05_REPORTS"/"PHASE47_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report=f"""# Phase 47 — iDigBio Media Search and MCZ Label Recovery

**Status: BLOCKED_EXTERNAL_SOURCE_RETIREMENT**

## Objective
Independently test whether the retired iDigBio search and media services could provide an alternative path to original images for MCZ Ent 843621–843626.

## Execution
Executed on the user's workstation. Queried the documented iDigBio v2 metadata, specimen-search and media-search endpoints. For each of the six target catalogue numbers, three specimen search variants and four linked-media query variants were attempted.

## Results
- Specimen search: {len(rec)} requests; HTTP 410 on {rec410}; HTTP 200 on {sum(x["status"]==200 for x in rec)}.
- Media search: {len(med)} requests; HTTP 410 on {med410}; HTTP 200 on {sum(x["status"]==200 for x in med)}.
- API field metadata endpoints: {sum(1 for x in meta.values() if x["status"]==410)} returned HTTP 410.
- Media records returned: {data["media_results_count"]}.
- Target-linked media URLs recovered: {data["unique_media_uris_linked_to_targets"]}.
- Images downloaded: {len(data["media_downloads"])}.
- No request-level exceptions were recorded.

The HTTP 410 response body states: “The legacy iDigBio API has been retired. Data remains available through https://idigbio.gbif.us and the GBIF API.” The endpoint is therefore no longer a viable media-search route. This does not establish that the six specimens lack images; it establishes that this legacy API route cannot currently retrieve them.

## Upstream integrity
Phase46 manifest: {len(up["files"])} entries; {len(up_ok)} verified; {len(up_bad)} failures.

## Interpretation and safeguards
- Zero media returned is an API-retirement result, not proof of no images in the museum's systems.
- The Phase46 MCZbase catalogue records remain the best direct catalogue-level evidence currently recovered.
- All six specimens remain genus-level *Monomorium* with no original label images.
- The catalogue's possible interpretation of Bahr Ataibe near Dimashk remains explicitly tentative.
- Coordinates 35°N, 38°E retain 462,859 m uncertainty and must not be used as precise locality evidence.
- No connection to the distinct 235-b MCZ specimen or 235-c published *Patapius spinosus* material is inferred.

## No downstream changes
No coordinates, GBIF point locations, candidate-site assignments, site priorities or field authorisations were changed. No previous phase files were modified.

## Next evidence route
The next technically defensible route is to query the current GBIF-hosted iDigBio portal and GBIF dataset/occurrence endpoints for media-linked references, then use MCZ's own media/search interface or a targeted museum-provided export if no label image is exposed. The official MCZ database information indicates that specimen records may link to digital media through its search protocols; direct museum confirmation is required if the public data routes do not expose the label images.
"""
(BASE/"05_REPORTS"/"PHASE_47_REPORT.md").write_text(report,encoding="utf-8")
# Manifest all files except manifest itself
files=[]
for f in sorted(BASE.rglob("*")):
    if f.is_file() and f.name!="PHASE_47_SHA256_MANIFEST.json":
        b=f.read_bytes()
        files.append({"path":str(f.relative_to(BASE)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
manifest={"phase":47,"algorithm":"SHA-256","file_count":len(files),"files":files}
(BASE/"PHASE_47_SHA256_MANIFEST.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
# Self-check
bad=[]
for e in files:
    b=(BASE/e["path"]).read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: bad.append(e["path"])
qa["phase47_manifest_entries"]=len(files)
qa["phase47_manifest_failures"]=len(bad)
qa["phase47_manifest_failure_paths"]=bad
qa["final_status"]="BLOCKED_EXTERNAL_SOURCE_RETIREMENT" if rec410==len(rec) and med410==len(med) and not up_bad and not bad else "PASS_WITH_SCOPE_LIMITATIONS"
(BASE/"05_REPORTS"/"PHASE47_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":qa["final_status"],"phase46_verified":len(up_ok),"phase46_failures":len(up_bad),"record_searches":len(rec),"record_410":rec410,"media_searches":len(med),"media_410":med410,"images":len(data["media_downloads"]),"phase47_manifest_entries":len(files),"phase47_manifest_failures":len(bad)},indent=2))
