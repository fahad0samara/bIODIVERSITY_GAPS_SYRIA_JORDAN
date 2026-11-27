# Phase 77 — Jordan Desktop Monitoring Candidate Design

**Status:** DESKTOP_CANDIDATE_DESIGN_COMPLETE_NOT_FIELD_APPROVED

- Jordan 10-km grid cells: 1,136
- Cells with complete WorldCover and DEM covariates: 1,136
- Environmental strata represented: 18
- Primary desktop candidates: 30
- Reserve candidates: 23
- Field-approved candidates: 0

## Method
One candidate was selected in each observed land-cover × elevation stratum. Remaining primary allocations were distributed approximately in proportion to eligible cell counts. Within each stratum, a deterministic maximin procedure spread candidate centroids spatially (seed 77026). Up to two reserve cells per stratum were retained.

## Interpretation and limitations
This is a desktop sampling frame, not a field deployment plan, ecological priority ranking or habitat-suitability model. Candidate centroids are planning coordinates. Habitat, target taxa, methods, seasonal effort, replication, access, permissions and safety require separate expert and field review. Zero-record cells are observation-coverage gaps, not evidence of species absence.

## Outputs
- 01_SAMPLING_FRAME/JORDAN_ALL_HEXAGON_SAMPLING_FRAME.csv
- 01_SAMPLING_FRAME/JORDAN_ENVIRONMENTAL_STRATUM_CANDIDATE_ALLOCATION.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv
- 02_CANDIDATE_SITES/JORDAN_PILOT_CANDIDATE_HEXAGONS.gpkg
- 03_MAPS/JORDAN_PILOT_STRATIFIED_CANDIDATES.png
