# Phase 73 — Jordan Spatial Validation and 10-km Grid

**Status:** SPATIAL_VALIDATION_AND_GRID_COMPLETE_WITH_QUALIFICATIONS

## Results
- API coordinate records: 193490
- Numeric valid coordinate pairs: 193490
- Points inside Natural Earth Jordan polygon: 188939
- Points outside Jordan polygon: 4551
- Inside share: 97.6479%
- Equal-area 10-km hexagons: 1136 (EPSG:6933)
- Records assigned to grid: 188939
- Cells with records: 643
- Cells without records: 493

## Outputs
- Country-filtered coordinate records: 01_COUNTRY_VALIDATION/GBIF_JORDAN_OCCURRENCES_POINT_IN_POLYGON.csv.gz
- Outside-country review: 01_COUNTRY_VALIDATION/GBIF_JORDAN_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv.gz
- Grid CSV and GeoPackage: 02_HEX_COVERAGE/
- Coverage map: 03_MAPS/JORDAN_GBIF_10KM_HEX_RECORD_COVERAGE.png

## Limitations
This is a country-scope QA screen using Natural Earth, not a full coordinate-accuracy audit. The API acquisition is a changing public-search snapshot rather than a registered GBIF download DOI. Occurrence coverage is not abundance, true richness, occupancy or species absence.
