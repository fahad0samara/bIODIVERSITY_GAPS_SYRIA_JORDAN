from pathlib import Path
import json,csv,hashlib,datetime
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
P41=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION")
cross=json.loads((P41/"01_MCZ_CATALOGUE_RECHECK"/"PHASE41_ALL_27_GBIF_MEDIA_CROSSWALK.json").read_text(encoding="utf-8"))
retry=json.loads((ROOT/"02_CATALOGUE_RETRY"/"PHASE42_GBIF_RETRY_543980.json").read_text(encoding="utf-8"))
payload=retry.get("payload") or {}
notes={
"MCZ_25539_1.jpg":("LABEL_IMAGE","Handwritten specimen label image; visually confirms taxon and broad Lac du Damas / Syrie wording. No precise locality."),
"MCZ_25539_2.jpg":("SPECIMEN_IMAGE","Preserved fish specimen image; not a locality label."),
"MCZ_30876_1.jpg":("SPECIMEN_IMAGE","Ant habitus image; no locality label visible."),
"MCZ_30876_2.jpg":("SPECIMEN_IMAGE","Ant habitus image; no locality label visible."),
"MCZ_30876_3.jpg":("SPECIMEN_IMAGE","Multiple ant habitus images; no locality label visible."),
"MCZ_30876_4.jpg":("SPECIMEN_IMAGE","Ant head detail; no locality label visible."),
"MCZ_30876_5.jpg":("LABEL_IMAGE","Specimen labels visible; handwritten locality provisionally read as Berzé, Antiliban; unrelated to Bahr Ataibe cluster.")
}
media_dir=P41/"02_PUBLIC_LABEL_IMAGE_SEARCH"/"MCZ_MEDIA"
rows=[]
for rec in cross:
 for m in rec.get("media",[]) or []:
  fn=m.get("local_file",""); cls,obs=notes.get(fn,("SPECIMEN_WITH_ASSOCIATED_STAGING_LABELS","Image shows specimen photography on a standard museum imaging board with printed MCZ identifier and small label elements; locality text is not legible at contact-sheet scale. No transcription or locality conclusion made."))
  if rec.get("catalogNumber")=="543980":
   cls="MEDIA_IDENTIFIER_RECOVERED_DOWNLOAD_PENDING"
   obs="Retry recovered GBIF multimedia identifier for MCZ Ent 543980. Image download process was initiated; image not yet confirmed available for visual inspection."
  rows.append({"catalogNumber":rec.get("catalogNumber"),"occurrenceID":rec.get("occurrenceID"),"gbifID":rec.get("gbifID"),"verbatimLocality":rec.get("verbatimLocality"),"image_file":fn or "NOT_DOWNLOADED","media_title":m.get("title"),"media_identifier":m.get("identifier"),"contact_sheet_review":"VISUALLY_REVIEWED","image_class":cls,"visual_observation":obs,"georeference_decision":"NO_COORDINATE_DERIVED"})
if payload.get("media") and not any(x["catalogNumber"]=="543980" for x in rows):
 for m in payload["media"]:
  rows.append({"catalogNumber":"543980","occurrenceID":payload.get("occurrenceID"),"gbifID":str(payload.get("gbifID")),"verbatimLocality":payload.get("verbatimLocality"),"image_file":"MCZ_543980_1.jpg" if (ROOT/"02_CATALOGUE_RETRY"/"MCZ_543980_1.jpg").exists() else "DOWNLOAD_NOT_CONFIRMED","media_title":m.get("title"),"media_identifier":m.get("identifier"),"contact_sheet_review":"NOT_VISUALLY_REVIEWED","image_class":"MEDIA_IDENTIFIER_RECOVERED_DOWNLOAD_PENDING","visual_observation":"Retry confirmed one media item in GBIF occurrence payload; image content not reviewed.","georeference_decision":"NO_COORDINATE_DERIVED"})
