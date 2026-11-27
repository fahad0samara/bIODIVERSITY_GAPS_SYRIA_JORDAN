# Phase 35 — Spatial Uncertainty and Record Reliability Review

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Scope
Reviewed all 8,491 live GBIF records revalidated in Phase34 and reconciled their assigned candidate IDs across all 57 Phase13 candidate sites. Five upstream manifests were verified before analysis.

## Spatial reliability classes
{
  "SPATIAL_UNCERTAINTY_NOT_REPORTED": 7285,
  "UNCERTAINTY_REACHES_ONE_CANDIDATE_ONLY": 810,
  "SPATIAL_AMBIGUITY_MULTIPLE_CANDIDATES": 343,
  "SPATIAL_UNCERTAINTY_GT_100KM": 53
}

## Record metadata flags
{
  "COORDINATE_ROUNDED": 2647,
  "DATUM_ASSUMED_WGS84": 6743,
  "BASIS_OF_RECORD_INVALID": 1511,
  "TAXON_MATCH_REVIEW": 412,
  "TAXONOMIC_STATUS_SYNONYM": 1472,
  "YEAR_MISSING": 3186,
  "SCIENTIFIC_NAME_MISSING": 46,
  "POINT_POLYGON_NOT_EXACT": 0
}

## Spatial review queue
- Multi-candidate uncertainty records: 343
- Uncertainty greater than 100 km: 53
- Records with no reported uncertainty: 7,285
- Four Phase20 IDs remain unavailable from the public GBIF API (HTTP 404); they remain unresolved, not deleted or reclassified as absent.

## Site ledger
All 57 sites are retained, including sites with zero returned GBIF records. Site classifications describe only these GBIF spatial metadata checks. They are not biodiversity rankings or field recommendations.

## Interpretation safeguards
- Point-in-polygon agreement verifies computational consistency, not coordinate truth.
- Missing coordinate uncertainty is unknown, not zero.
- A buffer intersecting multiple candidate polygons does not assign the record to every such polygon.
- Very large uncertainty values are flagged for source-level review, not used as precise spatial evidence.
- Repeated coordinates are described as clusters; they may reflect generalized or shared locality coordinates and are not automatically errors.
- Taxonomic match flags and synonym statuses are surfaced but not taxonomically adjudicated in this phase.
- No composite score, priority re-ranking, site approval, or field authorisation is created.

## Outputs
- 01_RECORD_RELIABILITY/PHASE35_RECORD_LEVEL_RELIABILITY.csv
- 01_RECORD_RELIABILITY/PHASE35_GBIF_ISSUE_CODE_FREQUENCY.csv
- 02_SITE_RELIABILITY/PHASE35_57_SITE_RELIABILITY_LEDGER.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_SPATIAL_REVIEW_RECORDS.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_MULTI_SITE_AND_EXTREME_UNCERTAINTY_QUEUE.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_FOUR_UNRETURNED_ID_REGISTER.csv
- 03_SPATIAL_UNCERTAINTY/PHASE35_REPEATED_COORDINATE_CLUSTERS.csv
