import json,csv,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); OUT=ROOT/"PHASE_44_MCZ_135C_ORIGINAL_CATALOGUE_AND_LABEL_INVESTIGATION"; SRC=ROOT/"PHASE_43_HISTORICAL_CATALOGUE_NUMBER_CROSSWALK_AND_135C_IDENTITY_INVESTIGATION"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
m=json.loads((SRC/"PHASE_43_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig")); audits=[]
for x in m["files"]:
 p=SRC/x["path"]; exists=p.is_file(); actual=sha(p) if exists else None
 audits.append({"path":x["path"],"exists":exists,"expected_sha256":x["sha256"],"actual_sha256":actual,"pass":exists and actual==x["sha256"]})
register=json.loads((OUT/"03_RECORD_LEVEL_RESULTS/PHASE44_MCZBASE_ACCESS_REGISTER.json").read_text(encoding="utf-8")); ids=[x["catalogNumber"] for x in register]
assert len(register)==6 and len(set(ids))==6 and all(x["http_status"]==403 for x in register) and all(x["pass"] for x in audits)
rows=[]
for x in register:
 rows.append({"catalogNumber":x["catalogNumber"],"gbifID":x["gbifID"],"MCZbase_direct_access":"HTTP_403_FORBIDDEN","indexed_catalogue_page_verified":False,"label_image_found":False,"GBIF_media_count_phase43":0,"taxon_in_GBIF":"Monomorium (genus only)","verbatim_locality":"Bahr Ataibe 135-c; Christiansen leg. Syria","coordinate":"35.0,38.0 (462859m uncertainty; not usable as precise locality)","adjudication":"UNRESOLVED_NO_SPECIMEN_LABEL_ORIGINAL_CATALOGUE_IMAGE"})
with open(OUT/"04_MEDIA_REVIEW/PHASE44_LABEL_AND_MEDIA_ADJUDICATION.csv","w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with open(OUT/"00_CONTROL/PHASE44_UPSTREAM_PHASE43_MANIFEST_AUDIT.csv","w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(audits[0]));w.writeheader();w.writerows(audits)
now=datetime.now(timezone.utc).isoformat()
qa={"phase":44,"execution_utc":now,"status":"PASS_WITH_SCOPE_LIMITATIONS","records_reviewed":6,"unique_catalogue_numbers":len(set(ids)),"direct_MCZbase_http_403":6,"direct_MCZbase_http_200":0,"original_label_images_acquired":0,"media_links_from_direct_pages":0,"GBIF_media_count_phase43":0,"phase43_manifest_entries":len(audits),"phase43_manifest_verified":sum(x["pass"] for x in audits),"phase43_manifest_failures":sum(not x["pass"] for x in audits),"coordinate_changes":0,"candidate_reassignments":0,"priority_changes":0,"field_authorizations":0,"interpretation":"HTTP 403 is an access restriction, not evidence that the specimen or its image does not exist. All six identities remain unresolved."}
(OUT/"05_REPORTS/PHASE44_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
report=f"""# Phase 44 — MCZ 135-c Original Catalogue and Label Investigation

**Execution (UTC):** {now}  
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Objective
Investigate the six MCZ Entomology catalogue records carrying the verbatim locality "Bahr Ataibe 135-c; Christiansen leg. Syria", seeking original MCZbase catalogue detail and specimen/label imagery. Do not merge them with the separately documented 235-b or 235-c evidence entities.

## Records examined
Six records were retained individually: MCZ Ent 843621, 843622, 843623, 843624, 843625 and 843626 (GBIF IDs 6181874806, 6181874865, 6181874871, 6181874812, 6181874828 and 6181874823 respectively). Phase43 source crosswalk reports genus-level Monomorium, no collection date, the same verbatim locality string and georeferenced point 35°N, 38°E with 462,859 m uncertainty. Phase43 reports zero GBIF media items for each.

## MCZbase direct access
The six official record URLs were requested directly from the user's device. All six returned HTTP 403 Forbidden; no HTML body, page metadata, media links or image bytes were received. This is an access restriction, not proof that the records or images do not exist. Public search indexing does expose neighbouring MCZbase Monomorium records (e.g. MCZ Ent 843619 and 843620), demonstrating that MCZbase catalogue pages are indexed, but this did not yield a verifiable page for any of the six target catalogue numbers.

## Publisher archive route
The official MCZ IPT resource page describes a public Darwin Core Archive for 2,335,737 occurrence records and two extension tables, including 566,865 multimedia rows. The archive is approximately 1 GB and is published under CC-BY-NC 4.0. The archive itself was not acquired or parsed in this phase; therefore no claim is made that the target records have no images in the publisher archive. Targeted archive extraction remains a follow-up route.

## Evidence adjudication
- All six remain UNRESOLVED_NO_SPECIMEN_LABEL_ORIGINAL_CATALOGUE_IMAGE.
- No original label image was obtained; no label transcription or date/collector refinement is justified.
- The genus-level Monomorium identification is retained without species-level inference.
- The 35°N, 38°E coordinate with 462,859 m uncertainty is not a precise locality and was not modified.
- The six 135-c records remain separate from 235-b (MCZ Ent 543980, Tetramorium caespitum) and 235-c (Hoberlandt 1983, Patapius spinosus). Shared collector/locality strings do not establish specimen-series identity.

## QA and preservation
- Phase43 manifest entries audited: {len(audits)}; verified: {sum(x['pass'] for x in audits)}; failures: {sum(not x['pass'] for x in audits)}.
- No Phase43 files were modified.
- No coordinates, candidate-site links, site priorities or field-authorization states were changed.
- Limitations: direct MCZbase pages blocked by HTTP 403; full MCZ IPT archive not acquired; original specimen labels not inspected.

## Recommended next investigation
Use targeted retrieval of the MCZ IPT Darwin Core Archive (occurrence, identification and multimedia extensions), or request catalogue/media access through MCZ Collections Operations if the archive does not expose the needed label images. Do not treat lack of GBIF media as proof of lack of MCZbase media.
"""
(OUT/"05_REPORTS/PHASE_44_REPORT.md").write_text(report,encoding="utf-8")
files=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_44_SHA256_MANIFEST.json":files.append({"path":str(p.relative_to(OUT)),"size_bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_44_SHA256_MANIFEST.json").write_text(json.dumps({"phase":44,"algorithm":"SHA-256","file_count":len(files),"files":files},indent=2),encoding="utf-8")
v=json.loads((OUT/"PHASE_44_SHA256_MANIFEST.json").read_text());fails=[]
for x in v["files"]:
 p=OUT/x["path"]
 if not p.exists() or p.stat().st_size!=x["size_bytes"] or sha(p)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"status":qa["status"],"qa":qa,"output_manifest_files":len(files),"output_manifest_failures":fails},indent=2))
