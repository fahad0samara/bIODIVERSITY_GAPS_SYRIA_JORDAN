from pathlib import Path
import json,csv,hashlib,datetime
P=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_43_HISTORICAL_CATALOGUE_NUMBER_CROSSWALK_AND_135C_IDENTITY_INVESTIGATION")
P36=P/"PHASE_36_SOURCE_LEVEL_GEOREFERENCING_INVESTIGATION"/"01_RAW_SOURCE_RECORDS"
P39=P/"PHASE_39_MUSEUM_RECORD_AND_HISTORICAL_LOCALITY_EVIDENCE_INTEGRATION"/"01_MUSEUM_RECORD_RECONCILIATION"/"PHASE39_MCZ_27_RECORD_EVIDENCE.csv"
P42=P/"PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY"/"02_CATALOGUE_RETRY"/"PHASE42_543980_RETRY_ADJUDICATION.json"
ids=["6181874806","6181874812","6181874823","6181874828","6181874865","6181874871"]
def loadgbif(gid):
 p=P36/f"GBIF_OCCURRENCE_{gid}.json"
 if not p.exists(): return {"_missing_file":str(p)}
 x=json.loads(p.read_text(encoding="utf-8"));return x.get("data",x)
rows=[]
for gid in ids+["1065318026"]:
 d=loadgbif(gid)
 rows.append({
 "gbifID":gid,"occurrenceID":d.get("occurrenceID"),"catalogNumber":d.get("catalogNumber"),
 "scientificName":d.get("scientificName"),"acceptedScientificName":d.get("acceptedScientificName"),
 "taxonRank":d.get("taxonRank"),"basisOfRecord":d.get("basisOfRecord"),
 "recordedBy":d.get("recordedBy"),"year":d.get("year"),"eventDate":d.get("eventDate"),
 "verbatimLocality":d.get("verbatimLocality"),"locality":d.get("locality"),
 "otherCatalogNumbers":d.get("otherCatalogNumbers"),"locationRemarks":d.get("locationRemarks"),
 "decimalLatitude":d.get("decimalLatitude"),"decimalLongitude":d.get("decimalLongitude"),
 "coordinateUncertaintyInMeters":d.get("coordinateUncertaintyInMeters"),
 "media_count":len(d.get("media",[]) or []),"media_identifiers":";".join(m.get("identifier","") for m in d.get("media",[]) or []),
 "datasetKey":d.get("datasetKey"),"references":d.get("references"),"issues":";".join(d.get("issues",[]) or [])
 })
