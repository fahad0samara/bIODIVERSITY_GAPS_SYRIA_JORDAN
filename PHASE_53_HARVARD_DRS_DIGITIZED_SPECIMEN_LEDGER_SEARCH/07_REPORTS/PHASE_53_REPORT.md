# Phase 53 — Harvard DRS Digitized Specimen Ledger Search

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
