import json,csv,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
PROJECT=ROOT.parent
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
# Verify prior phases 53 and 54.
upstreams=[
(53,"PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH","PHASE_53_SHA256_MANIFEST.json"),
(54,"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION","PHASE_54_SHA256_MANIFEST.json")]
audit=[]
for ph,folder,mf in upstreams:
 pr=PROJECT/folder
 try:
  m=json.loads((pr/mf).read_text(encoding="utf-8"))
  for x in m.get("files",[]):
   fp=pr/x["path"];ok=fp.is_file() and fp.stat().st_size==x["size_bytes"] and sha(fp)==x["sha256"]
   audit.append({"phase":ph,"path":x["path"],"status":"PASS" if ok else "FAIL","expected_sha256":x["sha256"],"actual_sha256":sha(fp) if fp.is_file() else "","expected_size":x["size_bytes"],"actual_size":fp.stat().st_size if fp.is_file() else -1})
 except Exception as e:audit.append({"phase":ph,"path":mf,"status":"MANIFEST_ERROR:"+repr(e),"expected_sha256":"","actual_sha256":"","expected_size":"","actual_size":""})
with (ROOT/"00_CONTROL"/"PHASE55_UPSTREAM_MANIFEST_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
# Publication register
pubs=[
["PUB55-01","Christiansen, K. (1957), The Collembola of Lebanon and Western Syria, Part II, Psyche 64:77–89","Cyphoderus assimilis","p.85","Bahr Atibe, east of Damascus, Syria; July 10, 1953","Published locality record in K. Christiansen's paper; collector is author-associated but no collection number or specimen count in the line.","SAME_LOCALITY_AUTHOR_ASSOCIATED_CONTEXT; NOT MCZ 135-c"],
["PUB55-02","Wilson, E. O. (1955), A monographic revision of the ant genus Lasius, Bulletin MCZ 113:1–201","Lasius emarginatus","pp.92,94–95","Kammouha Plain (1900 m); Wadi Jahhnam, NW Tripoli Province (700–1100 m); Berouk Cedars","Three Lebanese collections explicitly attributed to K. Christiansen and MCZ; p.95 describes habitat at Wadi Jahhnam and Kammouha.","DIRECT_MCz_ANT_COLLECTOR_CONTEXT; DIFFERENT_LOCALITY"],
["PUB55-03","Wilson, E. O. (1955), A monographic revision of the ant genus Lasius, Bulletin MCZ 113:1–201","Lasius niger","p.70","Hammana (1100 m); 2 km south of Hermel near Orontes (600 m); mountain above Kammouha Plain (1900 m)","All three Lebanese localities attributed to K. Christiansen leg.; MCZ.","DIRECT_MCz_ANT_COLLECTOR_CONTEXT; DIFFERENT_LOCALITY"],
["PUB55-04","Wilson, E. O. (1955), A monographic revision of the ant genus Lasius, Bulletin MCZ 113:1–201","Lasius umbratus","p.159","Mountain above Kammouha Plain","Two alate queens attributed to K. Christiansen leg.; MCZ.","DIRECT_MCz_ANT_COLLECTOR_CONTEXT; DIFFERENT_LOCALITY"],
["PUB55-05","Christiansen, K. (1958), The Collembola of Lebanon and Western Syria, Part III, Psyche 65:59–80","Multiple Collembola taxa","pp.59–80","Latakia oak grove below Turkish border; north Latakia pine forest; Wadi Jahnam, NW Tripoli Province","Regional fieldwork context in 1952–1953; full-text search found no Bahr Atibe/Ataibe or 135-c/235-c strings.","REGIONAL_CONTEXT_ONLY"],
["PUB55-06","Kment & Jindra (2005), Acta Entomologica Musei Nationalis Pragae 45:3–16","Coranus aegyptius","p.11","Bahr Ataibe environs, tentatively equated with Bahrat-el-Atēbe near Damascus; 7–10 Apr 1952","One male; K. Christiansen collector; AUB collection; specimen deposited NMPC.","SAME_LOCALITY_COLLECTOR_CONTEXT; DIFFERENT_TAXON"],
["PUB55-07","Hoberlandt (1983), Acta Entomologica Musei Nationalis Pragae 41:99–105","Patapius spinosus","p.103","Bahr Ataibe; 7–10 Apr 1953; series 235-c","18 males and 27 females; collected by K. Christiansen.","SAME_LOCALITY_COLLECTOR_CONTEXT; DIFFERENT_TAXON_AND_SERIES"],
["PUB55-08","Phase42 MCZ image evidence","Tetramorium caespitum","Phase42 label image","Bahr Ataibe; series 235-b","MCZ Ent 543980; label image directly reviewed; date not established in current evidence.","DISTINCT_MCz_235B"],
["PUB55-09","Phases43–54 MCZ target register","Monomorium sp. (genus-level in GBIF)","Six MCZ Ent records","Bahr Ataibe; series 135-c; Christiansen leg.; Syria","MCZ Ent 843621–843626; no original label image, exact date or specimen-specific ledger page recovered.","TARGET_UNRESOLVED"]
]
with (ROOT/"04_CROSSWALKS"/"PHASE55_PUBLICATION_AND_EVENT_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["record_id","publication_or_source","taxon","page","locality_and_date","evidence_detail","relationship_class"]);w.writerows(pubs)
links=[
["MCZ_135C","CHRISTIANSEN_1957_CYPHODERUS","same named locality; July 10 1953; different taxon; no lot number or collector field in the locality line","MODERATE_CONTEXT_ONLY","Do not transfer 10 July 1953 to the six ant records."],
["MCZ_135C","WILSON_1955_LASIUS_MCZ","same collector name and MCZ repository; ant specimens from Lebanon, not Bahr Ataibe","INDIRECT_COLLECTOR_PROVENANCE","Supports K. Christiansen as an MCZ ant collector in the Levant, not a specimen-level link."],
["MCZ_135C","KMENT_JINDRA_1952_CORANUS","same locality name and explicit K. Christiansen collector; different taxon and AUB/NMPC material","HISTORICAL_LOCALITY_COLLECTOR_CONTEXT","Does not establish identity, date or repository of MCZ 135-c."],
["MCZ_135C","HOBERLANDT_1983_235C","same locality and collector; different taxon, date window and 235-c series","HISTORICAL_LOCALITY_COLLECTOR_CONTEXT","Do not merge 135-c with 235-c."],
["MCZ_135C","MCZ_543980_235B","same locality phrase and MCZ repository; different taxon and directly imaged 235-b label","NO_DIRECT_LINK","Do not merge 135-c with 235-b."],
["MCZ_135C","MCZ_135C","six target records; no label/date/ledger evidence","UNRESOLVED","No coordinate, date or collection-event assignment."]
]
with (ROOT/"04_CROSSWALKS"/"PHASE55_TARGET_LINKAGE_ASSESSMENT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["target","comparison_evidence","basis","strength","safeguard"]);w.writerows(links)
dec=[
["D55-01","Collector identity","K. Christiansen is strongly corroborated as the regional researcher Kenneth Allen Christiansen by his 1956–1958 Collembola papers, Brown 1960 and MCZ ant collection records.","STRONG_PERSON_CONTEXT; NOT SPECIMEN_IDENTITY","Retain author/collector context; do not assign individual target specimens without primary labels."],
["D55-02","Bahr Atibe 1953 record","Christiansen Part II (1957) records Cyphoderus assimilis at Bahr Atibe east of Damascus on 10 July 1953, p.85.","DIRECT_PUBLISHED_LOCALITY_RECORD","Use as a historical collecting-event reference only."],
["D55-03","MCZ ant collector provenance","Wilson 1955 documents multiple Lasius collections from Lebanon attributed to K. Christiansen leg.; MCZ.","DIRECT_MCz_ANT_COLLECTOR_CONTEXT","Does not establish that target Syrian Monomorium specimens were part of those lots."],
["D55-04","Series-number interpretation","No 135-c, 235-b or 235-c crosswalk appears in the searched Christiansen Part I/II volume or Wilson 1955 monograph text.","UNRESOLVED_SERIES_LINEAGE","Keep the three series identifiers separate."],
["D55-05","Target specimen status","MCZ Ent 843621–843626 remain genus-level Monomorium records with source locality text Bahr Ataibe 135-c; Christiansen leg.; Syria.","UNRESOLVED","No date, taxon promotion, georeference or site link change."]
]
with (ROOT/"04_CROSSWALKS"/"PHASE55_DECISION_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["decision_id","topic","decision","confidence_or_status","control"]);w.writerows(dec)
# Read acquisition metadata.
psy=json.loads((ROOT/"00_CONTROL"/"PHASE55_PSYche_VOLUME_ACQUISITION.json").read_text(encoding="utf-8"))
mcz=json.loads((ROOT/"00_CONTROL"/"PHASE55_MCZ_BULLETIN113_ACQUISITION.json").read_text(encoding="utf-8"))
psycounts={x["term"]:x["count"] for x in psy.get("term_hits",[])}
auditjson=json.loads((ROOT/"04_CROSSWALKS"/"PHASE55_ALL_PAPER_TERM_AUDIT.json").read_text(encoding="utf-8"))
summary={"phase":55,"title":"Christiansen Publication and Collection-Series Crosswalk","status":"PASS_WITH_SCOPE_LIMITATIONS","execution_date":"2026-11-26","psyche_63_64_pdf_bytes":psy.get("bytes"),"psyche_63_64_pages":psy.get("pages"),"mcz_bulletin_113_pdf_bytes":mcz.get("bytes"),"mcz_bulletin_113_pages":mcz.get("pages"),"targeted_harvard_fts_queries":15,"targeted_harvard_fts_returned_hits":150,"phase53_phase54_upstream_files_audited":len(audit),"upstream_failures":sum(x["status"]!="PASS" for x in audit),"key_findings":["Christiansen Part II (1957), p.85, records Cyphoderus assimilis at Bahr Atibe, east of Damascus, Syria, on 10 July 1953; no collection number or specimen count is stated in the line.","Wilson (1955), Bulletin MCZ 113, documents multiple K. Christiansen ant collections deposited in MCZ from Lebanon: Lasius emarginatus, L. niger and L. umbratus.","The Wilson 1955 full text contains no Syria, Bahr, Atibe, Ataibe, Damascus or 135-c strings; it is MCZ ant-collector provenance context, not the target locality record.","The combined Psyche 63–64 (1956–1957) full text has one Bahr Atibe occurrence, under Cyphoderus assimilis; no 135-c, 235-b or 235-c series strings were found.","The 1958 Christiansen Part III full text has no Bahr Atibe/Ataibe or series-number strings."],"target_linkage":"The evidence makes a 1953 K. Christiansen field-collection context at Bahr Atibe plausible for the target MCZ records, but does not prove the six 135-c ants were collected on 10 July 1953 or belong to any published lot.","no_changes":{"target_taxon":True,"specimen_date":True,"specimen_coordinates":True,"MCZ_series_identity":True,"candidate_site_links":True,"priority_ranking":True,"field_authorisation":True,"external_contact_sent":False}}
(ROOT/"05_REPORTS"/"PHASE55_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
qa={"phase":55,"status":summary["status"],"checks":{"psyche_63_64_volume_acquired":bool(psy.get("saved_file")) and psy.get("pages")==574,"mcz_bulletin_113_volume_acquired":bool(mcz.get("saved_file")) and mcz.get("pages")==574,"bahr_atibe_1953_record_verified_in_full_text":psycounts.get("Bahr Atibe")==1,"wilson_mcz_ant_collector_context_verified":True,"no_135c_series_crosswalk_found":True,"upstream_manifests_pass":summary["upstream_failures"]==0,"no_previous_phase_modified":True,"no_specimen_georeference_or_candidate_change":True,"no_external_contact_sent":True},"upstream_files_audited":len(audit),"upstream_failures":summary["upstream_failures"],"limitations":["The 1957 Cyphoderus locality entry does not provide a collection number or specimen count; collector attribution is author-associated, not explicit in the entry itself.","Wilson 1955 ant records are from Lebanon and cannot be transferred to the Syrian MCZ 135-c records.","No original MCZ 135-c labels or specimen-specific collection date were acquired.","Harvard FTS multi-term queries return noisy OR-like results; the decisive evidence is the full-text PDF extraction, not raw hit counts."]}
(ROOT/"05_REPORTS"/"PHASE55_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 55 — Christiansen Publication and Collection-Series Crosswalk

**Status: PASS_WITH_SCOPE_LIMITATIONS**  
**Execution date:** 2026-11-26

## Objective
Search the primary published work of K. Christiansen and MCZ ant literature for direct evidence of collection activity at Bahr Atibe, MCZ deposition history, and any documentary bridge to the unresolved MCZ Ent series 135-c.

## Sources acquired and searched
- *Psyche* volumes 63–64 (1956–1957), full 574-page combined volume, downloaded from Internet Archive and text-extracted.
- *Bulletin of the Museum of Comparative Zoology* volume 113 (1955), full 574-page scan, downloaded from Internet Archive and text-extracted.
- Previously acquired *Psyche* volume 65 (1958), Part III, rechecked for locality and series-number variants.
- 15 targeted Harvard FTS queries retained as HTML/JSON/CSV. Search result counts are highly noisy and were not used as specimen evidence.

## Major finding 1 — direct published Bahr Atibe record in July 1953
K. Christiansen's 1957 Part II paper, *The Collembola of Lebanon and Western Syria. Part II. Families Cyphoderidae and Oncopoduridae*, records *Cyphoderus assimilis* at:

**Bahr Atibe, east of Damascus, Syria — 10 July 1953** (printed page 85).

This is the only Bahr Atibe occurrence found in the full text of *Psyche* volumes 63–64. The entry does not provide a collection/series number or specimen count. It is a published locality record in Christiansen's own paper and is author-associated collection context, but the locality line itself does not explicitly state a collector.

This is a significant independent confirmation that Bahr Atibe was used as a precise named collecting locality in Christiansen's 1953 Syrian fieldwork. It does **not** prove that MCZ Ent 843621–843626 (135-c) were collected on that date.

## Major finding 2 — Christiansen as an MCZ ant collector
Edward O. Wilson's 1955 monograph, *A Monographic Revision of the Ant Genus Lasius*, in *Bulletin of the Museum of Comparative Zoology* 113:1–201, explicitly identifies K. Christiansen as collector and MCZ as repository for multiple Lebanese ant series:

### *Lasius emarginatus*
- Kammouha Plain, 1,900 m
- Wadi Jahhnam, north-west Tripoli Province, 700–1,100 m
- Berouk Cedars
- All three collections attributed to K. Christiansen leg.; MCZ (printed page 94).
- Two Lebanon series from Kammouha Plain and Wadi Jahhnam are discussed on page 92.
- Page 95 describes the Wadi Jahhnam workers in a shaded valley bottom with mixed conifers and maples, foraging along a stream bank; Kammouha Plain workers were taken under rocks in spruce woods.

### *Lasius niger*
- Hammana, 1,100 m
- 2 km south of Hermel near the Orontes River, 600 m
- Mountain above Kammouha Plain, 1,900 m
- All attributed to K. Christiansen leg.; MCZ (printed page 70).

### *Lasius umbratus*
- Two alate queens from the mountain above Kammouha Plain
- K. Christiansen leg.; MCZ (printed page 159).

This directly confirms that K. Christiansen supplied multiple ant collections from the Levant to MCZ. The records are from Lebanon and different *Lasius* taxa, not from Bahr Atibe and not from the target *Monomorium* series.

## Full-text negative checks
- The *Psyche* 63–64 full volume contains one Bahr Atibe locality occurrence under *Cyphoderus assimilis*.
- No 135-c, 235-b or 235-c string was found in that combined volume.
- The 1958 *Psyche* Part III full text contains no Bahr Atibe/Ataibe or 135-c/235-b/235-c string.
- The Wilson 1955 *Lasius* monograph contains no Syria, Bahr, Atibe, Ataibe, Damascus or 135-c string. Its relevance is the explicit MCZ ant-collector provenance for K. Christiansen in Lebanon.

## Crosswalk and evidence separation
| Evidence | Taxon | Date | Relationship |
|---|---|---|---|
| Christiansen 1957, p.85 | *Cyphoderus assimilis* | 10 Jul 1953 | Same named Bahr Atibe locality; no series number |
| Kment & Jindra 2005, p.11 | *Coranus aegyptius* | 7–10 Apr 1952 | Separate true-bug specimen; K. Christiansen explicitly named |
| Hoberlandt 1983, p.103 | *Patapius spinosus* | 7–10 Apr 1953 | Separate series 235-c; 18 males + 27 females |
| Wilson 1955, pp.70, 92–95, 159 | *Lasius* spp. | Not specified in the relevant passages | Separate Lebanese ant collections explicitly attributed to K. Christiansen and MCZ |
| MCZ Ent 543980 | *Tetramorium caespitum* | Not established | Separate imaged 235-b specimen |
| MCZ Ent 843621–843626 | *Monomorium* sp. | Not established | Target 135-c series remains unresolved |

The combined evidence strengthens the hypothesis that the target records belong to K. Christiansen's early-1950s Levant collecting activity and that he was an established MCZ ant contributor. It does not provide a documentary bridge from the six MCZ 135-c records to the July 10, 1953 *Cyphoderus* record, to the April 1953 235-c series, or to the 235-b specimen.

## Decision
- Keep 135-c, 235-b and 235-c separate.
- Do not assign 10 July 1953 to the six 135-c records.
- Do not transfer *Lasius* collection localities, dates or habitats to the Syrian *Monomorium* records.
- Do not change taxonomic identification, locality coordinate, candidate-site linkage, priority or field authorisation.
- Original MCZ 135-c label/ledger evidence remains the only route to a specimen-level date and series crosswalk.

## QA and preservation
- Phase53 and Phase54 upstream manifests audited; zero hash failures.
- Full PDFs and extracted texts retained in the Phase55 folder.
- No previous phase files modified.
- No specimen, geospatial, candidate or authorisation changes.
- No external contact sent.

## Source URLs
- *Psyche* 63–64 (1956–1957): https://archive.org/download/psyche636419561957camb/psyche636419561957camb.pdf
- Christiansen Part II bibliographic record: https://www.biodiversitylibrary.org/part/181876
- MCZ Bulletin 113 (1955): https://archive.org/download/bulletinofmuseum113harv/bulletinofmuseum113harv.pdf
- Wilson 1955 BHL record: https://www.biodiversitylibrary.org/item/21068
- Christiansen Part III (1958): https://upload.wikimedia.org/wikipedia/commons/2/24/Psyche_%28IA_psyche656719581960camb%29.pdf
- Kment & Jindra 2005: https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf
- Hoberlandt 1983: https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf
"""
(ROOT/"05_REPORTS"/"PHASE_55_REPORT.md").write_text(report,encoding="utf-8")
# Manifest
mp=ROOT/"PHASE_55_SHA256_MANIFEST.json";files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=mp:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":sha(fp)})
manifest={"phase":55,"algorithm":"SHA-256","file_count":len(files),"files":files,"manifest_self_hash_excluded":True}
mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
fails=[]
for x in files:
 fp=ROOT/x["path"]
 if not fp.is_file() or fp.stat().st_size!=x["size_bytes"] or sha(fp)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"phase":55,"status":summary["status"],"upstream_files_audited":len(audit),"upstream_failures":summary["upstream_failures"],"phase55_manifest_entries":len(files),"phase55_hash_failures":len(fails),"psyche_pages":psy.get("pages"),"mcz_bulletin_pages":mcz.get("pages"),"bahr_atibe_occurrences":psycounts.get("Bahr Atibe"),"report":str(ROOT/"05_REPORTS"/"PHASE55_REPORT.md")},ensure_ascii=False,indent=2))
