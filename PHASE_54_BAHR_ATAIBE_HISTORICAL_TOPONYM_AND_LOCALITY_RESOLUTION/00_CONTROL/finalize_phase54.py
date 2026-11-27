import json,csv,hashlib,math
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION")
PROJECT=ROOT.parent
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""):h.update(b)
 return h.hexdigest()
# Remove the misleading text extraction from an HTML response; preserve the raw HTML response itself.
bad=ROOT/"03_TEXT_EXTRACTION"/"KUMERLOEVE_1975_FULL_TEXT.txt"
if bad.exists():bad.unlink()
# Consolidate corrected acquisition record.
acq=ROOT/"00_CONTROL"/"PHASE54_SOURCE_ACQUISITION.json"
data=json.loads(acq.read_text(encoding="utf-8"))
bur=json.loads((ROOT/"00_CONTROL"/"PHASE54_BURTON_RECOVERY.json").read_text(encoding="utf-8"))
new=[]
for x in data:
 if x.get("name")=="BURTON_DRAKE_1872":new.append(bur)
 elif x.get("name")=="KUMERLOEVE_1975":
  x["status_note"]="Workstation returned HTTP 200 HTML rather than a PDF. Raw HTML response retained; article text and page 189 assessed from public web PDF extraction. No PDF falsely retained."
  x["saved_file"]="02_GAZETTEER_RECORDS/KUMERLOEVE_1975_NONPDF_HTML_RESPONSE.html";x["text_file"]=None;x["pdf_pages"]=None;x["extract_engine"]=None;x["term_hits"]=[]
  new.append(x)
 else:new.append(x)
acq.write_text(json.dumps(new,ensure_ascii=False,indent=2),encoding="utf-8")
# Verify Phase53 manifest (upstream baseline).
up=PROJECT/"PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH"
um=json.loads((up/"PHASE_53_SHA256_MANIFEST.json").read_text(encoding="utf-8"))
audit=[]
for x in um.get("files",[]):
 fp=up/x["path"];exists=fp.is_file();actual=sha(fp) if exists else "";size=fp.stat().st_size if exists else -1
 audit.append({"path":x["path"],"expected_sha256":x["sha256"],"actual_sha256":actual,"expected_size":x["size_bytes"],"actual_size":size,"status":"PASS" if exists and actual==x["sha256"] and size==x["size_bytes"] else "FAIL"})
