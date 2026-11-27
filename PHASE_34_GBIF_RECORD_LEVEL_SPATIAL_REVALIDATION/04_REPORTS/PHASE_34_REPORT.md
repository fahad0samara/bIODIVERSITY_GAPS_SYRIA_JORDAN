# Phase 34 — GBIF record-level spatial revalidation

**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Retrieval
- Phase20 unique IDs: 8,495
- Search API batches: 85; successful: 85; failed: 0
- Live records returned: 8,491
- Additional single-record API fallback recovered: 2
- IDs confirmed unavailable (HTTP 404): 4
- Valid-coordinate records: 8,491

## Spatial results
- Candidate polygons: 57; CRS: EPSG:6933
- Point status: {"EXACT_PHASE20_MATCH": 8491}
- Phase20 vs Phase34 assignment differences: 0
- Uncertainty status: {"UNCERTAINTY_NOT_SUPPLIED": 7285, "UNCERTAINTY_RADIUS_WITHIN_OR_TOUCHES_ONE_CANDIDATE": 810, "UNCERTAINTY_RADIUS_TOUCHES_MULTIPLE_CANDIDATES": 343, "UNCERTAINTY_IMPLAUSIBLY_LARGE_GT_100KM": 53}
- Country-code flags: {"COUNTRY_CODE_SY": 8491}

## Limitations
Validates published GBIF coordinates against the exact Phase13 candidate geometry. It does not prove correct georeferencing, taxonomic identification, historical locality equivalence, or current occupancy. Uncertainty buffers indicate possible spatial ambiguity only. Country codes are publisher metadata. GBIF records are not abundance. No field permission is inferred.

## Outputs
- 01_RAW_GBIF_API/ — 85 batch responses plus individual fallback payloads
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_GBIF_LIVE_OCCURRENCE_RECORDS.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_POINT_IN_POLYGON_REVALIDATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_SITE_LEVEL_RECONCILIATION.csv
- 02_RECORD_LEVEL_REVALIDATION/PHASE34_UNRETURNED_GBIF_IDS.csv
- 03_UNCERTAINTY_ANALYSIS/PHASE34_PHASE20_VS_RECOMPUTED_DIFFERENCES.csv
