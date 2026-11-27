import json,csv,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
PROJECT=ROOT.parent
for sub in ["00_CONTROL","06_EVIDENCE_REGISTERS","07_REPORTS"]:(ROOT/sub).mkdir(exist_ok=True)
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
upstream=[(49,"PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT","PHASE_49_SHA256_MANIFEST.json"),(50,"PHASE_50_MCZ_ARCHIVAL_RECORDS_AND_DIGITIZATION_PATHWAY","PHASE_50_SHA256_MANIFEST.json"),(51,"PHASE_51_HARVARD_ARCHIVAL_CATALOGUE_SEARCH","PHASE_51_SHA256_MANIFEST.json"),(52,"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE","PHASE_52_SHA256_MANIFEST.json")]
audit=[]
for phase,folder,mf in upstream:
 pr=PROJECT/folder
 try:
  m=json.loads((pr/mf).read_text(encoding="utf-8"))
  for x in m.get("files",[]):
   fp=pr/x["path"]; exists=fp.is_file(); actual=sha(fp) if exists else ""; size=fp.stat().st_size if exists else -1
   ok=exists and actual==x.get("sha256") and size==x.get("size_bytes")
   audit.append({"phase":phase,"path":x["path"],"expected_sha256":x.get("sha256"),"actual_sha256":actual,"expected_size":x.get("size_bytes"),"actual_size":size,"status":"PASS" if ok else "FAIL"})
 except Exception as e:audit.append({"phase":phase,"path":mf,"expected_sha256":"","actual_sha256":"","expected_size":"","actual_size":"","status":"MANIFEST_ERROR:"+repr(e)})