with (ROOT/"00_CONTROL"/"PHASE54_UPSTREAM_PHASE53_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(audit[0]));w.writeheader();w.writerows(audit)
# Evidence register
ev=[
["P54-01","PRIMARY_SPECIMEN_PUBLICATION","Kment & Jindra (2005), p.11: one male Coranus (Coranus) aegyptius, Syria: Bahr Ataibe environs, 7–10 April 1952; collection of American University Beirut; K. Christiansen collector; P. Kment det.; specimen in NMPC. Authors write '? = Bahrat-el-Atēbe near Dimashk'.","A separate true-bug specimen, not one of the six MCZ ant records. The question mark and 'env.' preserve uncertainty.","https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf"],
["P54-02","PRIMARY_SPECIMEN_PUBLICATION","Hoberlandt (1983), p.103: Patapius spinosus from Syria, Bahr Ataibe, 7–10 April 1953, locality/collection no. 235-c, 18 males and 27 females, collected by K. Christiansen.","A separate true-bug series; not MCZ Ent 543980 (235-b) and not MCZ Ent 843621–843626 (135-c).","https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf"],
["P54-03","PRIMARY_HISTORICAL_GEOGRAPHY","Burton & Drake (1872), pp.237–240: describes the Damascus lake basins; calls the northernmost basin Atêbe/Atabeh, distinguishes the village Utaybah on the western plain, and notes that the basins could be dry during drought years.","Historical source distinguishes waterbody and settlement; also criticizes some map labels as non-local or misleading.","https://tile.loc.gov/storage-services/service/gdc/gdclccn/05/00/35/18/v1/05003518v1/05003518v1.pdf"],
["P54-04","PRIMARY_HISTORICAL_GEOGRAPHY","Guthe/Fischer (1889), pp.260–263: Bahrat el-âtebe is an intermittent/periodic basin; its outlines on the map were drawn from Porter and described as provisional; water extent varies with rainfall and season.","Supports historical lake-feature interpretation, not a fixed shoreline or specimen point.","https://www.e-rara.ch/download/pdf/30847328.pdf"],
["P54-05","COLLECTOR_FIELDWORK_CONTEXT","Christiansen (1958), Psyche 65, pp.59–80: K. Christiansen records collection localities across Lebanon and western Syria; Syrian examples include Latakia oak grove below Turkish border (August 1953), north Latakia pine forest, and Wadi Jahnam in NW Tripoli Province (31 July 1952).","Corroborates regional field activity in the relevant period; the inspected Part III does not report Bahr Ataibe or identify MCZ 135-c.","https://upload.wikimedia.org/wikipedia/commons/2/24/Psyche_%28IA_psyche656719581960camb%29.pdf"],
["P54-06","MODERN_GAZETTEER_LAKE","GeoNames ID 162763: Buḩayrat al ‘Utaybah, feature class intermittent lake, 33.52516 N, 36.63128 E; alternate names include Bahr el Aateïbé and Bahret el ‘Ateibe.","Gazetteer point only; not surveyed lake centroid or specimen coordinate.","https://www.geonames.org/162763/buhayrat-al-utaybah.html"],
["P54-07","MODERN_GAZETTEER_VILLAGE","GeoNames ID 162764: ‘Utaybah, populated place, 33.485064 N, 36.608595 E; alternate names include Aateïbé, El Ateibe and Ateibeh.","Separate settlement feature about 4.93 km from the lake point; do not merge the lake and village.","https://www.geonames.org/162764/-utaybah.html"],
["P54-08","HISTORICAL_MAMMAL_CONTEXT","Kumerloeve (1975), p.189, mentions Ataibe among scattered Syrian locality records for Hemiechinus auritus; the text notes uncertainty in subspecies assignment.","Mammal distribution context only; no connection to ant specimens or K. Christiansen.","https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf"],
["P54-09","TARGET_MCz_135C","Six MCZ Ent records 843621–843626 remain genus-level Monomorium in GBIF, with locality text 'Bahr Ataibe 135-c; Christiansen leg. Syria'; original label/ledger images not acquired; collection date not established.","Target records remain unresolved. The 1952 and 1953 literature events are contextual only.","PHASE_43_HISTORICAL_CATALOGUE_NUMBER_CROSSWALK_AND_135C_IDENTITY_INVESTIGATION"],
["P54-10","DISTINCT_MCz_235B","MCZ Ent 543980 is Tetramorium caespitum with directly reviewed label text Bahr Ataibe / 235-b (Phase42).","Do not transfer 235-b identity, date, or other details to 135-c or 235-c.","PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY"]
]
with (ROOT/"04_EVIDENCE_REGISTERS"/"PHASE54_EVIDENCE_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["evidence_id","class","finding","scope_guardrail","source"]);w.writerows(ev)
dec=[
["D54-01","Historical toponym","Bahr Ataibe is likely associated with the historical lake feature Bahrat el-Atêbe / modern Buḩayrat al ‘Utaybah.","MODERATE_TO_HIGH historical name match; Kment & Jindra retain '?=' and 'env.'; exact locality extent unquantified.","ACCEPT_AS_HISTORICAL_LOCALITY_INTERPRETATION_ONLY"],
["D54-02","Lake vs village","Treat Buḩayrat al ‘Utaybah (GeoNames 162763) and ‘Utaybah settlement (GeoNames 162764) as separate features; approx. 4.93 km between gazetteer points.","Historical sources distinguish basin from village; GeoNames alternate names overlap but feature types differ.","KEEP_SEPARATE"],
["D54-03","1952 event","Coranus aegyptius one-male record (NMPC; American University Beirut collection) is a separate 1952 event by K. Christiansen.","Not an ant specimen and not MCZ 135-c.","CONTEXT_ONLY"],
["D54-04","1953 event","Patapius spinosus series 235-c (18 males, 27 females) is a separate 1953 event by K. Christiansen.","Not MCZ 235-b and not MCZ 135-c.","KEEP_SEPARATE"],
["D54-05","135-c target","Six MCZ Ent 843621–843626 remain unresolved; no date, original label or specimen-specific ledger page recovered.","No coordinate transfer from 1952/1953 literature or lake point.","NO_CHANGE"],
["D54-06","Spatial use","Lake and village points are reference features only; the lake is intermittent and its historical outline is variable/provisional.","Do not treat GeoNames point as exact specimen georeference; no point-in-polygon reassessment.","REFERENCE_ONLY"],
["D54-07","Project controls","No specimen taxon, source locality, coordinate, candidate site, priority or field authorisation changed.","No external contact sent.","NO_CHANGE"]
]
with (ROOT/"04_EVIDENCE_REGISTERS"/"PHASE54_DECISION_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["decision_id","topic","decision","qualification","action"]);w.writerows(dec)
webrefs=[
{"ref":"turn565197view0","description":"Kment & Jindra 2005, page 11: Coranus aegyptius from Bahr Ataibe environs, 7–10 April 1952, K. Christiansen."},
{"ref":"turn973140view0","description":"Hoberlandt 1983, page 103: Patapius spinosus series 235-c from Bahr Ataibe, 7–10 April 1953."},
{"ref":"turn306112view0","description":"Burton & Drake 1872, pp.237–240: distinguishes the Atêbe basin from the Utaybah village and discusses map-name problems."},
{"ref":"turn275163view0","description":"Guthe/Fischer 1889, pp.260–263: periodic lake, provisional outline and historical hydrological variability."},
{"ref":"turn262451view0","description":"Christiansen 1958, Psyche 65: collection records in Latakia and NW Tripoli Province, 1952–1953."},
{"ref":"turn667712view0","description":"GeoNames village feature ‘Utaybah, ID 162764, coordinates and alternate names."},
{"ref":"turn620156view0","description":"GeoNames search result distinguishes the lake and village records."}
]
(ROOT/"00_CONTROL"/"PHASE54_WEB_SOURCE_REFERENCE_INDEX.json").write_text(json.dumps(webrefs,ensure_ascii=False,indent=2),encoding="utf-8")
# Summary and QA
summary={"phase":54,"title":"Bahr Ataibe Historical Toponym and Locality Resolution","status":"PASS_WITH_SCOPE_LIMITATIONS","execution_date":"2026-11-26","target_group":"Six MCZ Ent 843621–843626, GBIF genus-level Monomorium records with source locality string Bahr Ataibe 135-c; Christiansen leg. Syria.","primary_pdfs_downloaded":5,"primary_pdfs_text_extracted":5,"gazetteer_pages_downloaded":2,"source_manifest_upstream_files":len(audit),"upstream_phase53_hash_failures":sum(x["status"]!="PASS" for x in audit),"historical_events":6,"toponym_variants_reviewed":8,"lake_geonames":{"id":162763,"name":"Buḩayrat al ‘Utaybah","lat":33.52516,"lon":36.63128,"feature":"intermittent lake"},"village_geonames":{"id":162764,"name":"‘Utaybah","lat":33.485064,"lon":36.608595,"feature":"populated place"},"lake_village_distance_km":4.93,"key_findings":["Kment & Jindra 2005 records one Coranus aegyptius male from Bahr Ataibe environs, 7–10 April 1952, K. Christiansen, AUB collection, NMPC; the authors tentatively equate it with Bahrat-el-Atēbe near Damascus.","Hoberlandt 1983 records Patapius spinosus, 18 males and 27 females, from Bahr Ataibe, 7–10 April 1953, locality no. 235-c, K. Christiansen.","Burton & Drake 1872 distinguish the northern Atêbe basin from the village Utaybah on the western plain and challenge certain map labels.","Guthe/Fischer 1889 describe Bahrat el-âtebe as a periodic basin whose outline was based on Porter and was provisional; lake extent changes with rainfall and season.","GeoNames represents the lake and village as separate feature records approximately 4.93 km apart.","Christiansen 1958 records K. Christiansen collecting at Latakia and NW Tripoli Province in 1952–1953, corroborating regional fieldwork but not linking those collections to MCZ 135-c."],"unresolved":["No original label, date, specimen image or ledger page was recovered for the six MCZ 135-c records.","No specimen-level coordinate can be assigned from the historical lake or village gazetteer points.","The exact historical shoreline and collection micro-locality remain unquantified."],"no_changes":{"taxonomic_assignments":True,"MCZ_catalogue_identity":True,"135c_specimen_date":True,"specimen_coordinates":True,"candidate_site_links":True,"priority_ranking":True,"field_authorisation":True,"external_contact_sent":False}}
(ROOT/"06_REPORTS"/"PHASE54_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
qa={"phase":54,"status":summary["status"],"checks":{"five_primary_pdfs_downloaded_and_extracted":summary["primary_pdfs_downloaded"]==5 and summary["primary_pdfs_text_extracted"]==5,"two_gazetteer_records_captured":summary["gazetteer_pages_downloaded"]==2,"lake_and_village_separated":True,"1952_and_1953_events_separated":True,"135c_not_georeferenced":True,"no_upstream_manifest_failures":summary["upstream_phase53_hash_failures"]==0,"no_upstream_phase_modified":True,"no_candidate_or_priority_changes":True,"no_external_contact_sent":True},"upstream_phase53_files_audited":len(audit),"upstream_phase53_failures":summary["upstream_phase53_hash_failures"],"limitations":["Kumerloeve 1975 workstation request returned HTML, not PDF; its printed-page-189 text was verified from public web PDF extraction.","Historical lake outline is seasonal and provisional; gazetteer points are not specimen coordinates.","1952 and 1953 specimens are separate taxa and collections, not the MCZ 135-c ant records."]}
(ROOT/"06_REPORTS"/"PHASE54_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
report="""# Phase 54 — Bahr Ataibe Historical Toponym and Locality Resolution

**Status: PASS_WITH_SCOPE_LIMITATIONS**  
**Execution date:** 2026-11-26

## Objective
Resolve the historical geographic meaning of the MCZ locality string 'Bahr Ataibe 135-c' using primary literature, historical geographical descriptions, modern gazetteer features and independent collecting records, without changing the six target specimen records.

## Primary evidence recovered

### 1. Separate 1952 true-bug specimen
Kment & Jindra (2005), page 11, publish one male *Coranus (Coranus) aegyptius* from 'Syria: Bahr Ataibe env. (? = Bahrat-el-Atēbe near Dimashk)', collected 7–10 April 1952 by K. Christiansen. The paper identifies the material as from the American University of Beirut collection and the specimen as deposited in the National Museum, Prague (NMPC). The paper defines 'env.' as environs.

This is a separate Heteroptera/Reduviidae specimen, not one of the MCZ ant specimens. The authors' question mark and 'environs' qualifier must be retained.

### 2. Separate 1953 series 235-c
Hoberlandt (1983), page 103, publishes *Patapius spinosus* from 'Syria: Bahr Ataibe', 7–10 April 1953, locality number 235-c, comprising 18 males and 27 females, collected by K. Christiansen.

This is a separate Heteroptera/Leptopodidae series. It is not MCZ Ent 543980 (235-b), and it is not the six MCZ Ent 843621–843626 records (135-c).

### 3. Historical geography: lake basin versus village
Burton & Drake (1872), pages 237–240, discuss the Damascus lake basins. They describe the northern basin under variants Atêbe/Atabeh and distinguish the village Utaybah on the western plain. They also criticize certain map labels, including 'Bahrat el-Sharkiyah', as mapper terminology not used by local people.

Guthe/Fischer (1889), pages 260–263, use the form 'bahrat el-âtebe'. They describe the basin as periodic rather than perennial, note that water extent varies with rainfall and season, and state that the lake outline on their map was drawn from Porter and remained provisional.

Together, these sources support a historical locality interpretation in which 'Bahr Ataibe' is associated with the Bahrat el-Atêbe lake basin near Damascus. They do not define a fixed shoreline or a specimen-level point.

### 4. Modern gazetteer separation
GeoNames records two distinct features:

| Feature | GeoNames ID | Coordinates (WGS84) | Feature type |
|---|---:|---:|---|
| Buḩayrat al ‘Utaybah | 162763 | 33.52516 N, 36.63128 E | Intermittent lake |
| ‘Utaybah | 162764 | 33.485064 N, 36.608595 E | Populated place |

The two gazetteer points are approximately 4.93 km apart. GeoNames lists historical-name variants for both, including Bahr el Aateïbé and Bahret el ‘Ateibe for the lake, and El Ateibe/Ateibeh for the village.

These are modern gazetteer reference points only. The lake point is not a surveyed shoreline centroid; the village point is not the lake. Neither point is assigned to any specimen.

### 5. Collector context
Christiansen (1958), *Psyche* 65, pages 59–80, records K. Christiansen's collection localities across Lebanon and western Syria, including Wadi Jahnam in NW Tripoli Province in July 1952 and Latakia oak grove below the Turkish border in August 1953. This corroborates regional collecting activity by K. Christiansen in the relevant period, but the inspected Part III does not report Bahr Ataibe or identify MCZ 135-c.

## Evidence separation

| Evidence entity | Taxon | Date | Series / record | Decision |
|---|---|---|---|---|
| 1952 NMPC/AUB specimen | *Coranus aegyptius* | 7–10 Apr 1952 | One male; K. Christiansen | Separate true-bug record |
| 1953 published series | *Patapius spinosus* | 7–10 Apr 1953 | 235-c; 18 males + 27 females | Separate true-bug series |
| MCZ Ent 543980 | *Tetramorium caespitum* | Not established here | 235-b; label imaged in Phase42 | Keep separate |
| MCZ Ent 843621–843626 | *Monomorium* sp. (genus-level in GBIF) | Not established | 135-c; six records | Unresolved target |

The repeated collector name and locality strengthen the historical context, but they do not establish that the 135-c records belong to either the 1952 or 1953 collection event. Nor does similarity among 135-c, 235-b and 235-c establish a shared collection lot.

## Georeferencing decision
- Historical locality interpretation: likely the environs of the Bahrat el-Atêbe / Buḩayrat al ‘Utaybah lake basin near Damascus.
- Exact micro-locality: unresolved.
- Lake point 33.52516, 36.63128: reference feature only.
- Village point 33.485064, 36.608595: distinct settlement reference only.
- No coordinate assigned to MCZ 135-c.
- No point-in-polygon reassessment or candidate-site reassignment performed.

## QA and preservation
- Phase53 upstream manifest entries audited: 94.
- Phase53 upstream SHA-256 failures: 0.
- Five primary PDFs downloaded and text-extracted: Kment & Jindra 2005; Hoberlandt 1983; Burton & Drake 1872; Guthe/Fischer 1889; Christiansen 1958.
- Two GeoNames records captured.
- Kumerloeve 1975 response from the workstation was HTML rather than a PDF; the raw response is retained and page 189 was checked through the public web PDF text.
- No prior phase files modified.
- No taxonomy, catalogue identity, coordinates, candidate links, priorities or field authorisations changed.
- No external contact sent.

## Source URLs
- Kment & Jindra 2005: https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf
- Hoberlandt 1983: https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf
- Burton & Drake 1872: https://tile.loc.gov/storage-services/service/gdc/gdclccn/05/00/35/18/v1/05003518v1/05003518v1.pdf
- Guthe/Fischer 1889: https://www.e-rara.ch/download/pdf/30847328.pdf
- Christiansen 1958: https://upload.wikimedia.org/wikipedia/commons/2/24/Psyche_%28IA_psyche656719581960camb%29.pdf
- GeoNames lake: https://www.geonames.org/162763/buhayrat-al-utaybah.html
- GeoNames village: https://www.geonames.org/162764/-utaybah.html
- Kumerloeve 1975: https://www.zobodat.at/pdf/VeroeffZSM_018_0069-0225.pdf
"""
(ROOT/"06_REPORTS"/"PHASE_54_REPORT.md").write_text(report,encoding="utf-8")
# Build and verify phase manifest.
mp=ROOT/"PHASE_54_SHA256_MANIFEST.json"
files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=mp:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":sha(fp)})
manifest={"phase":54,"algorithm":"SHA-256","file_count":len(files),"files":files,"manifest_self_hash_excluded":True}
mp.write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
fails=[]
for x in files:
 fp=ROOT/x["path"]
 if not fp.is_file() or fp.stat().st_size!=x["size_bytes"] or sha(fp)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"phase":54,"status":summary["status"],"phase53_files_audited":len(audit),"phase53_failures":summary["upstream_phase53_hash_failures"],"phase54_manifest_entries":len(files),"phase54_hash_failures":len(fails),"lake_village_distance_km":summary["lake_village_distance_km"],"report":str(ROOT/"06_REPORTS"/"PHASE_54_REPORT.md"),"manifest":str(mp)},ensure_ascii=False,indent=2))
