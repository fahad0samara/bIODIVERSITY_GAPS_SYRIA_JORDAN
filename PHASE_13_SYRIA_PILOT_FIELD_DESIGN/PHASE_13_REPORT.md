# Phase 13 â€” Syria Pilot Field Sampling Design

**Status: PILOT DESIGN CANDIDATES â€” NOT FIELD APPROVED.**

## Basis
- 2,289 analytical hexagons and 78,047 records in the established Syria subset.
- 23 observed environmental strata.
- 30 primary candidates and 27 reserve candidates.

## Selection method
One candidate is allocated initially to each observed land-cover Ã— elevation stratum. Remaining primary allocations are distributed approximately in proportion to the number of hexagons in each stratum. Within each stratum, cells are selected using deterministic maximin spacing between projected centroids (seed 13026). Reserve candidates are subsequent spatially spread alternatives. Road density and population are context only and do not determine ecological value or site selection.

## Outputs
- 01_SAMPLING_FRAME/SYRIA_ALL_HEXAGON_SAMPLING_FRAME.csv
- 01_SAMPLING_FRAME/ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv
- 02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv
- 02_CANDIDATE_SITES/SYRIA_PILOT_CANDIDATE_HEXAGONS.gpkg
- 02_CANDIDATE_SITES/FIELD_VISIT_DATA_DICTIONARY.csv
- 03_MAPS/SYRIA_PILOT_STRATIFIED_CANDIDATES.png

## Mandatory pre-field review
Confirm target taxa, methods, effort, seasons and replication; verify actual habitat and exact field points; confirm safe/legal access and permissions; define non-detection and effort recording; revise sample size against budget and field-team capacity.

## Limitations
GBIF occurrence density is not abundance or true richness. No-record cells do not prove species absence. A zero field detection is interpretable only after a defined completed protocol. This design is Syria-only; Jordan is pending harmonised acquisition and processing. No field deployment is authorised by this analytical output.

## Integrity
Phase 09, 10 and 11 manifests were checked before and after processing. No upstream files were edited.
