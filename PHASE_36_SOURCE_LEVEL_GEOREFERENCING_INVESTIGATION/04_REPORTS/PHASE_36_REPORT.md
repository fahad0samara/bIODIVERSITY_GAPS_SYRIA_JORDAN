# Phase 36 — Source-Level Georeferencing Investigation

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Retrieval
- Special records requested: 396
- Individual occurrence API HTTP 200: 396
- Other HTTP outcomes: 0
- Unique source datasets: 25
- Dataset metadata HTTP 200: 25
- Dataset EML document HTTP 200: 25 / 25

## Source traceability
{
  "SOURCE_LOCALITY_OR_CATALOGUE_TRACEABLE": 303,
  "EXPLICIT_GEOREFERENCE_PROVENANCE_PRESENT": 93
}

## Key available fields
{
  "occurrenceID": 394,
  "catalogNumber": 381,
  "recordNumber": 78,
  "institutionCode": 391,
  "institutionID": 168,
  "collectionCode": 368,
  "collectionID": 103,
  "locality": 178,
  "verbatimLocality": 198,
  "georeferencedBy": 34,
  "georeferencedDate": 12,
  "georeferenceProtocol": 84,
  "georeferenceSources": 42,
  "georeferenceVerificationStatus": 27,
  "georeferenceRemarks": 9,
  "references": 152,
  "associatedReferences": 3,
  "recordedBy": 329
}

## Interpretation
The phase inventories source-published identifiers, locality text, catalogue/institution fields, and explicit georeferencing provenance where supplied. It does not treat locality text as a verified coordinate, does not infer coordinates from place names, and does not correct any record. Repeated rounded coordinates and extreme uncertainty values remain flagged, not repaired. Dataset metadata describes the publisher's dataset, not necessarily the georeferencing history of each record.

## Outputs
- 01_RAW_SOURCE_RECORDS/ — one preserved GBIF occurrence API response per queried ID
- 02_SOURCE_METADATA/ — dataset metadata and available EML documents for source datasets
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_LEVEL_RECORD_METADATA.csv
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_396_RECORD_SOURCE_TRACEABILITY.csv
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_SOURCE_GEOREFERENCE_REVIEW_FLAGS.csv
- 04_REPORTS/ — summary, upstream integrity audit, QA, and report

## Source pattern screen
{
  "records": 396,
  "records_at_35_38": 141,
  "records_uncertainty_ge_999999": 34,
  "records_with_locality": 178,
  "records_with_verbatim_locality": 198,
  "records_with_any_textual_locality": 274,
  "records_with_explicit_georeference_sources": 42,
  "records_with_explicit_georeference_protocol": 84,
  "records_with_georeferenced_by": 34,
  "records_with_catalogue_number": 381,
  "records_with_occurrence_id": 394,
  "records_with_references": 152,
  "coordinate_uncertainty_value_distribution": {
    "100000.0": 100,
    "8000.0": 47,
    "10000.0": 37,
    "28762.0": 37,
    "999999.0": 34,
    "462859.0": 17,
    "25000.0": 13,
    "28790.0": 12,
    "23160.0": 12,
    "40259.0": 7,
    "5000.0": 4,
    "15412.0": 4,
    "28734.0": 3,
    "9004.0": 3,
    "28620.0": 3,
    "7089.0": 3,
    "60000.0": 2,
    "28649.0": 2,
    "6066.0": 2,
    "28706.0": 2
  }
}

A follow-up queue is provided for repeated 35/38 coordinates and extreme uncertainty values. These are not corrected coordinates; any correction would require original publisher/collection evidence.

## Dataset concentration requiring source-level follow-up
A repeated rounded coordinate pattern at 35.0°N, 38.0°E occurs in 141 of the 396 reviewed records. Dataset distribution:
| Dataset | Records | 35/38 coordinate | Uncertainty >=999999 m |
|---|---:|---:|---:|
| Terrestrial and limnic invertebrates systematic collection, NTNU University Museum | 99 | 89 | 0 |
| Museum of Comparative Zoology, Harvard University | 27 | 17 | 0 |
| RBINS DaRWIN | 17 | 17 | 17 |
| RBINS Mollusc collection | 16 | 16 | 16 |
| RBINS Bird collection | 1 | 1 | 1 |
| Bird collection NTNU University Museum | 1 | 1 | 0 |

This is a high-priority source investigation signal, not proof that every occurrence is incorrectly georeferenced. Records remain unchanged until verified against collection catalogues or publisher-held locality evidence.

## Additional outputs
- 02_SOURCE_METADATA/PHASE36_DATASET_PATTERN_SUMMARY.csv
- 03_GEOREFERENCE_ASSESSMENT/PHASE36_PRIORITY_SOURCE_FOLLOWUP_QUEUE.csv
- 04_REPORTS/PHASE36_SOURCE_PATTERN_SUMMARY.json