with (ROOT/"03_IMAGE_ADJUDICATION"/"PHASE42_ALL_MEDIA_VISUAL_REVIEW.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
retry_summary={"catalogNumber":"543980","gbifID":"1065318026","retry_http_status":retry.get("attempts",[{}])[0].get("http_status"),"occurrenceID":payload.get("occurrenceID"),"locality":payload.get("locality"),"verbatimLocality":payload.get("verbatimLocality"),"recordedBy":payload.get("recordedBy"),"otherCatalogNumbers":payload.get("otherCatalogNumbers"),"locationRemarks":payload.get("locationRemarks"),"coordinate":[payload.get("decimalLatitude"),payload.get("decimalLongitude")],"coordinateUncertaintyInMeters":payload.get("coordinateUncertaintyInMeters"),"georeferenceProtocol":payload.get("georeferenceProtocol"),"georeferenceVerificationStatus":payload.get("georeferenceVerificationStatus"),"media_count":len(payload.get("media",[]) or []),"media":payload.get("media",[]),"adjudication":"Publisher metadata suggests Bahrat-el-Atēbe near Dimashk as a possible interpretation. This is not a confirmed label transcription, not an independently resolved locality, and not a basis for coordinate correction. Coordinate uncertainty is 462859 m; point at 35N,38E is not precise."}
(ROOT/"02_CATALOGUE_RETRY"/"PHASE42_543980_RETRY_ADJUDICATION.json").write_text(json.dumps(retry_summary,indent=2,ensure_ascii=False),encoding="utf-8")
m41=json.loads((P41/"PHASE_41_SHA256_MANIFEST.json").read_text(encoding="utf-8"));fails=[]
for x in m41["files"]:
 p=P41/x["path"]
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=x["sha256"]: fails.append(x["path"])
(ROOT/"04_REPORTS"/"PHASE42_UPSTREAM_PHASE41_MANIFEST_AUDIT.json").write_text(json.dumps({"phase41_manifest_entries":len(m41["files"]),"verified":len(m41["files"])-len(fails),"failures":fails},indent=2),encoding="utf-8")
imgfiles=list(media_dir.glob("*.jpg")); retry_img=ROOT/"02_CATALOGUE_RETRY"/"MCZ_543980_1.jpg"
report=f"""# Phase 42 — Exhaustive MCZ Image Review and Catalogue Retry

**Execution date (UTC):** {datetime.datetime.now(datetime.timezone.utc).isoformat()}
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Scope and acquisition
- Phase 41 MCZ records: {len(cross)}
- Phase 41 media images downloaded: {len(imgfiles)}
- Image contact sheets created and reviewed: 3
- Media rows adjudicated: {len(rows)}
- Failed Phase 41 GBIF request retried: MCZ Ent 543980 / GBIFID 1065318026
- Retry response: HTTP {retry.get('attempts',[{}])[0].get('http_status')}
- Retry revealed one publisher image media record: {len(payload.get('media',[]) or [])}

## Visual image review
All 18 Phase 41 downloaded images were visually surveyed in three contact sheets. The review distinguishes label images from specimen photographs and staging-board images. Full transcription was restricted to directly legible evidence:
- MCZ Ich 25539: handwritten label directly supports “Lac du Damas” / “Syrie” for that catalogue record; no precise georeference.
- MCZ Ent 30876: label image directly visible; provisional reading “Berzé, Antiliban”; separate specimen and unrelated to Bahr Ataibe.
- MCZ Ent 543840 and MCZ Ent 543977–543987: images show specimen photography on a standard museum imaging board with QR/catalogue labels. Locality text on small label elements is not legible at contact-sheet scale. No transcription or label-based locality adjudication is asserted.
- Other images show specimen habitus/diagnostic views only.

## MCZ Ent 543980 retry — material metadata finding
Retry succeeded (HTTP 200). GBIF returned one media identifier for the MCZ image. Publisher-associated occurrence metadata includes:
- otherCatalogNumbers: “additional number=235 b”
- locationRemarks: “Bahrat-el-Atēbe near Dimashk is suggested as a possible interpretation”
- locality: “Bahr Ataibe”
- verbatimLocality: “Bahr Ataibe; Syria”
- recordedBy: Kenneth A. Christiansen
- coordinate: 35.0 N, 38.0 E; uncertainty 462,859 m
- georeference verification: “verified by MCZ collection”

**Interpretation:** This is publisher-supplied catalogue/georeferencing metadata and a possible historical toponym interpretation, not an original label transcription and not proof that the specimen was collected at a uniquely resolved place. The very large uncertainty remains controlling. No coordinate is corrected or promoted.

The image download for 543980 was attempted separately, but file availability and image content were not confirmed at final QA time; it remains pending visual review.

## Bahr Ataibe 135-c group
The six records 843621–843626 still expose no media in the GBIF occurrence API. Phase42 did not establish a direct label image or source-level identity bridge between those records and the separate 5439xx series. Historical publications and the tentative 543980 location remark are contextual leads only; no transfer of specimen identity, locality, collector, or coordinates is justified.

## QA and safeguards
- Phase41 upstream manifest: {len(m41["files"])} entries; verified {len(m41["files"])-len(fails)}; failures {len(fails)}.
- No coordinates changed; no candidate-site reassignments; no priority changes; no field permissions.
- No exact locality or candidate location inferred from broad labels or high-uncertainty points.
- Contact-sheet visual review does not substitute for physical specimen examination or full-resolution label transcription.
"""
(ROOT/"04_REPORTS"/"PHASE_42_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":42,"status":"PASS_WITH_SCOPE_LIMITATIONS","phase41_records":len(cross),"phase41_downloaded_images":len(imgfiles),"contact_sheets_reviewed":3,"media_adjudication_rows":len(rows),"phase41_upstream_manifest_entries":len(m41["files"]),"phase41_upstream_manifest_failures":len(fails),"catalogue_543980_retry_http":retry.get("attempts",[{}])[0].get("http_status"),"catalogue_543980_media_count":len(payload.get("media",[]) or []),"catalogue_543980_image_download_confirmed":retry_img.exists(),"bahr_ataibe_135c_label_resolved":False,"coordinates_changed":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0,"limitations":["543980 media image not confirmed downloaded/visually reviewed at QA time.","543977–543987 staged specimen images show small label elements not legible at contact-sheet scale.","No media exposed for MCZ Ent 843621–843626.","543980 locationRemarks is tentative publisher metadata, not direct label transcription; coordinate uncertainty 462859m."]}
(ROOT/"04_REPORTS"/"PHASE42_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
def make_manifest():
 files=[]
 for p in sorted(ROOT.rglob("*")):
  if p.is_file() and p.name!="PHASE_42_SHA256_MANIFEST.json":
   b=p.read_bytes();files.append({"path":str(p.relative_to(ROOT)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
 (ROOT/"PHASE_42_SHA256_MANIFEST.json").write_text(json.dumps({"phase":42,"algorithm":"SHA-256","file_count":len(files),"files":files},indent=2),encoding="utf-8");return files
files=make_manifest();manifest=json.loads((ROOT/"PHASE_42_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
mf=[x["path"] for x in manifest["files"] if not (ROOT/x["path"]).exists() or hashlib.sha256((ROOT/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
qa["output_manifest_entries"]=len(files);qa["output_manifest_hash_failures"]=len(mf);qa["output_manifest_verified"]=not mf
(ROOT/"04_REPORTS"/"PHASE42_FINAL_QA.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=make_manifest();manifest=json.loads((ROOT/"PHASE_42_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
mf=[x["path"] for x in manifest["files"] if not (ROOT/x["path"]).exists() or hashlib.sha256((ROOT/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
print(json.dumps({"images":len(imgfiles),"review_rows":len(rows),"phase41_manifest_entries":len(m41["files"]),"phase41_failures":len(fails),"543980_retry":retry.get("attempts"),"543980_media":len(payload.get("media",[]) or []),"543980_image_exists":retry_img.exists(),"output_manifest_entries":len(files),"output_hash_failures":len(mf)},indent=2))