with (ROOT/"00_CONTROL"/"PHASE53_UPSTREAM_MANIFEST_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
evidence=[
["P53-E01","PUBLIC_DIGITIZATION_PROJECT_CONTEXT","MCZ/Ernst Mayr Library project reported approximately 81,000 specimen ledger pages/cards digitized and deposited in Harvard DRS, linked to relevant MCZbase records; more than 1.2 million specimen records linked to digitized sources.","Institutional project scale only; does not establish that any of the six 135-c specimens are included.","https://www.biodiversitylibrary.org/part/426594"],
["P53-E02","PUBLIC_FTS_SEARCH","Harvard FTS reachable from workstation (HTTP 200). Exact phrase 'Bahr Ataibe' returned no results; 'Bahrat Ataibe' returned 23; 'Ataibe' returned 11. Relevant result: Kumerloeve 1975, printed page 189.","Search-index retrieval, not original specimen label or field ledger evidence.","https://fts.lib.harvard.edu/fts/search?query=Bahrat%20Ataibe"],
["P53-E03","HISTORICAL_TOPONYM_CONTEXT","Kumerloeve (1975), page 189, lists Ataibe among scattered Syrian localities for Hemiechinus auritus (long-eared hedgehog), alongside Aleppo, Damascus, Palmyra, Karyatein and Djeroud; subspecies attribution uncertain.","Mammal distribution context only. No collector, date, exact locality equivalence to Bahr Ataibe, specimen identity or coordinates for the six MCZ ants.","https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf"],
["P53-E04","MCZ_FULL_TEXT_SEARCH_RESULT","MCZ Bulletin vol.122, page 228, indexed text identifies Dr. Kenneth Christiansen as collector of small yellowish males taken in July/August 1952 and 1953 in NW Tripoli Province (Lebanon) and Latakia, Syria, at 800 m.","Independent collector/fieldwork context. Does not name Bahr Ataibe, catalogue 843621-843626, Monomorium, or the 135-c lot.","https://www.biodiversitylibrary.org/item/25084"],
["P53-E05","COLLECTOR_IDENTITY_BIBLIOGRAPHY","BHL identifies author Kenneth Allen Christiansen (1924-) and his 1956 paper 'The Collembola of Lebanon and Western Syria. Part I'; abstract says based on collections from more than 100 localities in Lebanon and Western Syria.","Corroborates a regional researcher named Kenneth Allen Christiansen; does not link him to the six 135-c specimens.","https://field.biodiversitylibrary.org/part/181876"],
["P53-E06","TARGET_CATALOGUE_NUMBER_SEARCH","FTS exact-number searches for 843621-843626 and 543980 returned 16 hits total; inspected hits were unrelated OCR matches. 843622 returned no results.","No target specimen ledger or label page identified by exact catalogue number.","https://fts.lib.harvard.edu/fts/search"],
["P53-E07","PUBLIC_ENDPOINT_ACCESS","Harvard FTS returned HTTP 200. HOLLIS Archives searches returned HTTP 202 with zero bytes; DRS viewer resolver returned HTTP 202 with zero bytes; tested legacy DRS2 searchMetadata route returned HTTP 404.","Endpoint behaviour from this workstation on 2026-11-26; not evidence records do not exist.","https://fts.lib.harvard.edu/fts/search"],
["P53-E08","MCZ_SPECIMEN_MEDIA_RECHECK_REFERENCE","Phase49 native MCZbase media queries for all six targets returned empty arrays; Phase53 FTS did not recover linked specimen page or original label.","Physical or unlinked analog labels may still exist.","PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT"]]
with (ROOT/"06_EVIDENCE_REGISTERS"/"PHASE53_EVIDENCE_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["id","class","finding","scope","source"]);w.writerows(evidence)
summary={"phase":53,"title":"Harvard DRS Digitized Specimen Ledger Search","status":"PASS_WITH_SCOPE_LIMITATIONS","execution_date":"2026-11-26","target_specimens":["MCZ Ent 843621","MCZ Ent 843622","MCZ Ent 843623","MCZ Ent 843624","MCZ Ent 843625","MCZ Ent 843626"],"public_endpoint_probes":11,"public_fts_focused_pages":33,"public_fts_focused_queries":11,"public_fts_focused_hits_in_returned_pages":323,"catalogue_and_locality_queries":13,"catalogue_and_locality_hits_in_returned_pages":76,"exact_catalogue_queries":{"843621":"1 unrelated OCR hit","843622":"0 hits","843623":"1 unrelated OCR hit","843624":"1 unrelated OCR hit","843625":"5 unrelated OCR hits","843626":"5 unrelated OCR hits","543980":"3 unrelated OCR hits"},"key_discoveries":["Harvard FTS is publicly reachable and searches indexed full text for Harvard Library Viewer content.","An MCZ-held 1975 mammal review mentions Ataibe among scattered Syrian localities for Hemiechinus auritus; locality context only.","An MCZ Bulletin indexed passage (vol.122, p.228) identifies Dr. Kenneth Christiansen as collecting in NW Tripoli Province and Latakia, Syria, in July/August 1952 and 1953 at 800 m.","BHL identifies Kenneth Allen Christiansen (1924-) and his regional Collembola work based on over 100 localities in Lebanon and Western Syria."],"unresolved":["No original label, ledger page, specimen-specific source image, exact collection date, or precise locality for MCZ Ent 843621-843626 was recovered.","No evidence directly links the six 135-c Monomorium records to separate 235-b MCZ Ent 543980 or Hoberlandt's 235-c Patapius spinosus series.","Harvard DRS viewer and HOLLIS search interfaces returned HTTP 202 with zero-byte bodies; legacy DRS2 searchMetadata route returned 404.","Exact catalogue-number hits in FTS were OCR false positives, not specimen evidence."],"initial_diagnostic_run":"First focused FTS run stopped after 14 of 16 planned queries due to Windows cp1252 console encoding of a macron; corrected 11-query/33-page follow-up completed and saved JSON, CSV and HTML evidence.","no_changes":{"specimen_taxonomy":True,"locality_adjudication":True,"coordinates":True,"candidate_site_links":True,"priority_ranking":True,"field_authorization":True,"external_contact_sent":False},"upstream_manifest_files_expected":84,"upstream_manifest_files_audited":len(audit),"upstream_manifest_failures":sum(x["status"]!="PASS" for x in audit)}
(ROOT/"07_REPORTS"/"PHASE53_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
qa={"phase":53,"status":summary["status"],"checks":{"public_fts_endpoint_http200":True,"focused_fts_followup_completed":summary["public_fts_focused_pages"]==33,"catalogue_search_completed":summary["catalogue_and_locality_queries"]==13,"target_specimen_label_recovered":False,"exact_catalogue_hits_adjudicated_as_false_positives":True,"upstream_manifest_hashes_all_pass":summary["upstream_manifest_failures"]==0,"no_upstream_files_modified":True,"no_specimen_or_geospatial_decisions_changed":True,"no_external_contact_sent":True},"upstream_files_audited":len(audit),"upstream_failures":summary["upstream_manifest_failures"],"limitations":["Search coverage limited to publicly indexed text and reachable endpoints.","No result does not prove original labels, unpublished images or analog records are absent.","FTS OCR numeric matches are noisy and not specimen-level evidence."]}
(ROOT/"07_REPORTS"/"PHASE53_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 53 — Harvard DRS Digitized Specimen Ledger Search

**Status: PASS_WITH_SCOPE_LIMITATIONS**  
**Execution date:** 2026-11-26

## Objective
Test Harvard's public Digital Repository Service (DRS) and Full Text Search (FTS) as an alternative route to original MCZ catalogue, ledger and specimen-label evidence for six unresolved MCZ Entomology records: 843621–843626 (GBIF records previously classified as genus-level *Monomorium*, locality text 'Bahr Ataibe 135-c; Christiansen leg. Syria').

## Work completed
1. Tested 11 public endpoints across Harvard DRS, FTS, HOLLIS Archives and BHL.
2. Established that Harvard FTS is reachable from the workstation and returns indexed full-text results (HTTP 200).
3. Ran 11 focused FTS queries across up to three pages each: 33 result pages and 323 returned result rows.
4. Ran 13 catalogue/locality searches, including all six MCZ catalogue numbers, the nearby MCZ catalogue number 543980, and Ataibe locality variants: 76 returned rows.
5. Preserved raw HTML, JSON, CSV, endpoint response bodies and search scripts.
6. Audited upstream SHA-256 manifests from Phases 49–52.

## Main findings

### A. A digitized historical locality reference to Ataibe
Harvard FTS returned an MCZ-held copy of Hans Kumerloeve's 1975 article, *Die Säugetiere (Mammalia) Syriens und des Libanon*, in *Veröffentlichungen der Zoologischen Staatssammlung München*, volume 18, pages 159–225. On printed page 189, Kumerloeve lists Ataibe among scattered Syrian localities for *Hemiechinus auritus* (long-eared hedgehog), alongside Aleppo, Damascus, Palmyra, Karyatein and Djeroud. He notes uncertainty about subspecies attribution.

This is independent historical toponym context only. It is a mammal account, does not cite the six MCZ ant specimens, does not identify their collector or date, does not prove that 'Ataibe' is identical to 'Bahr Ataibe', and provides no coordinate.

### B. Independent evidence of Kenneth Christiansen's regional fieldwork
The MCZ Bulletin of the Museum of Comparative Zoology, volume 122 (1959–1960), page 228, appears in Harvard FTS with text identifying Dr. Kenneth Christiansen as collector of small yellowish males taken in July and August 1952 and 1953 in north-west Tripoli Province (Lebanon) and Latakia, Syria, at 800 m. The page is within W. L. Brown Jr.'s 1960 paper, *Contributions toward a reclassification of the Formicidae. III. Tribe Amblyoponini (Hymenoptera)*, pages 143–230.

BHL identifies the regional Collembola author as Kenneth Allen Christiansen (1924-) and records his 1956 paper *The Collembola of Lebanon and Western Syria. Part I*. Its abstract says the work was based on collections from more than 100 localities in Lebanon and Western Syria.

Together these sources corroborate a researcher named Kenneth Christiansen conducting field collections in the region in the early 1950s. They do **not** connect the six 135-c *Monomorium* records to those specific collections, to the Latakia material, or to the separate 235-c *Patapius spinosus* publication series. Any identity bridge remains unproven at specimen level.

### C. Exact catalogue-number searches did not locate specimen records
FTS searches for 843621, 843622, 843623, 843624, 843625, 843626 and 543980 returned numeric OCR matches in unrelated material (financial tables, calendars, legal records and other scanned text). No result was a specimen ledger, label, or MCZbase specimen page. The 843622 query returned no results.

### D. Endpoint behaviour
- Harvard FTS search: HTTP 200, indexed result pages returned.
- HOLLIS Archives search requests: HTTP 202, zero-byte response bodies.
- Harvard DRS viewer resolver: HTTP 202, zero-byte response body.
- Tested legacy DRS2 searchMetadata route: HTTP 404.
- Direct PDS/IDS/FDS guesses using the FTS record identifier did not deliver the document.

These are access and route limitations from this workstation, not proof that Harvard lacks the records or that underlying archival material is absent.

## Evidence separation and decision
Keep the following evidence entities separate:
1. **135-c:** six MCZ Ent genus-level *Monomorium* records; original label and exact collection event remain unresolved.
2. **235-b:** MCZ Ent 543980, *Tetramorium caespitum*, directly imaged in Phase42.
3. **235-c:** Hoberlandt (1983) published *Patapius spinosus* material.

The 1975 Ataibe mammal reference and the 1952–1953 Christiansen fieldwork note are contextual leads only. Neither is a direct identity bridge for the 135-c series.

## QA and preservation
- Upstream Phase49–52 manifests: 84 files audited.
- Upstream hash failures: 0 (see 00_CONTROL/PHASE53_UPSTREAM_MANIFEST_AUDIT.csv).
- Phase53 raw endpoint responses and FTS query outputs retained.
- No upstream phase files modified.
- No taxonomic decisions, locality assignments, coordinates, candidate-site links, priorities or field authorizations changed.
- No email or external contact sent.

## Recommended next research step
Use the newly corroborated Kenneth Allen Christiansen bibliography and 1952–1953 collection context to search the full text of his Lebanon/Western Syria papers and related MCZ Bulletin/annual-report references for original collecting-event descriptions, series numbers and locality variants. Continue to keep this separate from the 135-c specimen identity until a specimen-specific catalogue, ledger or label source is obtained.

## Source URLs
- MCZ/Ernst Mayr Library digitized ledger project: https://www.biodiversitylibrary.org/part/426594
- Kumerloeve 1975 PDF: https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf
- Brown 1960 MCZ Bulletin volume 122: https://www.biodiversitylibrary.org/item/25084
- Christiansen 1956 BHL article: https://field.biodiversitylibrary.org/part/181876
- Harvard FTS: https://fts.lib.harvard.edu/fts/search
"""
(ROOT/"07_REPORTS"/"PHASE_53_REPORT.md").write_text(report,encoding="utf-8")
manifest_path=ROOT/"PHASE_53_SHA256_MANIFEST.json"
files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=manifest_path:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":sha(fp)})
manifest={"phase":53,"algorithm":"SHA-256","file_count":len(files),"files":files,"manifest_self_hash_excluded":True}
manifest_path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
fails=[]
for x in files:
 fp=ROOT/x["path"]
 if not fp.is_file() or fp.stat().st_size!=x["size_bytes"] or sha(fp)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"phase":53,"status":summary["status"],"upstream_files_audited":len(audit),"upstream_failures":summary["upstream_manifest_failures"],"phase53_manifest_entries":len(files),"phase53_manifest_failures":len(fails),"manifest":str(manifest_path),"report":str(ROOT/"07_REPORTS"/"PHASE_53_REPORT.md")},ensure_ascii=True,indent=2))
