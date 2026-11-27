# Phase 72 — Jordan GBIF Public API Acquisition

**Status:** PASS_WITH_API_SNAPSHOT_LIMITATIONS

- Query: country=JO AND hasCoordinate=true
- Initial API count: 193,490; final API count: 193,490
- Retrieved rows: 193,490; unique GBIF IDs: 193,490
- Dataset facets: 268; partitions: 315; pages: 915
- Duplicate IDs: 0; wrong countryCode: 0; invalid/missing coordinate pairs: 0
- Count drift: False

Raw response pages: 01_API_RAW/PAGES_BY_DATASET/ (individual compressed responses with hashes)
Selected-field table: 02_NORMALISED/GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz
Page register: 03_QA/GBIF_JORDAN_API_PAGE_REGISTER.csv
Dataset partition register: 03_QA/GBIF_JORDAN_DATASET_PARTITION_REGISTER.csv

## Acquisition qualification
This is a reproducible public API snapshot, not a registered GBIF bulk download. It has no GBIF download DOI. The result count is time-dependent and must be reported with its retrieval date. Country point-in-polygon validation and metadata/source-bias analysis are performed in Phases 73–74. Occurrence records are not abundance or confirmed species presence at every coordinate.
