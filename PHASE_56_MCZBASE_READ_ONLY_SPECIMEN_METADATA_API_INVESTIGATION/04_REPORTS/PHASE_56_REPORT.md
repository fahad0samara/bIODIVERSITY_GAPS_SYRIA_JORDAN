# Phase 56 — MCZbase Read-Only Specimen Metadata, Collecting-Event and Collector-Identity Investigation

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
