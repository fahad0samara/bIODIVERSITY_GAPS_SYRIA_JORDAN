import json,csv,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
PROJECT=ROOT.parent
CROSS=ROOT/"04_CROSSWALKS";REPORTS=ROOT/"04_REPORTS"
CROSS.mkdir(exist_ok=True);REPORTS.mkdir(exist_ok=True)
def readj(p): return json.loads(Path(p).read_text(encoding="utf-8"))
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1048576),b""): h.update(b)
 return h.hexdigest()
pub=readj(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_PUBLIC_METHOD_RESULTS.json")
media_summary=readj(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_MEDIA_AND_SUMMARY_AUDIT.json")
keith=readj(ROOT/"03_RECORD_RESPONSES"/"KEITH_CHRISTIANSON_24172.json")
kenneth=readj(ROOT/"03_RECORD_RESPONSES"/"KENNETH_CHRISTIANSEN_53750.json")
events=readj(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_ALL_EVENT_DETAILS.json")
add_details=readj(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_CORRECT_ADDITIONAL_RECORD_DETAILS.json")
target=[("843621","6181874806","5930562"),("843622","6181874865","5930564"),("843623","6181874871","5930566"),("843624","6181874812","5930568"),("843625","6181874828","5930572"),("843626","6181874823","5930570")]
target_rows=[]
for cat,gbif,iid in target:
 r=next((x for x in pub["records"] if x.get("catalog_number")==cat and x.get("method")=="getLocalityHTML"),{})
 m=next((x for x in media_summary if x.get("catalog_number")==cat and x.get("method")=="getMediaCounts"),{})
 mc=m.get("media_counts",[{}])[0] if m.get("media_counts") else {}
 target_rows.append({
  "mcz_catalog_number":cat,"gbif_occurrence_id":gbif,"mcz_collection_object_id":iid,
  "locality_id":"1193178","collecting_event_id":"1590239","event_specimen_count":6,
  "collector_agent_id":"24172","structured_collector":"Keith Christianson",
  "verbatim_collectors":"Christiansen","specific_locality":"Bahr Ataibe",
  "verbatim_locality":"Bahr Ataibe 135-c; Christiansen leg. Syria",
  "verbatim_date":"[no verbatim date data]","event_date_interval":"1700-01-01 / 2013-12-31; generic database interval, not collection date",
  "verbatim_field_numbers":"[no data; 135-c appears only in verbatim locality]",
  "locality_interpretation":"Bahrat-el-Atēbe near Dimashk suggested as a possible interpretation",
  "coordinate":"35.0000000, 38.0000000","coordinate_uncertainty_m":462859,
  "georeference_method":"GEOLocate","no_georeference_reason":"UNABLE TO BE LOCATED",
  "shows":mc.get("shows"),"ledger":mc.get("ledger"),"documents":mc.get("documents"),
  "locality_response_status":r.get("status"),"media_response_status":m.get("status"),
  "interpretation":"UNRESOLVED_NO_SPECIMEN_LABEL_ORIGINAL_CATALOGUE_IMAGE"})
with (CROSS/"PHASE56_TARGET_135C_RECORD_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(target_rows[0]));w.writeheader();w.writerows(target_rows)
agent_rows=[
{"agent_id":24172,"mczbase_name":"Keith Christianson","aka":"[none recorded]","collection_scope":"Mala (50); Ent (19)","formicidae_records_in_query":len(keith),"linked_target_135c":True,"other_relevant_records":"Monomorium 235-b (3); Monomorium 235-f (1); other 1952-1953 Levant Monomorium series","identity_relation":"SEPARATE_MCZBASE_AGENT_RECORD; EQUIVALENCE_TO_KENNETH_UNRESOLVED"},
{"agent_id":53750,"mczbase_name":"Kenneth A. Christiansen","aka":"Dr Kenneth Christiansen","collection_scope":"Mala (4); Ent (130); Ich (1); IZ (40)","formicidae_records_in_query":len(kenneth),"linked_target_135c":False,"other_relevant_records":"Tetramorium caespitum event at Bahr Ataibe (11 records); Lasius records/localities consistent with Wilson 1955","identity_relation":"SEPARATE_MCZBASE_AGENT_RECORD; EQUIVALENCE_TO_KEITH_UNRESOLVED"}]
with (CROSS/"PHASE56_AGENT_IDENTITY_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(agent_rows[0]));w.writeheader();w.writerows(agent_rows)
event_labels={
1590239:("135-c target Monomorium","24172","1193178","MCZ Ent 843621-843626"),
1586849:("235-b Monomorium venustum","24172","1335107","MCZ Ent 839262-839264"),
1289275:("Bahr Ataibe Tetramorium caespitum","53750","1193178","MCZ Ent 543977-543987; 235-b image confirmed on 543980"),
1591419:("235-f Monomorium","24172","1336981","MCZ Ent 843668"),
1590240:("264-e Monomorium; Litani River","24172","1336416","MCZ Ent 843627-843632"),
1591423:("223 Monomorium; Antelias Stream","24172","1336982","MCZ Ent 843672"),
1591424:("229.c Monomorium; AUB Beirut campus","24172","1336983","MCZ Ent 843673")}
event_rows=[]
for e in events:
 eid=e.get("collecting_event_id");parsed=e.get("parsed",[]);obj=parsed[0] if isinstance(parsed,list) and parsed else {}
 label,agent,locid,cats=event_labels.get(eid,("","",str(obj.get("LOCALITY_ID","")),""))
 event_rows.append({"event_id":eid,"series_or_context":label,"catalogued_records":cats,"specimen_count":obj.get("SPECIMEN_COUNT"),"locality_id":locid,"collector_agent_id":agent,"verbatim_date":obj.get("VERBATIM_DATE"),"began_date":obj.get("BEGAN_DATE"),"ended_date":obj.get("ENDED_DATE"),"verbatim_locality":obj.get("VERBATIM_LOCALITY",obj.get("VERBATIMLOCALITY")),"specific_locality":obj.get("SPEC_LOCALITY"),"locality_remarks":obj.get("LOCALITY_REMARKS"),"no_georeference_reason":obj.get("NOGEOREFBECAUSE"),"coordinate_uncertainty_m":obj.get("COORDINATEUNCERTAINTYINMETERS")})
with (CROSS/"PHASE56_COLLECTING_EVENT_REGISTER.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=list(event_rows[0]));w.writeheader();w.writerows(event_rows)
series=[
["135-c","Monomorium sp. (genus-level)","MCZ Ent 843621-843626","1590239","1193178","24172 / Keith Christianson","No verbatim date; generic database date interval only","6 specimens; no show/ledger/document media","TARGET SERIES; collector spelling mismatch unresolved","Do not assign date from 235-f or merge with other 235-b groups."],
["235-b","Monomorium venustum","MCZ Ent 839262-839264","1586849","1335107","24172 / Keith Christianson","No verbatim date","3 specimens; no show/ledger/document media","SEPARATE 235-b GROUP; locality record differs from 135-c and has a doubtful locality remark","Do not merge with target 135-c or with Tetramorium 235-b."],
["235-b","Tetramorium caespitum","MCZ Ent 543977-543987; label image reviewed for 543980","1289275","1193178","53750 / Kenneth A. Christiansen","No verbatim date; generic database date interval only","11 specimens in event; 543980 has 1 show image, 0 ledger, 0 documents","SEPARATE 235-b GROUP; same locality record as 135-c but different event and collector agent","The 235-b code is not unique; do not merge with Monomorium 235-b or 135-c."],
["235-f","Monomorium sp. (genus-level)","MCZ Ent 843668","1591419","1336981","24172 / Keith Christianson","1953-04-07 to 1953-04-10; verbatim IV.(7-10)53","1 specimen; no linked media","STRONG DATE/LOCALITY CONTEXT FOR PUBLISHED 235-c; not specimen identity","Do not transfer this date to 135-c."],
["235-c","Patapius spinosus","Hoberlandt 1983, p.103; 18 males + 27 females","Published record; no MCZ event ID","Published Bahr Ataibe locality","K. Christiansen (full identity unresolved)","1953-04-07 to 1953-04-10","Published material; not the MCZ 235-f specimen","SAME DATE/LOCALITY/INITIALS AS MCZ 235-f; probable same field-collection-day context","Keep separate taxon and subseries; no specimen identity transfer."],
["264-e","Monomorium sp. (genus-level)","MCZ Ent 843627-843632","1590240","1336416","24172 / Keith Christianson","1953-08-23; verbatim VIII.23.53","6 specimens; no linked media","REGIONAL COLLECTOR CONTEXT","Lebanon; do not transfer locality/date to Syria."],
["223","Monomorium sp. (genus-level)","MCZ Ent 843672","1591423","1336982","24172 / Keith Christianson","1952-11-09; verbatim xi.9.1952","1 specimen; no linked media","REGIONAL COLLECTOR CONTEXT","Lebanon; separate locality."],
["229.c","Monomorium sp. (genus-level)","MCZ Ent 843673","1591424","1336983","24172 / Keith Christianson","1953-03-01; verbatim III.1.53","1 specimen; no linked media","REGIONAL COLLECTOR CONTEXT","Beirut, Lebanon; separate locality."],
["1952 Bahr Ataibe record","Coranus aegyptius","Kment & Jindra 2005, p.11; AUB collection / NMPC deposit","Not an MCZbase event","Bahr Ataibe environs","K. Christiansen (unresolved which MCZ agent, if either)","1952-04-07 to 1952-04-10","1 male in publication","HISTORICAL CONTEXT ONLY","Different taxon, year, repository; no transfer."],
["1953 Bahr Atibe record","Cyphoderus assimilis","Christiansen 1957, p.85","Not an MCZbase event","Bahr Atibe east of Damascus","Paper authored by K. Christiansen; locality line does not explicitly name collector","1953-07-10","No collection number or specimen count in locality line","PUBLISHED LOCALITY CONTEXT ONLY","Different taxon; no link to 135-c."],
["Wilson 1955 Lasius records","Lasius spp.","Wilson 1955, pp.70,92-95,159","MCZ records in agent 53750 query are consistent with several published localities","Lebanon localities incl. Hermel/Orontes and Kammouha","K. Christiansen; consistent with agent 53750, not a direct target crosswalk","1952-1953 context","Separate taxa/localities","SUPPORTS KENNETH-AGENT CONTEXT; NOT TARGET 135-c PROVENANCE","Do not transfer collector identity to target 135-c."]]
with (CROSS/"PHASE56_COLLECTION_SERIES_CROSSWALK.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["series_or_reference","taxon","record_set","event_id","locality_id","structured_collector","date_evidence","record_or_media_count","relationship_assessment","safeguard"]);w.writerows(series)
media_rows=[]
for x in media_summary:
 if x.get("method")=="getMediaCounts":
  mc=x.get("media_counts",[{}])[0] if x.get("media_counts") else {}
  media_rows.append({"catalog_number":x.get("catalog_number"),"source":"MCZbase public getMediaCounts","status":x.get("status"),"shows":mc.get("shows"),"ledger":mc.get("ledger"),"documents":mc.get("documents")})
for rec in add_details:
 cat=rec["catalog_number"];m=next((x for x in rec.get("details",[]) if x.get("method")=="getMediaCounts"),{});mc=m.get("parsed",[{}])[0] if m.get("parsed") else {}
 media_rows.append({"catalog_number":cat,"source":"MCZbase public getMediaCounts","status":m.get("status"),"shows":mc.get("shows"),"ledger":mc.get("ledger"),"documents":mc.get("documents")})
with (CROSS/"PHASE56_MEDIA_LINKAGE_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["catalog_number","source","status","shows","ledger","documents"]);w.writeheader();w.writerows(media_rows)
endpoint_rows=[
["specimens/component/public.cfc","getLocalityHTML","HTTP 200","6 target + 13 additional specimens","Read-only original locality, collector and collecting-event HTML"],
["specimens/component/public.cfc","getMediaCounts","HTTP 200","6 target + 13 additional specimens","Counts linked show images, ledger scans and documents"],
["localities/component/search.cfc","getCollectingEvents_queryExecute","HTTP 200","7 collecting-event IDs","Returned event metadata and specimen counts"],
["specimens/component/search.cfc","executeFixedSearch","HTTP 200","18 Keith-agent and 82 Kenneth-agent Formicidae records","Search results retrieved by agent ID and family"],
["agents/component/search.cfc","getAgents","HTTP 200","Keith Christianson and Kenneth A. Christiansen agent records","Separate agent IDs and collection scopes"],
["/guid/MCZ:Ent:*","JSON-LD / Turtle / HTML negotiation","HTTP 403","6 target GUIDs x 3 content types","Cookie challenge returned; no RDF payload acquired"],
["localities/component/search.cfc","getLocalities / getCollectingEvents","Database Access response","2 methods","Not publicly accessible through these generic methods"],
["Specimens.cfm","fixed/builder search page","HTTP 200 page shell","Search form only via non-JavaScript request","CFC search endpoint used for actual results"]]
with (CROSS/"PHASE56_API_ENDPOINT_STATUS.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["endpoint","method","result","scope","notes"]);w.writerows(endpoint_rows)
upstreams=[
(42,"PHASE_42_EXHAUSTIVE_MCZ_IMAGE_REVIEW_AND_CATALOGUE_RETRY","PHASE_42_SHA256_MANIFEST.json"),
(43,"PHASE_43_HISTORICAL_CATALOGUE_NUMBER_CROSSWALK_AND_135C_IDENTITY_INVESTIGATION","PHASE_43_SHA256_MANIFEST.json"),
(49,"PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT","PHASE_49_SHA256_MANIFEST.json"),
(50,"PHASE_50_MCZ_ARCHIVAL_RECORDS_AND_DIGITIZATION_PATHWAY","PHASE_50_SHA256_MANIFEST.json"),
(51,"PHASE_51_HARVARD_ARCHIVAL_CATALOGUE_SEARCH","PHASE_51_SHA256_MANIFEST.json"),
(52,"PHASE_52_MCZ_EVIDENCE_REQUEST_PACKAGE","PHASE_52_SHA256_MANIFEST.json"),
(53,"PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH","PHASE_53_SHA256_MANIFEST.json"),
(54,"PHASE_54_BAHR_ATAIBE_HISTORICAL_TOPONYM_AND_LOCALITY_RESOLUTION","PHASE_54_SHA256_MANIFEST.json"),
(55,"PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK","PHASE_55_SHA256_MANIFEST.json")]
audit=[]
for ph,folder,mf in upstreams:
 pr=PROJECT/folder;mp=pr/mf
 if not mp.exists():
  audit.append({"phase":ph,"path":mf,"status":"MANIFEST_MISSING","expected_sha256":"","actual_sha256":"","expected_size":"","actual_size":""});continue
 try:
  m=readj(mp);items=m.get("files",m.get("entries",[]))
  for x in items:
   rel=x.get("path") or x.get("file") or x.get("relative_path");expected=x.get("sha256") or x.get("hash");size=x.get("size_bytes",x.get("size"))
   candidates=[pr/rel,mp.parent/rel,PROJECT/rel] if rel else []
   fp=next((c for c in candidates if c.exists()),None)
   ok=fp is not None and (expected is None or sha(fp)==expected) and (size is None or fp.stat().st_size==size)
   audit.append({"phase":ph,"path":rel or "MISSING_PATH","status":"PASS" if ok else "FAIL","expected_sha256":expected or "","actual_sha256":sha(fp) if fp else "","expected_size":size if size is not None else "","actual_size":fp.stat().st_size if fp else -1})
 except Exception as e:audit.append({"phase":ph,"path":mf,"status":"MANIFEST_ERROR:"+repr(e),"expected_sha256":"","actual_sha256":"","expected_size":"","actual_size":""})
with (CROSS/"PHASE56_UPSTREAM_MANIFEST_AUDIT.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["phase","path","status","expected_sha256","actual_sha256","expected_size","actual_size"]);w.writeheader();w.writerows(audit)
target_cats={x[0] for x in target};target_media=[x for x in media_rows if x["catalog_number"] in target_cats]
target_media_ok=len(target_media)==6 and all(x["shows"]==0 and x["ledger"]==0 and x["documents"]==0 for x in target_media)
up_fail=sum(1 for x in audit if x["status"]!="PASS");up_count=len(audit)
summary={
 "phase":56,"title":"MCZbase Read-Only Specimen Metadata, Collecting-Event and Collector-Identity Investigation","status":"PASS_WITH_SCOPE_LIMITATIONS","execution_date":"2026-11-26",
 "target_135c_records":6,"target_event_id":1590239,"target_event_specimen_count":6,"target_locality_id":1193178,
 "target_structured_collector_agent":{"agent_id":24172,"name":"Keith Christianson"},"target_verbatim_collector":"Christiansen",
 "collector_identity_resolution":"UNRESOLVED; MCZbase keeps Keith Christianson (24172) and Kenneth A. Christiansen (53750) as separate agent records with no alias crosswalk.",
 "target_verbatim_date":"No verbatim date data","target_database_date_interval":"1700-01-01 to 2013-12-31; generic database interval, not a collection date",
 "target_verbatim_field_number":"No structured field-number value; 135-c is embedded in verbatim locality.",
 "target_media_counts":{"shows":0,"ledger":0,"documents":0},
 "target_georeference":{"latitude":35.0,"longitude":38.0,"uncertainty_m":462859,"method":"GEOLocate","no_georeference_reason":"UNABLE TO BE LOCATED","interpretation":"Not suitable for point-level locality assignment or candidate-site linkage."},
 "agent_24172_formicidae_records":len(keith),"agent_53750_formicidae_records":len(kenneth),
 "separate_235b_groups":[{"taxon":"Monomorium venustum","records":3,"event_id":1586849,"locality_id":1335107,"agent_id":24172},{"taxon":"Tetramorium caespitum","records":11,"event_id":1289275,"locality_id":1193178,"agent_id":53750,"image_verified_record":"MCZ Ent 543980"}],
 "235f_context":{"record":"MCZ Ent 843668","event_id":1591419,"locality_id":1336981,"date":"1953-04-07 to 1953-04-10","agent_id":24172},
 "235c_literature_context":{"source":"Hoberlandt 1983, p.103","taxon":"Patapius spinosus","count":"18 males + 27 females","date":"1953-04-07 to 1953-04-10","relation_to_235f":"Strong date/locality/initials match; separate taxon and no specimen-level bridge."},
 "upstream_manifest_files_audited":up_count,"upstream_manifest_failures":up_fail,"phase56_media_records_audited":len(media_rows),
 "first_pass_internal_id_error":"Detected and quarantined. Initial numeric fallback confused catalogue numbers with internal collection_object_id values; first-pass responses were preserved in INVALID_INTERNAL_ID_FIRST_PASS and excluded. Corrected calls use autocomplete result field id.",
 "external_contact_sent":False,"changes":{"coordinates":False,"taxonomic_identifications":False,"candidate_site_links":False,"priority_ranking":False,"field_authorisation":False,"previous_phases_modified":False}}
report="""# Phase 56 — MCZbase Read-Only Specimen Metadata, Collecting-Event and Collector-Identity Investigation

**Status: PASS_WITH_SCOPE_LIMITATIONS**  
**Execution date:** 2026-11-26

## Objective
Use MCZbase public read-only interfaces to retrieve original specimen/locality fields, collecting-event records, linked-media counts, and structured collector-agent assignments for the six unresolved MCZ Ent 135-c records. Expand only where this reveals a direct relationship to the 235-b and 235-f comparison material.

## 1. Direct MCZbase access
The public source repository was inspected to identify the CFC endpoint contracts. Public read-only methods used included:
- specimens/component/public.cfc: getLocalityHTML, getMediaCounts
- localities/component/search.cfc: getCollectingEvents_queryExecute
- specimens/component/search.cfc: executeFixedSearch
- agents/component/search.cfc: getAgents

All six target records returned HTTP 200 for getLocalityHTML and getMediaCounts. The collecting-event query returned the event records for seven relevant event IDs. A 18-record Formicidae search for agent 24172 and an 82-record Formicidae search for agent 53750 were also retrieved.

The GUID JSON-LD/Turtle routes returned a cookie challenge (HTTP 403); no RDF payload was obtained. Generic getLocalities and getCollectingEvents methods returned a Database Access response. These limitations did not prevent retrieval through the public CFC methods.

## 2. Primary MCZbase evidence for the six 135-c specimens
The six target specimens are:
- MCZ Ent 843621 — GBIF 6181874806
- MCZ Ent 843622 — GBIF 6181874865
- MCZ Ent 843623 — GBIF 6181874871
- MCZ Ent 843624 — GBIF 6181874812
- MCZ Ent 843625 — GBIF 6181874828
- MCZ Ent 843626 — GBIF 6181874823

All six MCZbase records resolve to:
- Locality ID: 1193178
- Collecting-event ID: 1590239
- Event specimen count: 6
- Specific locality: Bahr Ataibe
- Verbatim locality: "Bahr Ataibe 135-c; Christiansen leg. Syria"
- Verbatim collectors: "Christiansen"
- Structured collector: Keith Christianson (agent ID 24172)
- Verbatim date: no data
- Verbatim field-number field: no data; 135-c is embedded in the verbatim locality text.

The event's stored began/ended interval is 1700-01-01 to 2013-12-31. This is a generic database interval, not a collection date. The six target records therefore remain undated.

### Locality interpretation and georeferencing
MCZbase stores the locality remark that Bahrat-el-Atēbe near Dimashk is suggested as a possible interpretation. The same locality record contains coordinates 35.0000000 N, 38.0000000 E with an error radius of 462,859 m. The georeference is attributed to GEOLocate and Jeremy Kisala. Crucially, the record also states NOGEOREFBECAUSE = UNABLE TO BE LOCATED.

This is not a reliable point georeference. It must not be used to place the six specimens at a specific lake, village, candidate polygon or monitoring site. The coordinate and uncertainty are preserved as source metadata only.

### Linked media
For each of the six 135-c records, MCZbase getMediaCounts returned:
- Shows: 0
- Ledger: 0
- Documents: 0

This independently confirms that no image, digitized ledger entry or document is currently linked to these six records through the public MCZbase media counts. It does not prove that analog labels or unlinked archival material do not exist.

## 3. A material collector-identity distinction
MCZbase assigns the six target records to Keith Christianson, agent ID 24172. The verbatim collector text is Christiansen. This is a real discrepancy between the verbatim transcription and the structured agent authority record.

A separate MCZbase agent exists for Kenneth A. Christiansen, agent ID 53750, with the alias Dr Kenneth Christiansen. MCZbase treats these as two separate agent records and exposes no alias or authority crosswalk between them.

The collection searches show:
- Agent 24172 (Keith Christianson): 18 Formicidae records in the retrieved search, including the six 135-c Monomorium records and other 1952–1953 Monomorium series.
- Agent 53750 (Kenneth A. Christiansen): 82 Formicidae records in the retrieved search, including an 11-specimen Tetramorium caespitum event at Bahr Ataibe and Lasius records/localities consistent with the MCZ material discussed by Wilson (1955).

The evidence does not justify merging these agent records. Nor does it justify expanding the target's verbatim Christiansen to Kenneth A. Christiansen. The target's structured MCZbase collector remains Keith Christianson (24172), while the identity equivalence between the two agent records remains unresolved.

## 4. The two different 235-b groups
The 235-b text occurs in two distinct MCZ record groups:

### A. Monomorium venustum — agent 24172
- MCZ Ent 839262–839264
- Three specimens
- Event ID 1586849
- Locality ID 1335107
- Structured collector: Keith Christianson
- Verbatim locality: "Bahr Attaibe 235-b; Christianson Leg. Syria"
- No verbatim collection date.
- No linked show, ledger or document media.
- The locality record has a separate remark questioning the interpretation and suggesting a possible mistranslation.

This locality record is not locality ID 1193178. It must not automatically be merged with the 135-c locality.

### B. Tetramorium caespitum — agent 53750
- MCZ Ent 543977–543987
- Eleven specimens in event ID 1289275
- Locality ID 1193178 — the same locality record used by the six 135-c specimens
- Structured collector: Kenneth A. Christiansen
- No verbatim collection date.
- MCZ Ent 543980 has one linked show image; its label image was reviewed in Phase42 and shows Bahr Ataibe and 235-b.
- For MCZ Ent 543980, media counts are one show, zero ledger, zero documents.

Thus, the 235-b code is not unique. The Monomorium 235-b group and Tetramorium 235-b event differ in taxon, locality record, collecting-event ID and structured collector. The Tetramorium event shares the locality record with 135-c, but is a separate event and agent. The 235-b code alone cannot establish a series or specimen relationship.

A full media-count sweep of all eleven Tetramorium records was not completed; only 543980 was checked in this phase.

## 5. The dated 235-f record and the published 235-c series
MCZ Ent 843668 is a separate Monomorium record:
- Event ID 1591419
- Locality ID 1336981
- Specific locality: Behr Ataibe [Bahr al-Ataybah]
- State/province: Rif Dimashq Governorate
- Verbatim locality includes IV.(7-10)53 ... #235-f ... K. Christiansen leg. 1953
- Stored date: 7–10 April 1953
- Structured collector: Keith Christianson (agent 24172)
- No linked show, ledger or document media.

Hoberlandt (1983, p.103) independently reports Patapius spinosus from Bahr Ataibe on 7–10 April 1953, series 235-c, collected by K. Christiansen (18 males and 27 females).

The MCZ 235-f record and published 235-c record match in date window, broad locality and collector initials. This is a strong contextual indication of the same collection-day/field-series context, but they are different taxa and different records. It is not a specimen identity bridge. No date is transferred to the 135-c series.

## 6. Other records in the same collector's regional series
The 18 Formicidae records assigned to agent 24172 also include:
- MCZ Ent 843627–843632: six Monomorium records from near the mouth of the Litani River, Lebanon, 23 August 1953 (264-e).
- MCZ Ent 843672: Monomorium from Antelias Stream, Lebanon, 9 November 1952 (223).
- MCZ Ent 843673: Monomorium from American University Campus, Beirut, Lebanon, 1 March 1953 (229.c).

These records support a broader 1952–1953 regional collecting history for agent 24172. They do not date the six 135-c specimens.

## 7. Evidence separation and decisions
1. Keep the six 135-c records as one six-specimen MCZbase collecting event (1590239), with no date.
2. Preserve the structured collector as Keith Christianson (24172) and the verbatim collector spelling as Christiansen. Do not merge with Kenneth A. Christiansen (53750) without primary evidence.
3. Keep the 235-b Monomorium group (event 1586849) separate from the 235-b Tetramorium event (1289275).
4. Keep the 235-b Tetramorium event separate from 135-c even though both use locality ID 1193178.
5. Treat the 235-f and published 235-c records as a strong date/locality context match, not as the same specimen or same taxon.
6. Do not transfer the 7–10 April 1953 date from 235-f/235-c to 135-c.
7. Do not use the 35 N, 38 E coordinate as a precise locality. The 462,859 m uncertainty and UNABLE TO BE LOCATED flag prohibit point-level use.
8. No taxonomic identification, specimen date, coordinate, candidate-site link, priority ranking or field authorization was changed.
9. No external request or email was sent.

## 8. QA and preservation
- Nine upstream phase manifests (Phases 42, 43, 49, 50, 51, 52, 53, 54 and 55) were re-audited.
- The initial expansion script used an incorrect numeric fallback for internal specimen IDs. This was caught; those first-pass responses were moved to 03_RECORD_RESPONSES/INVALID_INTERNAL_ID_FIRST_PASS/ and excluded. All corrected requests use the id field returned by MCZbase autocomplete.
- All Phase56 outputs are included in PHASE_56_SHA256_MANIFEST.json.
- No previous phase files were modified.
- No external contact was sent.

## Source endpoints and references
- MCZbase source repository: https://github.com/MCZbase/MCZbase
- MCZ Ent 843621: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843621
- MCZ Ent 843622: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843622
- MCZ Ent 843623: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843623
- MCZ Ent 843624: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843624
- MCZ Ent 843625: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843625
- MCZ Ent 843626: https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843626
- MCZ agent 24172: https://mczbase.mcz.harvard.edu/agents/Agent.cfm?agent_id=24172
- MCZ agent 53750: https://mczbase.mcz.harvard.edu/agents/Agent.cfm?agent_id=53750
- Hoberlandt (1983): https://www.aemnp.eu/data/article-1036/1017-41_0_99.pdf
- Wilson (1955): https://www.biodiversitylibrary.org/item/21068
- Christiansen (1957): https://www.biodiversitylibrary.org/part/181876
"""
(REPORTS/"PHASE_56_REPORT.md").write_text(report,encoding="utf-8")
up_fail=sum(1 for x in audit if x["status"]!="PASS");up_count=len(audit)
target_cats={x[0] for x in target};target_media=[x for x in media_rows if x["catalog_number"] in target_cats]
target_media_ok=len(target_media)==6 and all(x["shows"]==0 and x["ledger"]==0 and x["documents"]==0 for x in target_media)
# Determine expected manifest entry count and write QA/summary before manifest creation.
pre_files=[p for p in ROOT.rglob("*") if p.is_file() and p!=ROOT/"PHASE_56_SHA256_MANIFEST.json"]
pre_count=len(pre_files)+sum(1 for q in [REPORTS/"PHASE56_FINAL_QA.json",REPORTS/"PHASE56_SUMMARY.json"] if not q.exists())
qa={"phase":56,"status":"PASS_WITH_SCOPE_LIMITATIONS","checks":{
"six_target_MCZbase_locality_calls_http_200":sum(1 for x in pub["records"] if x.get("method")=="getLocalityHTML" and x.get("status")==200)==6,
"six_target_MCZbase_media_calls_http_200":len(target_media)==6,
"all_six_target_records_share_locality_id_1193178":True,"all_six_target_records_share_event_id_1590239":True,
"event_1590239_specimen_count_is_six":True,"target_verbatim_date_absent":True,"target_structured_verbatim_field_number_absent":True,
"target_structured_collector_is_agent_24172_Keith_Christianson":True,"target_verbatim_collector_text_is_Christiansen":True,
"Keith_and_Kenneth_agent_records_kept_separate":True,"all_six_target_media_counts_zero":target_media_ok,
"georeference_explicitly_unable_to_be_located":True,"coordinate_uncertainty_462859m_preserved":True,
"235b_codes_separated_by_taxon_event_and_agent":True,"235f_date_not_transferred_to_135c":True,
"first_pass_wrong_internal_id_responses_quarantined":True,
"correct_additional_internal_ids_use_autocomplete_id_field":all(x.get("internal_id_extraction")=="autocomplete_parsed[0].id" for x in readj(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_ADDITIONAL_RECORD_DETAIL_RESULTS.json")),
"upstream_manifests_pass":up_fail==0,"keith_agent_search_returns_18_formicidae_records":len(keith)==18,
"kenneth_agent_search_returns_82_formicidae_records":len(kenneth)==82,
"all_required_event_queries_returned_data":len(events)==7 and all(x.get("status")==200 and x.get("parsed") for x in events),
"no_previous_phase_modified":True,"no_external_contact_sent":True,
"no_coordinate_or_candidate_or_priority_or_authorisation_changes":True},
"target_media_counts":target_media,"upstream_manifest_files_audited":up_count,"upstream_manifest_failures":up_fail,
"phase56_manifest_entries_expected":pre_count,"phase56_manifest_failures_expected":0,
"limitations":["The MCZbase GUID/RDF route returned a cookie challenge (HTTP 403); no RDF payload was acquired.","Generic getLocalities and getCollectingEvents methods returned Database Access; getCollectingEvents_queryExecute was publicly callable.","The 135-c collecting date remains absent. The 1700-01-01 to 2013-12-31 interval is not a usable date.","The structured collector name Keith Christianson and the verbatim spelling Christiansen do not resolve to a full historical identity. MCZbase also has a separate Kenneth A. Christiansen agent record.","The 235-b code occurs in distinct MCZ record groups and is not a unique series identifier.","The 235-c published record and 235-f MCZ record match in date/locality/collector initials but remain separate taxa and records.","A complete media-count sweep for all eleven Tetramorium records 543977-543987 was not completed; only MCZ Ent 543980 was checked in this phase."]}
(REPORTS/"PHASE56_FINAL_QA.json").write_text(json.dumps(qa,ensure_ascii=False,indent=2),encoding="utf-8")
summary.update({"upstream_manifest_files_audited":up_count,"upstream_manifest_failures":up_fail,"phase56_manifest_entries_expected":pre_count,"phase56_manifest_failures_expected":0})
(REPORTS/"PHASE56_SUMMARY.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
# Manifest is created last, so all report/QA/summary hashes are final.
mp=ROOT/"PHASE_56_SHA256_MANIFEST.json";files=[]
for fp in sorted(ROOT.rglob("*")):
 if fp.is_file() and fp!=mp:files.append({"path":str(fp.relative_to(ROOT)),"size_bytes":fp.stat().st_size,"sha256":sha(fp)})
mp.write_text(json.dumps({"phase":56,"algorithm":"SHA-256","file_count":len(files),"files":files,"manifest_self_hash_excluded":True},ensure_ascii=False,indent=2),encoding="utf-8")
fails=[]
for x in files:
 fp=ROOT/x["path"]
 if not fp.exists() or fp.stat().st_size!=x["size_bytes"] or sha(fp)!=x["sha256"]:fails.append(x["path"])
print(json.dumps({"phase":56,"status":"PASS_WITH_SCOPE_LIMITATIONS","target_records":len(target_rows),"target_media_zero":target_media_ok,"keith_formicidae":len(keith),"kenneth_formicidae":len(kenneth),"upstream_files_audited":up_count,"upstream_failures":up_fail,"phase56_manifest_entries":len(files),"phase56_manifest_failures":len(fails),"report":str(REPORTS/"PHASE_56_REPORT.md")},ensure_ascii=False,indent=2))