with (R/"01_RECORD_LEVEL_COMPARISON"/"PHASE43_135C_VS_235B_RECORD_CROSSWALK.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
# Match against Phase39 source summary to preserve six-record source context.
with P39.open(encoding="utf-8-sig",newline="") as f: p39=list(csv.DictReader(f))
p39map={x["gbifID"]:x for x in p39}
cross=[]
for r in rows:
 old=p39map.get(r["gbifID"],{})
 cross.append({"gbifID":r["gbifID"],"catalogNumber":r["catalogNumber"],"occurrenceID":r["occurrenceID"],
 "scientificName":r["scientificName"],"Phase39_verbatimLocality":old.get("verbatimLocality"),
 "raw_record_verbatimLocality":r["verbatimLocality"],"recordedBy":r["recordedBy"],
 "otherCatalogNumbers":r["otherCatalogNumbers"],"year":r["year"],"taxonomic_comparison_group":"135-c ant records" if r["gbifID"] in ids else "235-b ant record",
 "media_count":r["media_count"],"interpretation":"Separate catalogue record; no identity merge authorized"})
with (R/"01_RECORD_LEVEL_COMPARISON"/"PHASE43_PHASE39_CROSSWALK.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.DictWriter(f,fieldnames=list(cross[0].keys()));w.writeheader();w.writerows(cross)
p42=json.loads(P42.read_text(encoding="utf-8"))
historical={
 "source":"Hoberlandt, L. (1983). Results of the Czechoslovak-Iranian Entomological Expeditions to Iran 1970, 1973 and 1977. Heteroptera, Leptopodidae. Acta entomologica Musei Nationalis Pragae 41: 99-105.",
 "page":103,"taxon":"Patapius spinosus [Rossi, 1790]","locality":"Syria: Bahr Ataibe",
 "date":"7-10 April 1953","locality_number":"235 c","specimen_count":"18 males and 27 females",
 "collector":"K. Christiansen","evidence_type":"Published taxonomic literature, further material examined",
 "identity_relation_to_MCZ_543980":"NOT_ESTABLISHED; MCZ 543980 is Tetramorium caespitum (Hymenoptera: Formicidae), whereas publication's Bahr Ataibe 235 c series is Patapius spinosus (Hemiptera: Leptopodidae).",
 "identity_relation_to_MCZ_843621_843626":"NOT_ESTABLISHED; 135-c records are currently only identified to genus Monomorium (Hymenoptera: Formicidae), and published 235-c series is Patapius spinosus (Hemiptera: Leptopodidae).",
 "url":"https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf",
 "source_lines":"PDF printed page 103; extracted lines 78-84",
 "decision":"Do not merge 135-c, 235-b and 235-c. Shared locality/collector strings are not sufficient to establish identity; taxonomic mismatch excludes the 1983 Patapius series as a direct identity bridge."
}
(R/"02_HISTORICAL_SOURCE_REVIEW"/"PHASE43_HOBERLANDT_1983_SOURCE_EXTRACTION.json").write_text(json.dumps(historical,indent=2,ensure_ascii=False),encoding="utf-8")
adjudication={
 "135c_records":len(ids),"135c_taxonomic_label":"Monomorium Mayr, 1855 (genus level only in GBIF record)","235b_record":"MCZ Ent 543980; Tetramorium caespitum; direct image label reads Bahr Ataibe; 235-b",
 "235c_publication":"Hoberlandt 1983; Patapius spinosus; 18 males + 27 females; 7-10 Apr 1953; K. Christiansen",
 "catalogue_number_decisions":{"135-c":"Preserve as verbatim occurrence locality suffix for MCZ Ent 843621-843626; not independently label-verified.","235-b":"Directly visible on MCZ Ent 543980 image; specimen taxon Tetramorium caespitum.","235-c":"Published Hoberlandt 1983 locality number for Patapius spinosus; separate taxon/source context."},
 "identity_resolution":"NOT_RESOLVED_FOR_135C",
 "crosswalk_decision":"NO_EQUIVALENCE_ESTABLISHED; keep three number strings as separate evidence entities",
 "reasoning":["235-b and 235-c differ by suffix and belong to different evidence objects.","The 1983 235-c literature series is Patapius spinosus (Hemiptera), not Tetramorium or Monomorium (Hymenoptera).","MCZ 543980 direct label only supports 235-b for that ant specimen.","Six 135-c records are Monomorium genus-level GBIF occurrence records; no source label image was exposed in prior API checks.","A shared collector name (K. Christiansen) and locality (Bahr Ataibe) cannot by themselves identify specimens or establish that number sequences are continuous."],
 "no_changes":{"coordinates":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0}
}
(R/"03_IDENTITY_ADJUDICATION"/"PHASE43_CATALOGUE_NUMBER_ADJUDICATION.json").write_text(json.dumps(adjudication,indent=2,ensure_ascii=False),encoding="utf-8")
# Upstream Phase42 manifest validation
m42=json.loads((P/"PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY"/"PHASE_42_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
fails=[]
for x in m42["files"]:
 p=P/"PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY"/x["path"]
 if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest()!=x["sha256"]:fails.append(x["path"])
(R/"04_REPORTS"/"PHASE43_UPSTREAM_PHASE42_MANIFEST_AUDIT.json").write_text(json.dumps({"phase42_manifest_entries":len(m42["files"]),"verified":len(m42["files"])-len(fails),"failures":fails},indent=2),encoding="utf-8")
report=f"""# Phase 43 - Historical Catalogue Number Crosswalk and 135-c Identity Investigation

**Execution date UTC:** {datetime.datetime.now(datetime.timezone.utc).isoformat()}
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Question
Can the MCZ 135-c records be identified or linked to the directly imaged 235-b record or the published 235-c series?

## Record-level comparison
- Six MCZ Ent records (843621, 843622, 843623, 843624, 843625, 843626) retain verbatim locality “Bahr Ataibe 135-c; Christiansen leg. Syria”. GBIF presents their taxon only at genus level: *Monomorium*.
- MCZ Ent 543980 is *Tetramorium caespitum*. Its downloaded original MCZ image visibly reads “Bahr Ataibe; 235-b”, adjacent to catalogue identifier 00543980.
- Thus 135-c and 235-b refer to separate catalogue records and the available evidence does not establish equivalence.

## Historical literature check
Hoberlandt (1983), page 103, reports “Syria: Bahr Ataibe, 7-10 April 1953 (loc. no. 235 c)” with 18 males and 27 females of *Patapius spinosus*, collected by K. Christiansen. This is a published 235-c series, but it is taxonomically distinct from the ant records:
- *Patapius spinosus*: Hemiptera, Leptopodidae.
- *Tetramorium caespitum*: Hymenoptera, Formicidae.
- *Monomorium* sp. records: Hymenoptera, Formicidae.

This taxonomic mismatch means the 1983 235-c publication is not a direct identity bridge for the MCZ ant records. The shared locality and collector do not justify merging specimen series.

## Adjudication
**135-c identity remains unresolved.** Preserve three separate evidence entities:
1. 135-c: six MCZ Ent *Monomorium* genus-level records; no label image established.
2. 235-b: MCZ Ent 543980, *Tetramorium caespitum*, directly imaged label.
3. 235-c: Hoberlandt 1983 published *Patapius spinosus* material, 18♂ + 27♀.

No catalogue number normalization, specimen identity transfer, locality coordinate derivation, or cross-series merger is permitted.

## Safeguards and QA
- Phase42 manifest: {len(m42["files"])} entries; verified {len(m42["files"])-len(fails)}; failures {len(fails)}.
- Phase43 raw record crosswalk contains {len(rows)} records (six 135-c records plus 543980 comparator).
- No coordinate edits, candidate reassignment, priority change, or field authorization.
- No Phase01-42 files were modified.
- Remaining limitation: no original MCZ label image for the six 135-c records; GBIF genus-level identification is not a specimen-level redetermination.
"""
(R/"04_REPORTS"/"PHASE_43_REPORT.md").write_text(report,encoding="utf-8")
qa={"phase":43,"status":"PASS_WITH_SCOPE_LIMITATIONS","records_compared":len(rows),"135c_records":len(ids),"235b_direct_image_record":"MCZ:Ent:543980","235c_historical_taxon":"Patapius spinosus","135c_identity_resolved":False,"catalogue_number_equivalence_established":False,"phase42_manifest_entries":len(m42["files"]),"phase42_manifest_failures":len(fails),"coordinates_changed":0,"candidate_reassignments":0,"priority_changes":0,"field_approvals":0,"limitations":["No original label images for the six 135-c MCZ records were found in prior GBIF media checks.","The six 135-c occurrence records are identified only to Monomorium genus in GBIF.","The Hoberlandt 1983 235-c publication concerns Patapius spinosus, a different order/family from the MCZ ant records.","The 235-b direct label image belongs to Tetramorium caespitum, not Monomorium."]}
(R/"04_REPORTS"/"PHASE43_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
def build():
 fs=[]
 for f in sorted(R.rglob("*")):
  if f.is_file() and f.name!="PHASE_43_SHA256_MANIFEST.json":
   b=f.read_bytes();fs.append({"path":str(f.relative_to(R)),"size_bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()})
 (R/"PHASE_43_SHA256_MANIFEST.json").write_text(json.dumps({"phase":43,"algorithm":"SHA-256","file_count":len(fs),"files":fs},indent=2),encoding="utf-8");return fs
fs=build();m=json.loads((R/"PHASE_43_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[x["path"] for x in m["files"] if not (R/x["path"]).exists() or hashlib.sha256((R/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
qa["output_manifest_entries"]=len(fs);qa["output_manifest_hash_failures"]=len(bad);qa["output_manifest_verified"]=not bad
(R/"04_REPORTS"/"PHASE43_FINAL_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
fs=build();m=json.loads((R/"PHASE_43_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
bad=[x["path"] for x in m["files"] if not (R/x["path"]).exists() or hashlib.sha256((R/x["path"]).read_bytes()).hexdigest()!=x["sha256"]]
print(json.dumps({"records_compared":len(rows),"135c_records":len(ids),"phase42_manifest_entries":len(m42["files"]),"phase42_failures":len(fails),"phase43_manifest_entries":len(fs),"phase43_hash_failures":len(bad),"status":qa["status"]},indent=2))
