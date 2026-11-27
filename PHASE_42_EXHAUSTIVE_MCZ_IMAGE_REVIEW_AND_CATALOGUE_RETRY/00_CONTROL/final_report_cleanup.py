from pathlib import Path
import json,hashlib,datetime
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY")
q=R/"04_REPORTS"/"PHASE42_FINAL_QA.json";x=json.loads(q.read_text(encoding="utf-8"))
x["limitations"]=[
 "The 543977-543987 staging-board images were reviewed at contact-sheet scale; their small locality labels remain unreadable at that scale.",
 "No media exposed for MCZ Ent 843621-843626.",
 "The 543980 coordinate retains 462859 m uncertainty; the label supports a toponym and sub-number, not a precise location.",
 "The distinct catalogue references 235-b and 135-c are not reconciled."
]
report="""# Phase 42 - Exhaustive MCZ Image Review and Catalogue Retry

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Scope
- Phase 41 MCZ records: 27
- Phase 41 downloaded images: 18
- Contact sheets visually reviewed: 3
- Media adjudication rows: 19 (18 original media items plus retried 543980 image)
- Phase 41 upstream manifest entries: 30; verified: 30; failures: 0

## Direct label observations
- MCZ Ich 25539: handwritten specimen label visibly supports "Lac du Damas" and "Syrie" for that catalogue record. No precise georeference.
- MCZ Ent 30876: label image visible; provisional handwritten reading "Berze, Antiliban". This is a separate specimen and unrelated to Bahr Ataibe.
- MCZ Ent 543980: retry of GBIFID 1065318026 returned HTTP 200 and one MCZ image. Full-resolution inspection shows a handwritten locality card reading "Bahr Ataibe" and "235-b", adjacent to printed catalogue identifier 00543980. This is direct image evidence for catalogue 543980 only.
- MCZ Ent 543840 and 543977-543987: staging-board specimen images show QR/catalogue labels, but small locality text was not legible at contact-sheet scale. No transcription claimed.

## 543980 metadata and interpretation
Publisher-associated metadata records locality "Bahr Ataibe", verbatim locality "Bahr Ataibe; Syria", additional catalogue number "235 b", and a location remark suggesting "Bahrat-el-Atebe near Dimashk" as a possible interpretation. The record point is 35.0 N, 38.0 E with 462,859 m uncertainty. The label image directly confirms "Bahr Ataibe; 235-b" for this specimen, but does not establish a precise coordinate.

## The separate 135-c group
MCZ Ent 843621-843626 still exposes no media in the GBIF occurrence API. Those six records carry "Bahr Ataibe 135-c; Christiansen leg. Syria". The directly inspected 543980 card says "235-b", not "135-c". These catalogue/sub-number references must remain distinct. No source-level identity bridge has been established.

## Safeguards
- No coordinate changes, candidate-site reassignments, priority changes, or field approvals.
- No transfer of locality or specimen identity between catalogue numbers.
- No exact candidate location inferred from the broad historical toponym or high-uncertainty GBIF point.
- Remaining staging-board images were reviewed at contact-sheet scale only; full-resolution transcription was performed for 543980.

"""
(R/"04_REPORTS"/"PHASE_42_REPORT.md").write_text(report,encoding="utf-8")
q.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding="utf-8")
def build():
 fs=[]
 for f in sorted(R.rglob("*")):
  if f.is_file() and f.name!="PHASE_42_SHA256_MANIFEST.json":
   b=f.read_bytes();fs.append({"path":str(f.relative_to(R)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
 (R/"PHASE_42_SHA256_MANIFEST.json").write_text(json.dumps({"phase":42,"algorithm":"SHA-256","file_count":len(fs),"files":fs},indent=2),encoding="utf-8");return fs
fs=build();m=json.loads((R/"PHASE_42_SHA256_MANIFEST.json").read_text())
bad=[v["path"] for v in m["files"] if not (R/v["path"]).exists() or hashlib.sha256((R/v["path"]).read_bytes()).hexdigest()!=v["sha256"]]
x["output_manifest_entries"]=len(fs);x["output_manifest_hash_failures"]=len(bad);x["output_manifest_verified"]=not bad
q.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding="utf-8");fs=build()
print(json.dumps({"manifest_entries":len(fs),"hash_failures":len(bad),"qa_status":x["status"],"direct_label":"Bahr Ataibe; 235-b","135c_resolved":x["bahr_ataibe_135c_label_resolved"]},indent=2))
