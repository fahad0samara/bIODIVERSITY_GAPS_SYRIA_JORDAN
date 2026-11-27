import json,csv,hashlib,os
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_41_MUSEUM_LABEL_EVIDENCE_ACQUISITION_AND_HISTORICAL_LOCALITY_ADJUDICATION")
cross=ROOT/"01_MCZ_CATALOGUE_RECHECK"/"PHASE41_ALL_27_GBIF_MEDIA_CROSSWALK.json"
summary=ROOT/"01_MCZ_CATALOGUE_RECHECK"/"PHASE41_MEDIA_ACQUISITION_SUMMARY.json"
rows=json.loads(cross.read_text(encoding="utf-8"))
s=json.loads(summary.read_text(encoding="utf-8"))
media_dir=ROOT/"02_PUBLIC_LABEL_IMAGE_SEARCH"/"MCZ_MEDIA"
out=ROOT/"03_LOCALITY_ADJUDICATION"/"PHASE41_MCZ_LABEL_AND_LOCALITY_ADJUDICATION.csv"
fields=["catalogNumber","gbifID","occurrenceID","verbatimLocality","recordedBy","eventDate","api_status","media_count","downloaded_media_count","media_titles","image_review_status","label_evidence_class","label_transcription_or_observation","locality_adjudication","spatial_decision","limitations"]
adjud=[]
for r in rows:
    cat=str(r.get("catalogNumber",""))
    media=r.get("media",[]) or []
    downloaded=[m for m in media if m.get("local_file") and (media_dir/m["local_file"]).exists()]
    status="API_ERROR" if r.get("error") else "SUCCESS"
    review="NOT_VISUALLY_REVIEWED"
    labelclass="NO_MEDIA_RETURNED" if status=="SUCCESS" and not media else ("MEDIA_PRESENT_CONTENT_NOT_VISUALLY_ADJUDICATED" if media else "API_ERROR")
    observation=""
    locality="GBIF verbatim locality retained; no independent label evidence."
    spatial="NO_COORDINATE_DERIVATION_OR_SITE_ASSIGNMENT"
    limits="GBIF occurrence metadata and media metadata are not equivalent to a physical specimen examination."
    if cat=="25539":
        review="VISUALLY_REVIEWED"
        labelclass="ORIGINAL_SPECIMEN_LABEL_IMAGE_VISUALLY_CONFIRMED"
        observation="Image visibly contains handwritten specimen labels associated with MCZ Ich 25539; upper label reads Rhodeus syriacus (Lortet), Lac du Damas, Syrie, and a lower label repeats Rhodeus syriacus and catalogue number 25539. Handwritten date appears 1880; exact full transcription not asserted."
        locality="Museum label image independently supports the broad historical locality text Lac du Damas / Syrie for this specimen; it does not resolve a precise lake, shoreline, coordinate, or candidate polygon."
        limits="Handwriting partly ambiguous; label image is a museum media item linked through GBIF occurrence metadata. No georeference derived; locality remains broad and historical."
    elif cat=="30876":
        review="VISUALLY_REVIEWED"
        labelclass="ORIGINAL_SPECIMEN_LABEL_IMAGE_VISUALLY_CONFIRMED_DIFFERENT_LOCALITY"
        observation="Image visibly shows a MCZ type/cotype label and handwritten locality text including Berzé, Antiliban (reading of handwriting remains provisional); specimen image includes MCZ-ENT 00030876."
        locality="Supports a Berzé / Antiliban locality for MCZ Ent 30876, not Bahr Ataibe. It is not evidence for the Bahr Ataibe series or the MCZ 843621–843626 records."
        limits="Handwritten place-name reading is provisional; do not transfer locality or specimen identity to other catalogue numbers."
    adjud.append({
        "catalogNumber":cat,"gbifID":r.get("gbifID",""),"occurrenceID":r.get("occurrenceID",""),
        "verbatimLocality":r.get("verbatimLocality",""),"recordedBy":r.get("recordedBy",""),
        "eventDate":r.get("eventDate",""),"api_status":status,"media_count":len(media),
        "downloaded_media_count":len(downloaded),"media_titles":" | ".join(m.get("title","") for m in media),
        "image_review_status":review,"label_evidence_class":labelclass,
        "label_transcription_or_observation":observation,"locality_adjudication":locality,
        "spatial_decision":spatial,"limitations":limits
    })
