# Phase 75 — Syria–Jordan Comparative Observation-Coverage Synthesis

**Status:** COMPARATIVE_COVERAGE_SYNTHESIS_COMPLETE_WITH_DATASET_AND_SCOPE_LIMITATIONS

## Comparable baseline
- Syria: 78,047 coordinate records inside the Natural Earth Syria polygon; 2,289 10-km cells; 1,237 cells with records (54.04%).
- Jordan: 188,939 coordinate records inside the Natural Earth Jordan polygon; 1,136 10-km cells; 643 cells with records (56.602%).

## Source and metadata comparison
Top-ten dataset concentration: Syria 81.493%; Jordan 91.271%.
Missing coordinate uncertainty: Syria 84.409%; Jordan 89.532%.
Missing event year: Syria 28.327%; Jordan 4.928%.
Missing sampling protocol: Syria 98.733%; Jordan 96.139%.

## Figures and spatial data
- Regional grid GeoPackage: 02_REGIONAL_SPATIAL_DATA/SYRIA_JORDAN_REGIONAL_10KM_GBIF_COVERAGE.gpkg
- Regional record-count map: 03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_GBIF_RECORD_COVERAGE.png
- Binary observation footprint: 03_REGIONAL_MAPS/SYRIA_JORDAN_REGIONAL_BINARY_OBSERVATION_FOOTPRINT.png
- Cell coverage comparison: 03_REGIONAL_MAPS/SYRIA_JORDAN_CELL_COVERAGE_COMPARISON.png
- Metric table: 01_COMPARATIVE_TABLES/SYRIA_JORDAN_COMPARATIVE_METRICS.csv

## Data provenance qualification
Syria uses a registered GBIF bulk download (DOI 10.15468/dl.db66ec). Jordan uses a public GBIF occurrence-search API snapshot and has no GBIF bulk-download DOI. The API retrieval date and response-page hashes are retained in Phase 72. Counts are not perfectly synchronised and must be described as snapshots.

## Limits
This phase compares occurrence-record footprints and metadata/source concentration. It does not establish biodiversity richness, abundance, occupancy or species absence. Environmental representation, accessibility, site selection and satellite screening have not yet been harmonised for Jordan. No field validation is available.
