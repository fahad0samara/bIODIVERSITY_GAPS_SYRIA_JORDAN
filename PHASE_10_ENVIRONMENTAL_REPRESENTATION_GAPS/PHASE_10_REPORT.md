# Phase 10 — Environmental Representation Gaps in Syria

**Status:** ENVIRONMENTAL_STRATUM_COVERAGE_COMPLETE_WITH_EFFORT_LIMITATIONS  
**Date:** 2026-11-26  
**Input:** 2,289 10 km hexagons; 78,047 in-country GBIF records; ESA WorldCover 2021 dominant class; Copernicus DEM-derived mean elevation.

## 1. Purpose

Measure how much of each environmental stratum is represented by at least one GBIF record. This separates a simple record-count map from an environmental representation assessment. It does not estimate species richness, abundance, occupancy, habitat condition, survey completeness or true absence.

## 2. Overall record footprint

- Hexagons: 2,289.
- Hexagons with one or more records: 1,237 (54.04%).
- Hexagons with no records: 1,052 (45.96%).
- Total area represented by the clipped hex grid: 185,939.60 km².
- Area within hexagons containing one or more records: 102,294.06 km².
- Area within hexagons with no GBIF records: 83,645.54 km² (45.0% of the hex-grid area).

A cell containing a single occurrence is counted as represented in this binary footprint, even though one record does not establish adequate survey effort.

## 3. Land-cover representation

Area coverage is calculated as the share of the total area in each dominant WorldCover class belonging to hexagons with at least one GBIF record.

| Dominant land-cover class | Hexagons | Area coverage | Area without records (km²) | GBIF records |
|---|---:|---:|---:|---:|
| Bare/sparse vegetation | 1,203 | 37.53% | 62,939.19 | 9,756 |
| Cropland | 678 | 75.58% | 13,019.19 | 25,513 |
| Grassland | 321 | 70.24% | 7,598.33 | 19,530 |
| Permanent water | 16 | 92.89% | 86.60 | 551 |
| Built-up | 9 | 99.64% | 1.81 | 4,207 |
| Tree cover | 60 | 99.99% | 0.42 | 18,316 |
| Shrubland | 1 | 100.00% | 0.00 | 174 |

The largest unrepresented area is in hexagons dominated by bare/sparse vegetation: approximately 62,939 km². This is a coverage gap in the GBIF record footprint, not evidence of biodiversity absence or low ecological value.

The high record share in tree-cover and built-up strata must be interpreted in light of the small area represented by those classes, dataset concentration, and different data-collection processes.

## 4. Elevation representation

Elevation bands are four equal-frequency groups based on valid hexagon mean elevations.

| Elevation band | Hexagons | Area coverage | Area without records (km²) | GBIF records |
|---|---:|---:|---:|---:|
| Q1 lowest | 572 | 55.25% | 20,742.32 | 22,495 |
| Q2 lower-middle | 572 | 48.45% | 23,983.65 | 14,529 |
| Q3 upper-middle | 572 | 56.08% | 20,469.25 | 16,358 |
| Q4 highest | 572 | 60.28% | 18,450.32 | 24,665 |

The lower-middle elevation band has the lowest area coverage (48.45%) and largest unrepresented area (23,983.65 km²). These are descriptive strata, not statistically independent survey-effort estimates.

## 5. Joint land-cover and elevation strata

Twenty-three observed combinations of dominant land-cover class and elevation band were generated. The full table is in `01_ENVIRONMENTAL_STRATA/JOINT_LANDCOVER_ELEVATION_COVERAGE.csv`. Small strata should not be over-interpreted; their coverage percentages can be unstable where only a few hexagons or little area are represented.

## 6. Outputs

Tables:
- `01_ENVIRONMENTAL_STRATA/LANDCOVER_STRATUM_COVERAGE.csv`
- `01_ENVIRONMENTAL_STRATA/ELEVATION_STRATUM_COVERAGE.csv`
- `01_ENVIRONMENTAL_STRATA/JOINT_LANDCOVER_ELEVATION_COVERAGE.csv`
- `01_ENVIRONMENTAL_STRATA/HEX_ENVIRONMENTAL_REPRESENTATION_GAPS.csv`

Spatial outputs:
- `02_GAP_METRICS/SYRIA_ENVIRONMENTAL_REPRESENTATION_GAPS.gpkg`

Maps:
- `03_MAPS/SYRIA_LANDCOVER_STRATUM_AREA_COVERAGE.png`
- `03_MAPS/SYRIA_ELEVATION_STRATUM_AREA_COVERAGE.png`
- `03_MAPS/SYRIA_GBIF_RECORD_FOOTPRINT_BINARY.png`

## 7. Limitations

1. A cell with at least one record is not necessarily adequately surveyed.
2. A cell with no records is not a confirmed species absence.
3. WorldCover dominant class is a simplified label for a mixed 10 km hexagon; it does not describe all habitats within the cell.
4. Elevation quartiles are relative to this study grid, not ecological or biogeographic zones.
5. GBIF records mix different datasets, taxa, years, protocols and positional qualities.
6. Record representation ratios are raw descriptive ratios and are not corrected for survey effort, data source or taxonomic composition.
7. The land-cover and elevation layers are temporally mismatched with the multi-decadal occurrence archive.

## 8. Decision and next gate

Phase 10 establishes where the GBIF record footprint is uneven across broad environmental strata. It does not create a final monitoring priority score.

Next, the project should combine:
- environmental representation gaps;
- dataset/source concentration and taxonomic breadth;
- coordinate quality and temporal recency;
- accessibility and safety/feasibility constraints where appropriate;
- explicit uncertainty and sensitivity tests.

A field-monitoring design should aim to sample underrepresented environmental strata using a documented protocol. It should not equate the number of GBIF records with biodiversity value.