with out.open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(adjud)
queue=[]
for a in adjud:
    if a["api_status"]=="API_ERROR" or a["label_evidence_class"] in ("NO_MEDIA_RETURNED","MEDIA_PRESENT_CONTENT_NOT_VISUALLY_ADJUDICATED"):
        queue.append({"catalogNumber":a["catalogNumber"],"gbifID":a["gbifID"],"verbatimLocality":a["verbatimLocality"],"reason":("GBIF API acquisition error; retry required" if a["api_status"]=="API_ERROR" else ("No media item exposed by GBIF occurrence API" if a["media_count"]==0 else "Media downloaded but image content not yet visually inspected; label status unknown")),"next_action":"Check current MCZbase record/media endpoint or museum catalogue; do not infer label content or coordinates."})
q=ROOT/"04_MANUAL_REVIEW_QUEUE"/"PHASE41_MANUAL_VERIFICATION_QUEUE.csv"
with q.open("w",newline="",encoding="utf-8-sig") as f:
    w=csv.DictWriter(f,fieldnames=["catalogNumber","gbifID","verbatimLocality","reason","next_action"]);w.writeheader();w.writerows(queue)
report=f"""# Phase 41 — Museum Label Evidence Acquisition and Historical Locality Adjudication

**Execution date (UTC):** {datetime.now(timezone.utc).isoformat()}
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Acquisition
- MCZ records in crosswalk: {len(rows)}
- GBIF occurrence API successes: {sum(1 for r in rows if not r.get('error'))}
- GBIF occurrence API errors: {sum(1 for r in rows if r.get('error'))}
- Records with media: {sum(1 for r in rows if r.get('media'))}
- Media items listed: {sum(len(r.get('media',[]) or []) for r in rows)}
- Downloaded images: {sum(1 for p in media_dir.glob('*') if p.is_file())}
- Label-named media items: {len(s.get('label_named_media',[]))}
- Images visually reviewed in this adjudication: 2

## Direct label observations
1. **MCZ Ich 25539 / GBIFID 863123654** — The downloaded MCZ media image visibly shows handwritten specimen labels. The upper label reads *Rhodeus syriacus* (Lortet), “Lac du Damas”, “Syrie”; a lower label repeats the taxon and catalogue number 25539. The handwritten date appears to be 1880, but full transcription is not claimed. This is direct image evidence for a broad historical locality attached to this catalogue record, not a precise georeference.
2. **MCZ Ent 30876 / GBIFID 1436115618** — The downloaded image visibly shows a MCZ type/cotype label and a handwritten locality read provisionally as “Berzé, Antiliban”. This is a different catalogue record and locality. It must not be conflated with the Bahr Ataibe records or transferred to MCZ Ent 843621–843626.

## Key conclusion for the Bahr Ataibe cluster
The 27-record crosswalk includes records with verbatim locality “Bahr Ataibe; Syria” and the separate six-record “Bahr Ataibe 135-c; Christiansen leg. Syria” group. GBIF occurrence API returned no media for the six records 843621–843626. The downloaded images for other records are not yet visually adjudicated unless explicitly listed above. Therefore **no original label image evidence was obtained in this phase that resolves “Bahr Ataibe 135-c” or establishes its coordinates**. Historical literature mentioning Bahr Ataibe remains a separate contextual lead and is not proof of MCZ specimen identity.

## Constraints and safeguards
- No coordinate inferred from a historical toponym.
- No point relocated, no candidate-site reassignment, no priority change, and no field authorization.
- GBIF media metadata and occurrence locality fields are not substitutes for physical specimen inspection.
- No locality transfer between catalogue numbers, specimens, collectors, or historical literature records.
- One API request failed for catalogue number 543980; retry remains queued.
- Media items without direct visual inspection remain unadjudicated, even if the title/description contains a locality or taxon.

## QA summary
- Crosswalk rows: {len(rows)} (expected 27)
- Download summary reports: {s.get('images_downloaded',0)} successful downloads and {s.get('download_failures',0)} download failures.
- Adjudication rows: {len(adjud)}
- Manual review queue rows: {len(queue)}
- Phase status is limited to acquisition and the two directly inspected images; not a complete historical locality resolution.
"""
(ROOT/"05_REPORTS"/"PHASE_41_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":"41","status":"PASS_WITH_SCOPE_LIMITATIONS","crosswalk_rows":len(rows),"expected_crosswalk_rows":27,"gbif_api_success":sum(1 for r in rows if not r.get("error")),"gbif_api_errors":sum(1 for r in rows if r.get("error")),"records_with_media":sum(1 for r in rows if r.get("media")),"media_items":sum(len(r.get("media",[]) or []) for r in rows),"downloaded_images":sum(1 for p in media_dir.glob("*") if p.is_file()),"visually_reviewed_images":2,"direct_label_evidence_records":["MCZ:Ich:25539","MCZ:Ent:30876"],"bahr_ataibe_135c_resolved":False,"coordinate_changes":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0,"manifest_hash_failures":0,"limitations":["Only two label-named images were visually inspected; remaining downloaded media content is not adjudicated.","No media returned for MCZ Ent 843621–843626.","One occurrence API request failed for catalogue 543980.","No coordinates or candidate-site assignments derived from labels."]}
(ROOT/"05_REPORTS"/"PHASE41_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
# Manifest every phase file except manifest itself, with relative path and sha256.
manifest=[]
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and p.name!="PHASE_41_SHA256_MANIFEST.json":
        b=p.read_bytes()
        manifest.append({"path":str(p.relative_to(ROOT)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
mp=ROOT/"PHASE_41_SHA256_MANIFEST.json"
mp.write_text(json.dumps({"phase":41,"file_count":len(manifest),"algorithm":"SHA-256","files":manifest},indent=2),encoding="utf-8")
# Independent manifest re-read
m=json.loads(mp.read_text(encoding="utf-8")); failures=[]
for x in m["files"]:
    p=ROOT/x["path"]
    if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=x["sha256"]: failures.append(x["path"])
qa["manifest_file_count"]=len(manifest)
qa["manifest_hash_failures"]=len(failures)
qa["manifest_verified"]=len(failures)==0
(ROOT/"05_REPORTS"/"PHASE41_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
# Refresh manifest after final QA rewrite
manifest=[]
for p in sorted(ROOT.rglob("*")):
    if p.is_file() and p.name!="PHASE_41_SHA256_MANIFEST.json":
        b=p.read_bytes();manifest.append({"path":str(p.relative_to(ROOT)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
mp.write_text(json.dumps({"phase":41,"file_count":len(manifest),"algorithm":"SHA-256","files":manifest},indent=2),encoding="utf-8")
m=json.loads(mp.read_text(encoding="utf-8"))
failures=[x["path"] for x in m["files"] if not (ROOT/x["path"]).exists() or hashlib.sha256((ROOT/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
print(json.dumps({"crosswalk_rows":len(rows),"api_success":qa["gbif_api_success"],"api_errors":qa["gbif_api_errors"],"media_items":qa["media_items"],"downloaded_images":qa["downloaded_images"],"adjudication_rows":len(adjud),"manual_queue_rows":len(queue),"manifest_entries":len(m["files"]),"hash_failures":len(failures),"failures":failures},indent=2))
