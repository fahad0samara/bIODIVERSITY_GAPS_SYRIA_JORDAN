# Phase 04 — Syria GBIF Spatial Observation-Coverage Exploration

**Status:** COMPLETE_WITH_INTERPRETATION_LIMITATIONS  
**Date:** 2026-11-26  
**Input records:** 78,047 in-country coordinate records from Phase 02.

## Grid design

- Equal-area projection: EPSG:6933.
- Hexagon grid: 10 km across flats, clipped to the Natural Earth Syria Admin 0 polygon.
- Number of hexagons intersecting the country: 2,289.
- Unique cell identifiers: 2,289 (verified).
- Sum of clipped hexagon areas matches the Syria polygon area in the selected boundary dataset.
- All 78,047 input records were assigned to exactly one hexagon; 0 unassigned.
- Duplicate-cell-ID issue detected during first run was corrected before final outputs. Final validation confirms unique cell IDs and exact record-total reconciliation.

## Coverage results

- Hexagons with at least one GBIF record: 1,237 (54.04%).
- Hexagons with zero GBIF records: 1,052 (45.96%).
- Median records per non-empty hexagon: 11.
- Maximum records in one hexagon: 2,643.
- Top 10 hexagons contain 19.523% of all in-country records.

The map uses a logarithmic colour scale to make both low- and high-count cells visible. Grey cells have zero records in this GBIF subset.

## Outputs

- `01_HEX_COVERAGE/SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg`
- `01_HEX_COVERAGE/SYRIA_GBIF_10KM_HEX_COVERAGE.csv`
- `01_HEX_COVERAGE/HEX_COVERAGE_SUMMARY.json`
- `04_MAPS/SYRIA_GBIF_10KM_HEX_RECORD_COVERAGE.png`

## Interpretation

This is a map of documented GBIF occurrence-record coverage, not a map of species abundance, population size, habitat quality, or true biodiversity richness. A zero-record hexagon is an observation-coverage gap in this dataset, not evidence that biodiversity or a species is absent.

The spatial pattern is strongly affected by source concentration (Phase 03: top 10 dataset keys contribute 81.493% of in-country records), incomplete recorder metadata, missing coordinate uncertainty for most records, uneven sampling effort, and possible source-specific georeferencing. The strong concentration toward parts of western Syria must not be interpreted as ecological richness without source-stratified and effort/accessibility analysis.

## Next analytical gate

Before designating priority survey areas, stratify the hexagon layer by dataset/source and record type, evaluate repeated coordinates and coordinate uncertainty, and incorporate independent environmental/accessibility covariates. Use the result as a monitoring-coverage baseline only.
