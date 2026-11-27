# Phase 37 — Historical Locality and Catalogue Verification

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Scope and methods
This phase checked source-publisher URLs linked from the Phase36 GBIF occurrence records, resolved the RBINS dynamic catalogue page to its public specimen-data endpoint, and retrieved the NTNU publisher-issued Darwin Core Archive. It did not use guessed coordinates, geocoding, or inferred locality matches.

## NTNU University Museum — direct publisher archive
- Retrieved the IPT resource page and EML metadata (HTTP 200).
- Retrieved the Darwin Core Archive: 23,127,495 bytes; SHA-256 d89f15c2c4543d94609183062051ad6868dd35058a9b308b346737dbdaa6ac4f.
- Parsed the 263,133-row occurrence core.
- Matched all 99 NTNU GBIF records to publisher archive rows by exact catalogue number.
- The 99 publisher coordinate pairs exactly match the GBIF records.
- 89 records use 35°N, 38°E; 10 use 33.5097°N, 36.3092°E.
- All matched records have 100,000 m coordinate uncertainty; none has a non-empty locality field.
- The 35°N, 38°E value is explicitly written as 35°N 38°E in verbatimCoordinates.

**Interpretation:** the coarse coordinates originate in the publisher archive; they were not introduced by GBIF. The source archive itself does not provide finer locality for these records. These points cannot be treated as precise occurrence localities or reliable candidate-site assignments.

## RBINS — direct catalogue backend
- 17 of 17 specimen API requests returned HTTP 200.
- 17 exact catalogue-number matches between GBIF and RBINS backend records.
- The backend supplies taxon, specimen number, collection, and Syria country-level tags.
- No reviewed RBINS backend record supplies latitude/longitude or finer locality in the returned record payload.

## Harvard MCZ — access limitation
- 17 Harvard MCZ record-page requests returned HTTP 403.
- The catalogue identifiers and GBIF locality text (Bahr Ataibe) are retained, but the original MCZ pages could not be inspected from this execution environment. No claim of direct publisher verification is made.

## Evidence decision
- NTNU: **publisher-source coordinate confirmed; precision/locality inadequate**.
- RBINS: **specimen catalogue identity confirmed; only country-level locality; no coordinates**.
- Harvard MCZ: **publisher-page access blocked; source verification pending**.

No coordinates were corrected. No occurrence was transferred to another candidate polygon. No site priority, candidate list, or field-authorisation state was changed.

## Key outputs
- 01_PUBLISHER_RECORD_CHECKS/ — source pages, URL log, RBINS API payloads
- 02_DATASET_SOURCE_CHECKS/NTNU_DWC_ARCHIVE.zip — publisher archive with checksum in PHASE37_NTNU_ARCHIVE_MATCH_SUMMARY.json
- 03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_COORDINATE_PROVENANCE_COMPARISON.csv
- 03_EVIDENCE_ASSESSMENT/PHASE37_RBINS_BACKEND_SPECIMEN_METADATA.csv
- 03_EVIDENCE_ASSESSMENT/PHASE37_RECORD_EVIDENCE_CLASSIFICATION.csv
- 04_REPORTS/PHASE37_SUMMARY.json and PHASE37_FINAL_QA.json

## NTNU University Museum — bird collection (one record)
- Retrieved the separate NTNU bird-collection archive (2,960,196 bytes; SHA-256 2b483c79a0844af0f4495a16f50a0947de30235f0c961bcbfdc6b8bc44a44d47).
- Matched the GBIF record to the publisher archive by catalogue number BIRD-DRY-4729.
- The publisher record gives country Syria, state/province Hamah, county Salamiyah, and locality Syria.
- Its fieldNumber includes MGRS reference 37SDU0874673499, which decodes to 34.99999681°N, 37.99999733°E.
- The decoded point is only 0.71 m from the publisher decimal coordinate, but the publisher explicitly assigns 100,000 m uncertainty.

**Interpretation:** the grid reference independently confirms the coarse 35°N, 38°E coordinate. It does not justify metre-level precision or an exact site assignment because the publisher's stated uncertainty remains 100 km and the locality text is broad.

Additional output: 03_EVIDENCE_ASSESSMENT/PHASE37_NTNU_BIRD_MGRS_DECODE.json and PHASE37_NTNU_BIRD_DWC_CROSSWALK.csv.

## Harvard MCZ — historical locality literature lead
A 2005 paper by Kment & Jindra (Acta Entomologica Musei Nationalis Pragae 45:3–16, printed p. 11) records a Syrian specimen from “Bahr Ataibe env.” and tentatively equates it with “Bahrat-el-Atēbe near Dimashk”. The paper attributes its specimen to K. Christiansen, collected 7–10 April 1952, deposited in the National Museum, Prague (NMPC). This is regional historical locality context only: it is not the Harvard MCZ specimen, does not reconcile the Harvard label suffix “135-c”, and does not establish a coordinate. The original MCZ label and date remain pending direct access.

Source: https://www.aemnp.eu/data/article-1101/1082-45_0_3.pdf
See 03_EVIDENCE_ASSESSMENT/PHASE37_BAHR_ATAIBE_HISTORICAL_LITERATURE_LEAD.md.
