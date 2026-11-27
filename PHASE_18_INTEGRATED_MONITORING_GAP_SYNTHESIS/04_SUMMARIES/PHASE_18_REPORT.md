# Phase 18 — Integrated monitoring-gap synthesis

**Status:** INTEGRATED_SCREENING_COMPLETE_WITH_INTERPRETATION_AND_FIELD_LIMITATIONS

## Purpose
Integrate the established Syria pilot candidate frame (Phase 13), independent monitoring dimensions (Phase 12), and site-level Sentinel-2 spectral screening (Phase 17) into one auditable screening dataset. This phase does not create a final ecological priority ranking.

## Results
- 57 unique candidate cells: 30 primary and 27 reserve.
- All 57 candidates matched to Phase 17 site-level spectral metrics.
- 57 unique analytical cells represented.
- 19 candidates fall in hexagons flagged as having no GBIF records in the established occurrence subset. This is a record-footprint flag only, not evidence of species absence.
- Median valid spectral pixel fraction: 100%; range 68.44–100%.
- Median NDVI screening value: 0.0946.
- Median NDWI screening value: -0.2116.
- Zero candidates are field-approved; permissions and safety remain UNKNOWN.

## Interpretation
The integrated table retains independent dimensions rather than collapsing them into an opaque score. Environmental representation, source concentration, temporal metadata, coordinate metadata, taxonomic documentation, accessibility context, and satellite spectral screening remain separately inspectable.

NDVI and NDWI are surface spectral screening indicators. They are not habitat suitability, habitat condition, species presence, species richness, abundance, or biodiversity value. The Sentinel-2 chips are centred on candidate-geometry representative points and are not surveyed plots. The selected scenes are recent snapshots, not seasonal phenology series.

## Outputs
- `01_INTEGRATED_TABLES/SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv`
- `02_SPATIAL_OUTPUTS/SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg`
- `03_DIAGNOSTIC_MAPS/PHASE18_SPECTRAL_VALID_PIXEL_COVERAGE.png`
- `03_DIAGNOSTIC_MAPS/PHASE18_NDVI_SCREENING.png`
- `03_DIAGNOSTIC_MAPS/PHASE18_GBIF_GAP_FLAG.png`
- `04_SUMMARIES/PHASE18_INTEGRATED_SUMMARY.json`

## Limitations and decision
1. This is a Syria-only pilot synthesis; Jordan harmonised bulk acquisition and processing remain pending.
2. GBIF record presence/absence is not survey effort, species presence/absence, abundance, or richness.
3. Phase 17 NDVI/NDWI values are site-level spectral snapshots, not field-validated habitat classifications.
4. No composite priority score or habitat-suitability model was created.
5. No field site is authorised. Exact field points, habitat, target taxa, protocols, permits, access, and safety require independent review.
6. Accessibility covariates are logistical context only and do not establish safe or lawful access.

**Decision:** Phase 18 screening integration is complete. Proceeding to any field deployment or operational ranking requires a separately documented expert, legal, and safety review.
