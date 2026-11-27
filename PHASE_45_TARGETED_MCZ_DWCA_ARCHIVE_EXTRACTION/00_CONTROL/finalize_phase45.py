import json,csv,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN");OUT=ROOT/"PHASE_45_TARGETED_MCZ_DWCA_ARCHIVE_EXTRACTION";P44=ROOT/"PHASE_44_MCZ_135C_ORIGINAL_CATALOGUE_AND_LABEL_INVESTIGATION"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
up=json.loads((P44/"PHASE_44_SHA256_MANIFEST.json").read_text());aud=[]
for x in up["files"]:
 p=P44/x["path"];ok=p.is_file() and p.stat().st_size==x["size_bytes"] and sha(p)==x["sha256"]
 aud.append({"path":x["path"],"verified":ok,"expected_sha256":x["sha256"],"actual_sha256":sha(p) if p.exists() else None})
with open(OUT/"00_CONTROL/PHASE45_UPSTREAM_PHASE44_AUDIT.csv","w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(aud[0]));w.writeheader();w.writerows(aud)
records=json.loads((OUT/"03_TARGETED_CORE_RECORDS/PHASE45_GBIF_RECORD_RECHECK.json").read_text())
idig=json.loads((OUT/"04_IDENTIFICATION_EXTENSION/PHASE45_IDIGBIO_TARGET_SEARCH.json").read_text())
assert len(records)==6 and all(x.get("status")==200 for x in records)
assert all(len(x.get("media",[]))==0 for x in records)
assert len(idig)==0
now=datetime.now(timezone.utc).isoformat()
qa={"phase":45,"execution_utc":now,"status":"BLOCKED_EXTERNAL_SOURCE_ACCESS","target_records":6,"GBIF_live_occurrence_records_retrieved":sum(x.get("status")==200 for x in records),"GBIF_records_with_media":sum(bool(x.get("media")) for x in records),"iDigBio_search_hits":len(idig),"iDigBio_API_response":"HTTP_410_GONE for all six exact record searches","MCZ_IPT_EML":"CONNECT_TIMEOUT","MCZ_IPT_DWCA_archive_HEAD":"CONNECT_TIMEOUT","DWCA_archive_downloaded":False,"DWCA_tables_extracted":0,"original_label_images_acquired":0,"Phase44_manifest_entries":len(aud),"Phase44_manifest_verified":sum(x["verified"] for x in aud),"Phase44_manifest_failures":sum(not x["verified"] for x in aud),"coordinates_changed":0,"candidate_links_changed":0,"priority_changes":0,"field_authorizations":0,"interpretation":"Live GBIF records were confirmed, but MCZ IPT host could not be reached from the user's device. HTTP 410 from legacy iDigBio endpoint is not proof that source records or images are absent."}
(OUT/"07_REPORTS/PHASE45_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
report=f"""# Phase 45 — Targeted MCZ Darwin Core Archive Extraction

**Execution (UTC):** {now}  
**Status:** BLOCKED_EXTERNAL_SOURCE_ACCESS

## Objective
Acquire the current official MCZbase Darwin Core Archive (DwC-A), extract only six MCZ Entomology records (843621–843626), inspect occurrence and identification data, and link any multimedia extension rows to the target specimens.

## Source metadata
The official MCZ IPT resource page currently advertises a DwC-A published 1 September 2026, containing 2,335,737 occurrence core records, 3,080,453 identification extension rows and 566,865 multimedia extension rows. The resource is CC-BY-NC 4.0 and its dataset DOI is 10.15468/p5rupv. Official archive endpoint: https://digir.mcz.harvard.edu/ipt/archive.do?r=mczbase . EML endpoint: https://digir.mcz.harvard.edu/ipt/eml.do?r=mczbase .

## What was actually retrieved
- All six GBIF occurrence records were fetched successfully from the live GBIF API (HTTP 200) and saved as individual JSON files.
- All six resolve to genus-level *Monomorium*.
- All six current GBIF occurrence records contain zero media items.
- The legacy iDigBio record-search endpoint returned HTTP 410 Gone for all six queries; this endpoint did not provide a usable record response.
- Direct connection tests from the user's device to both MCZ IPT endpoints (archive and EML) returned connection timeouts. No archive bytes were downloaded, and no Darwin Core tables were extracted.

## Interpretation
This is a source-access blockage, not a negative biological or collection finding. Zero GBIF media does not establish that MCZbase has no internal media. The public IPT resource page confirms that a multimedia extension exists at dataset scale, but without the archive we cannot determine whether any of its 566,865 rows refer to the six target specimens.

The six 135-c records therefore remain unresolved. No image or label transcription is claimed. They remain distinct from MCZ Ent 543980 (235-b) and the separately published 235-c *Patapius spinosus* series.

## QA and preservation
- Phase44 manifest entries audited: {len(aud)}; verified: {sum(x['verified'] for x in aud)}; failures: {sum(not x['verified'] for x in aud)}.
- No Phase44 or earlier phase files were modified.
- No coordinates, candidate-site links, priorities or field authorizations changed.
- Phase45 did not complete its core archive-extraction objective because the official IPT host was unreachable from the device.

## Next practical route
Retry the official archive from a network path that can reach digir.mcz.harvard.edu, or use the MCZbase/Harvard public web interface through an interactive browser session. If access remains blocked, request a targeted export for MCZ:Ent:843621–843626 from the MCZ Collections Operations / database team. Keep the unresolved classification until original catalogue or specimen-label evidence is obtained.
"""
(OUT/"07_REPORTS/PHASE_45_REPORT.md").write_text(report,encoding="utf-8")
files=[]
for p in sorted(OUT.rglob("*")):
 if p.is_file() and p.name!="PHASE_45_SHA256_MANIFEST.json":files.append({"path":str(p.relative_to(OUT)),"size_bytes":p.stat().st_size,"sha256":sha(p)})
(OUT/"PHASE_45_SHA256_MANIFEST.json").write_text(json.dumps({"phase":45,"algorithm":"SHA-256","file_count":len(files),"files":files},indent=2),encoding="utf-8")
m=json.loads((OUT/"PHASE_45_SHA256_MANIFEST.json").read_text());fail=[]
for x in m["files"]:
 p=OUT/x["path"]
 if not p.exists() or p.stat().st_size!=x["size_bytes"] or sha(p)!=x["sha256"]:fail.append(x["path"])
print(json.dumps({"qa":qa,"output_files":len(files),"output_manifest_failures":fail},indent=2))
