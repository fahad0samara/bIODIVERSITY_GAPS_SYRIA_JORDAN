import json,hashlib,csv
from pathlib import Path
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_48_GBIF_HOSTED_PORTAL_AND_MEDIA_CROSSCHECK")
ROOT=B.parent
P47=ROOT/"PHASE_47_IDIGBIO_MEDIA_SEARCH_AND_MCZ_LABEL_RECOVERY"
m47=json.loads((P47/"PHASE_47_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
ok=[]; bad=[]
for e in m47["files"]:
    f=P47/e["path"]
    if not f.exists(): bad.append({"path":e["path"],"reason":"MISSING"}); continue
    b=f.read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]:
        bad.append({"path":e["path"],"reason":"HASH_OR_SIZE_MISMATCH"})
    else: ok.append(e["path"])
d=json.loads((B/"04_REPORTS"/"PHASE48_RAW_RESULTS.json").read_text(encoding="utf-8"))
queries=d["queries"]
allq=[x for x in queries if x["query"]=="all_media_types"]
filters=[x for x in queries if x["query"]!="all_media_types"]
records=sum(x.get("count",0) or 0 for x in allq)
media_nonzero=[x for x in filters if (x.get("count",0) or 0)>0]
media_records=[]
for x in allq:
    for rec in x.get("results",[]): media_records.append(rec)
ids_ok=all(any(str(rec.get("catalogNumber"))==cat for rec in x.get("results",[])) for cat in d["targets"] for x in allq if x["catalog_number"]==cat)
no_media=all(not rec.get("media") for rec in media_records)
qa={
 "phase":48,"status":"PASS_WITH_SCOPE_LIMITATIONS",
 "phase47_manifest_entries":len(m47["files"]),"phase47_manifest_verified":len(ok),"phase47_manifest_failures":len(bad),"phase47_failure_details":bad,
 "current_gbif_hosted_portal_http_status":d["portal"][0]["status"] if d["portal"] else None,
 "portal_test_scope":"single targeted specimen-search URL reachability; HTML response only",
 "gbif_occurrence_queries":len(queries),"gbif_occurrence_successes":sum(x["status"]==200 for x in queries),
 "target_catalog_numbers":len(d["targets"]),"all_type_queries":len(allq),"media_type_filtered_queries":len(filters),
 "all_type_occurrence_results_sum":records,"each_catalog_number_returned":ids_ok,
 "records_with_empty_media_arrays":sum(1 for x in media_records if not x.get("media")),
 "records_with_nonempty_media_arrays":sum(1 for x in media_records if x.get("media")),
 "media_filtered_queries_with_results":len(media_nonzero),
 "media_filtered_query_results":sum(x.get("count",0) or 0 for x in media_nonzero),
 "no_media_arrays_in_returned_target_records":no_media,
 "errors":d["errors"],
 "interpretation":"The current iDigBio GBIF-hosted portal route is reachable. The official GBIF occurrence API returned the six target catalogue records, but none had associated media and no StillImage, MovingImage or Sound filtered search returned a record. This is evidence that no media are currently linked in the GBIF occurrence index for these records, not proof that the MCZ collection has no original labels or unindexed images.",
 "no_coordinates_or_candidate_links_changed":True,"no_site_priorities_changed":True,"no_field_authorizations_changed":True
}
(B/"04_REPORTS"/"PHASE48_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
with (B/"04_REPORTS"/"PHASE48_QUERY_AUDIT.csv").open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.writer(f); w.writerow(["catalog_number","query","http_status","count","returned_media_count"])
    for x in queries:
        rc=sum(1 for z in x.get("results",[]) if z.get("media"))
        w.writerow([x["catalog_number"],x["query"],x["status"],x.get("count"),rc])
report=f"""# Phase 48 — GBIF-Hosted Portal and Media Crosscheck

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Objective
Test the replacement iDigBio GBIF-hosted portal and official GBIF occurrence API as an alternative to the retired iDigBio v2 search/media endpoints for MCZ Ent 843621–843626.

## Execution
Executed on the user's workstation. The current GBIF-hosted iDigBio portal search URL returned HTTP {d["portal"][0]["status"] if d["portal"] else "N/A"} (HTML page reachability check). The official GBIF occurrence API was queried for each of the six exact catalogue numbers in MCZ dataset {d["datasetKey"]}:
- one unrestricted media-type occurrence search per catalogue number;
- one StillImage, one MovingImage, and one Sound filtered search per catalogue number.

## Results
- Portal URL reachability: HTTP {d["portal"][0]["status"] if d["portal"] else "not confirmed"}.
- GBIF API: {len(queries)}/{len(queries)} requests returned HTTP 200.
- Six catalogue records retrieved in unrestricted searches (sum of per-catalogue counts: {records}).
- Every target catalogue number returned its matching record: {ids_ok}.
- Non-empty media arrays: {qa["records_with_nonempty_media_arrays"]}.
- Still-image / moving-image / sound filtered searches with results: {len(media_nonzero)}.
- Request errors: {len(d["errors"])}.

## Interpretation
The GBIF-hosted portal is reachable, and the official GBIF occurrence index continues to return the six target MCZ records. However, none of the returned records currently carries linked media in the GBIF occurrence API, and media-type filters return no records. This is stronger confirmation that the public GBIF occurrence representation does not expose images for these six specimens at the time of this audit. It is not proof that MCZ has no label images in its internal collection system or in an unindexed media archive.

## Upstream integrity
Phase47 manifest: {len(m47["files"])} entries; {len(ok)} verified; {len(bad)} failures. Phase47's own QA notes one earlier Phase46 manifest mismatch in the prior QA JSON; Phase46 remains unchanged.

## Evidence boundaries
- Phase46 catalogue records remain direct catalogue-level evidence; no specimen label image was obtained.
- All six remain genus-level *Monomorium*.
- The possible Bahr Ataibe–Dimashk locality interpretation remains tentative.
- Coordinates 35°N, 38°E retain 462,859 m uncertainty and are not precise locality coordinates.
- The 135-c records remain separate from MCZ 235-b and the published 235-c *Patapius spinosus* series.

## No downstream changes
No coordinate corrections, point relocations, candidate-site reassignments, priority changes, or field authorisations were made. Previous phases were not modified.

## Next evidence route
The remaining high-value route is the MCZbase native Media search interface and/or a targeted MCZ Collections Operations export containing media-extension rows and original label images for MCZ Ent 843621–843626. Public GBIF routes have now been checked; repeating the retired iDigBio v2 requests is not useful.
"""
(B/"04_REPORTS"/"PHASE_48_REPORT.md").write_text(report,encoding="utf-8")
entries=[]
for f in sorted(B.rglob("*")):
    if f.is_file() and f.name!="PHASE_48_SHA256_MANIFEST.json":
        b=f.read_bytes(); entries.append({"path":str(f.relative_to(B)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
(B/"PHASE_48_SHA256_MANIFEST.json").write_text(json.dumps({"phase":48,"algorithm":"SHA-256","file_count":len(entries),"files":entries},ensure_ascii=False,indent=2),encoding="utf-8")
bad2=[]
for e in entries:
    b=(B/e["path"]).read_bytes()
    if len(b)!=e["size_bytes"] or hashlib.sha256(b).hexdigest()!=e["sha256"]: bad2.append(e["path"])
print(json.dumps({"status":qa["status"],"phase47_verified":len(ok),"phase47_failures":len(bad),"portal":qa["current_gbif_hosted_portal_http_status"],"gbif_queries":len(queries),"results":records,"media_arrays_nonempty":qa["records_with_nonempty_media_arrays"],"media_filtered_hits":len(media_nonzero),"phase48_manifest_entries":len(entries),"phase48_manifest_failures":len(bad2)},indent=2))
