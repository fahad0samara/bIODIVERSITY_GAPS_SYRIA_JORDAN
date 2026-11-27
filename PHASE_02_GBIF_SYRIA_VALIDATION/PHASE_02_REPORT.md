# Phase 02 — Syria GBIF Archive Validation and Country-Scope Filtering

**Status:** COMPLETE_WITH_QUALIFICATIONS  
**Audit date:** 2026-11-26  
**Source download:** GBIF key `0018211-261118162104854`  
**Download DOI:** https://doi.org/10.15468/dl.db66ec

## 1. Raw acquisition

- GBIF download status: `SUCCEEDED`.
- Archive: `01_DATA_RAW/GBIF/GBIF_SY_0018211-261118162104854.zip`.
- Archive size: 55,060,670 bytes.
- SHA-256: `98e66d48d7418338d969e14ecd600272801934895fc85cd594ec2ade827934f2`.
- ZIP CRC test: PASS.
- ZIP entries: 809.
- Extracted files: 809; extracted bytes: 311,617,362.
- Extraction path: `01_DATA_RAW/GBIF/EXTRACTED_SY_0018211-261118162104854`.
- The original ZIP archive was retained unchanged. The extraction was placed in a separate directory.
- Dataset-level citations and rights were preserved in `citations.txt` and `rights.txt`. The download metadata license is CC BY-NC 4.0, but record-level license values must be respected; the country-filtered records include CC BY 4.0, CC BY-NC 4.0 and CC0.

## 2. Archive-wide structural QA

- Occurrence rows: 171,706.
- Unique dataset keys: 802.
- GBIF `hasCoordinate=true`: 98,792.
- Numerically valid global coordinate pairs: 98,792.
- Missing coordinate pairs: 72,914.
- Unparseable or out-of-global-range coordinate pairs: 0.
- GBIF `hasGeospatialIssues=true`: 1,313.
- Missing license: 0.
- Missing basisOfRecord: 0.
- Missing year: 70,141.
- Missing species name: 23,433.
- All 171,706 records carry countryCode `SY`.

A global numeric range test is not a country membership test. The raw archive includes coordinate-bearing records outside Syria even though their countryCode is SY.

## 3. Point-in-polygon country-scope test

Boundary source: Natural Earth Admin 0 — Countries, 1:10m, version 5.1.1. Syria polygon selected by `SOVEREIGNT=Syria`; CRS EPSG:4326; geometry validity PASS. The test used `shapely.covers`, including points on the polygon boundary.

| Result | Records |
|---|---:|
| All archive rows | 171,706 |
| Coordinate-bearing records tested | 98,792 |
| Coordinates inside Syria polygon | 78,047 |
| Coordinates outside Syria polygon | 20,745 |
| Records without coordinate pair | 72,914 |

- 79.0013% of coordinate-bearing points fall inside the selected Syria polygon.
- 45.4539% of all archive records are both coordinate-bearing and inside that polygon.
- Of the 78,047 inside points, 77,984 have `hasGeospatialIssues=false` and 63 have `hasGeospatialIssues=true`.
- Of the 20,745 outside points, 19,671 have `hasGeospatialIssues=false` and 1,074 have `hasGeospatialIssues=true`.
- The in-country subset represents 274 distinct dataset keys.

## 4. Country-filtered outputs

- `02_COUNTRY_FILTERED/GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv`: 78,047 records, all indexed Darwin Core core fields retained, plus an explicit column documenting the DWCA default WGS84 datum assumption and country-scope status.
- `02_COUNTRY_FILTERED/GBIF_SYRIA_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv`: 20,745 records quarantined for review, with identifying, coordinate, taxonomic, dataset, license and issue fields.
- `02_COUNTRY_FILTERED/COUNTRY_FILTER_MANIFEST.json`: counts, source references and SHA-256 hashes.

Inside-subset license distribution:
- CC BY 4.0: 50,090.
- CC BY-NC 4.0: 25,542.
- CC0 1.0: 2,415.

Inside-subset basis of record:
- HUMAN_OBSERVATION: 29,033.
- OCCURRENCE: 27,609.
- PRESERVED_SPECIMEN: 12,373.
- LIVING_SPECIMEN: 4,584.
- MACHINE_OBSERVATION: 3,483.
- MATERIAL_SAMPLE: 516.
- MATERIAL_CITATION: 409.
- FOSSIL_SPECIMEN: 40.

## 5. Interpretation and limitations

1. GBIF country filtering by `COUNTRY=SY` is not sufficient for spatial country membership. 20,745 coordinate-bearing records were outside the selected Natural Earth Syria polygon and have therefore been separated from the in-country analysis subset.
2. Outside-polygon records were not deleted; they remain in the untouched raw DWCA and a separate review CSV.
3. Natural Earth is a cartographic dataset whose country polygons represent de facto boundaries. The selected boundary is suitable for a reproducible first-pass country-scope screen, but disputed or boundary-sensitive records require explicit review and, if needed, an alternative boundary interpretation.
4. `hasGeospatialIssues=false` does not prove coordinate accuracy. Coordinate uncertainty, datum, duplicate locations, institution/source effects and taxonomic quality still require further checks.
5. GBIF occurrence counts measure documented records, not organism abundance, population size, or true biodiversity richness. Missing records do not establish species absence.
6. The filtered CSV is a geographic screening subset, not a final cleaned or deduplicated occurrence dataset.

## 6. Next phase gate

Proceed to a separate taxonomic, temporal, coordinate-uncertainty, duplicate and dataset/source-bias audit of the 78,047 in-country records. Do not create abundance or richness claims from raw occurrence counts. Jordan remains a separate pending acquisition; do not submit duplicate Syria requests.

## 7. Key file integrity

See `00_CONTROL/PHASE_02_SHA256_MANIFEST.json` for SHA-256 values of Phase 02 scripts, reports, summaries and processed outputs.
