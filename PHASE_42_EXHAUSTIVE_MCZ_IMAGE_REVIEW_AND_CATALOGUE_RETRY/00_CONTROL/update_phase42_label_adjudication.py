from pathlib import Path
import json,csv,hashlib
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
csvp=ROOT/"03_IMAGE_ADJUDICATION"/"PHASE42_ALL_MEDIA_VISUAL_REVIEW.csv"
with csvp.open(encoding="utf-8-sig",newline="") as f:
 rows=list(csv.DictReader(f)); fields=list(rows[0].keys())
for r in rows:
 if r["catalogNumber"]=="543980":
  r["image_file"]="MCZ_543980_1.jpg"
  r["contact_sheet_review"]="FULL_RESOLUTION_IMAGE_VISUALLY_REVIEWED"
  r["image_class"]="ORIGINAL_SPECIMEN_LABEL_IMAGE_CONFIRMS_BAHR_ATAIBE_235B"
  r["visual_observation"]="Full-resolution museum image visibly shows handwritten locality card reading 'Bahr Ataibe' and '235-b', adjacent to printed MCZ-ENT catalogue identifier 00543980. This is direct label evidence for MCZ Ent 543980 only."
  r["georeference_decision"]="NO_COORDINATE_DERIVED; label confirms toponym only"
with csvp.open("w",encoding="utf-8-sig",newline="") as f:
 w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
# Update retry adjudication with image evidence
p=ROOT/"02_CATALOGUE_RETRY"/"PHASE42_543980_RETRY_ADJUDICATION.json"
x=json.loads(p.read_text(encoding="utf-8"))
x["image_file"]="MCZ_543980_1.jpg"
x["image_sha256"]=hashlib.sha256((ROOT/"02_CATALOGUE_RETRY"/"MCZ_543980_1.jpg").read_bytes()).hexdigest()
x["image_visual_review"]="FULL_RESOLUTION_REVIEWED"
x["direct_label_transcription"]="Bahr Ataibe; 235-b"
x["direct_label_interpretation"]="The original museum image visibly links the locality text Bahr Ataibe and sub-number 235-b to catalogue number 00543980. This is direct label evidence for this catalogue record. It does not identify or equate the separate 135-c specimens."
x["downloaded_image_confirmed"]=True
p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding="utf-8")
# Rewrite report to supersede the interim pending-download statement
rp=ROOT/"04_REPORTS"/"PHASE_42_REPORT.md"
s=rp.read_text(encoding="utf-8")
s=s.replace("The image download for 543980 was attempted separately, but file availability and image content were not confirmed at final QA time; it remains pending visual review.","The media image was successfully downloaded and inspected at full resolution. The image visibly shows a handwritten locality card reading “Bahr Ataibe” and “235-b”, adjacent to the printed MCZ-ENT catalogue identifier 00543980. This is direct museum-image evidence for MCZ Ent 543980.")
s=s.replace("This is publisher-supplied catalogue/georeferencing metadata and a possible historical toponym interpretation, not an original label transcription and not proof that the specimen was collected at a uniquely resolved place. The very large uncertainty remains controlling. No coordinate is corrected or promoted.","The publisher metadata's tentative interpretation is corroborated at the broad toponym level by the directly inspected specimen image: the card reads “Bahr Ataibe” and “235-b”. The image does not show “135-c”. Therefore it directly supports catalogue 543980 / sub-number 235-b only, and does not establish identity with the separate 843621–843626 / 135-c series. The very large coordinate uncertainty remains controlling. No coordinate is corrected or promoted.")
s=s.replace("The six records 843621–843626 still expose no media in the GBIF occurrence API. Phase42 did not establish a direct label image or source-level identity bridge between those records and the separate 5439xx series. Historical publications and the tentative 543980 location remark are contextual leads only; no transfer of specimen identity, locality, collector, or coordinates is justified.","The six records 843621–843626 still expose no media in the GBIF occurrence API. The 543980 image directly confirms “Bahr Ataibe; 235-b”, whereas the six records carry “Bahr Ataibe 135-c; Christiansen leg. Syria”. The differing suffixes (235-b vs 135-c) must be preserved as distinct specimen/catalogue references. No source-level identity bridge between these records has been established. No transfer of specimen identity, collector, or coordinates is justified.")
rp.write_text(s,encoding="utf-8")
qa=json.loads((ROOT/"04_REPORTS"/"PHASE42_FINAL_QA.json").read_text(encoding="utf-8"))
qa["catalogue_543980_image_download_confirmed"]=True
qa["catalogue_543980_image_full_resolution_reviewed"]=True
qa["catalogue_543980_direct_label_text"]="Bahr Ataibe; 235-b"
qa["catalogue_543980_label_evidence"]="DIRECT_IMAGE_CONFIRMED_FOR_CATALOGUE_543980_ONLY"
qa["bahr_ataibe_135c_label_resolved"]=False
qa["key_limitation"]="Direct label confirms 235-b for MCZ Ent 543980; it does not resolve or equate the separate 135-c records 843621–843626."
(ROOT/"04_REPORTS"/"PHASE42_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
# Refresh and verify Phase42 manifest
def manifest():
 fs=[]
 for f in sorted(ROOT.rglob("*")):
  if f.is_file() and f.name!="PHASE_42_SHA256_MANIFEST.json":
   b=f.read_bytes();fs.append({"path":str(f.relative_to(ROOT)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
 (ROOT/"PHASE_42_SHA256_MANIFEST.json").write_text(json.dumps({"phase":42,"algorithm":"SHA-256","file_count":len(fs),"files":fs},indent=2),encoding="utf-8")
 return fs
fs=manifest();m=json.loads((ROOT/"PHASE_42_SHA256_MANIFEST.json").read_text())
bad=[x["path"] for x in m["files"] if not (ROOT/x["path"]).exists() or hashlib.sha256((ROOT/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
qa["output_manifest_entries"]=len(fs);qa["output_manifest_hash_failures"]=len(bad);qa["output_manifest_verified"]=not bad
(ROOT/"04_REPORTS"/"PHASE42_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
fs=manifest();m=json.loads((ROOT/"PHASE_42_SHA256_MANIFEST.json").read_text())
bad=[x["path"] for x in m["files"] if not (ROOT/x["path"]).exists() or hashlib.sha256((ROOT/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
print(json.dumps({"media_rows":len(rows),"543980_label":"Bahr Ataibe; 235-b","135c_resolved":False,"manifest_entries":len(fs),"hash_failures":len(bad)},indent=2))
