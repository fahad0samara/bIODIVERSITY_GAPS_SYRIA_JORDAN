# Syria GBIF DWCA — Initial QA

- Audit UTC: 2026-11-26T05:58:22.237362+00:00
- Occurrence rows: 171,706
- Unique dataset keys: 802
- hasCoordinate=true: 98,792
- Coordinates numerically within global ranges: 98,792
- Coordinates out of range/unparseable: 0
- hasGeospatialIssues=true: 1,313
- Missing license: 0
- Missing basisOfRecord: 0
- Missing year: 70,141
- Missing species name: 23,433

## Important limitations
This is a country-filtered GBIF archive audit, not a spatial point-in-polygon validation. hasCoordinate and hasGeospatialIssues are GBIF interpreted flags, not proof of coordinate accuracy. Occurrence-record counts are not abundance or true biodiversity richness.

## Output tables
- LICENSE_COUNTS.csv
- BASISOFRECORD_COUNTS.csv
- KINGDOM_COUNTS.csv
- YEAR_COUNTS.csv
- COUNTRYCODE_COUNTS.csv
- TAXONRANK_COUNTS.csv
- PUBLISHINGCOUNTRY_COUNTS.csv
- IUCNREDLISTCATEGORY_COUNTS.csv
- ISSUE_FLAGS_COUNTS.csv
