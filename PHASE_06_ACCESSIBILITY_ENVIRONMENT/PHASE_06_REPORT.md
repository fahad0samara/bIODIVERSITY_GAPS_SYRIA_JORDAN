# Phase 06 — Accessibility and Environmental Context for Syria GBIF Coverage

**Status:** ACCESSIBILITY_COVARIATES_BUILT_WITH_ENVIRONMENTAL_LAYERS_PENDING  
**Date:** 2026-11-26  
**Scope:** Syria only; no GBIF records or prior phase artifacts modified.

## 1. Acquisition

### OpenStreetMap / Geofabrik
- Product: Syria latest free GeoPackage extract.
- Source snapshot recorded in archive README: 2026-11-24T21:21:23Z.
- Downloaded archive: 208,651,290 bytes.
- SHA-256: `bae19597418874645199d71b8d0f602f082d4cf6cdc8b29eeec3bc3f71c6f6e2`.
- License: Open Database License 1.0 (ODbL).
- Attribution: © OpenStreetMap contributors; processed by Geofabrik.
- Raw archive retained in `01_ACQUISITION`; extracted GeoPackage retained separately in `02_PROCESSING`.

### WorldPop
- Product: Syria 2020 population density, 30 arc-second / approximately 1 km.
- Units: estimated people per square kilometre.
- CRS: EPSG:4326; raster dimensions 601 × 800; NoData = -99999.
- Downloaded size: 1,195,457 bytes.
- SHA-256: `1e2f69d5b572e81b18ce5f137eaa38e872a28ce5c2709fb292bee63db38c095f`.
- DOI: 10.5258/SOTON/WP00674.
- License: CC BY 4.0.

## 2. OSM road network processing

- Road features in source layer: 348,074.
- Distinct road features intersecting the hex grid: 339,141.
- Total mapped road length intersecting the clipped Syria hex grid: 183,424.439 km.
- Major road classes (motorway, trunk, primary, secondary, tertiary and links): 46,050.201 km.
- Hexagons with mapped road segments: 2,024.
- Hexagons without mapped road segments: 265.

Road density is calculated as in-cell OSM road length divided by clipped hexagon area, scaled to km per 100 km². The major-road subset is separately recorded. This is a mapped infrastructure proxy, not a validated travel-time surface, road-condition assessment, or direct measure of observer access. OSM mapping completeness varies spatially.

## 3. WorldPop aggregation

- Valid raster pixels assigned to hexagons: 261,575.
- Hexagons with at least one valid population pixel: 2,260.
- Hexagons without valid raster pixels: 29.
- Median of per-hex mean population density: 18.78 people/km².
- 90th percentile of per-hex mean population density: 319.13 people/km².

WorldPop is a modelled 2020 population surface. Population density is contextual information and must not be interpreted as actual biodiversity sampling effort or as a direct proxy for observer numbers.

## 4. Association tests

Exploratory Spearman rank associations across hexagons:

| Outcome | Covariate | Spearman rho | Cells |
|---|---|---:|---:|
| All GBIF records | OSM road density | 0.600 | 2,289 |
| All GBIF records | WorldPop density | 0.617 | 2,260 |
| Human/machine observation records | OSM road density | 0.458 | 2,289 |
| Human/machine observation records | WorldPop density | 0.464 | 2,260 |
| Specimen/material records | OSM road density | 0.497 | 2,289 |
| Specimen/material records | WorldPop density | 0.521 | 2,260 |
| Other / generic occurrence records | OSM road density | 0.619 | 2,289 |
| Other / generic occurrence records | WorldPop density | 0.643 | 2,260 |

Record-present versus zero-record cells:
- Median mapped road density: 104.74 km/100 km² in record-present cells versus 15.91 in zero-record cells.
- Median WorldPop density: 80.15 people/km² in record-present cells versus 7.36 in zero-record cells.

These are unadjusted, bivariate, exploratory associations. The nominal p-values are not treated as confirmatory evidence because spatial autocorrelation, dataset concentration, source-specific sampling design, accessibility confounding, and other covariates have not been controlled. No causal claim is made.

## 5. Outputs

- `01_ACQUISITION/syria-latest-free.gpkg.zip`
- `01_ACQUISITION/syr_pd_2020_1km.tif`
- `01_ACQUISITION/PHASE06_ACQUISITION_LOG.json`
- `02_PROCESSING/syria_osm_latest.gpkg`
- `03_HEX_COVARIATES/SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg`
- `03_HEX_COVARIATES/SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.csv`
- `03_HEX_COVARIATES/SPATIAL_ACCESSIBILITY_ASSOCIATIONS.csv`
- `03_HEX_COVARIATES/SOURCE_STRATIFIED_COVARIATE_TESTS.csv`
- `03_HEX_COVARIATES/ACCESSIBILITY_ENVIRONMENT_COVARIATE_SUMMARY.json`
- `04_MAPS/SYRIA_GBIF_10KM_HEX_OSM_ROAD_DENSITY.png`
- `04_MAPS/SYRIA_GBIF_10KM_HEX_WORLDPOP_DENSITY.png`

## 6. Limitations and next gate

This phase adds only two contextual covariates. Land-cover composition (e.g. ESA WorldCover) and terrain (e.g. Copernicus DEM) remain pending. No composite accessibility score or priority survey ranking is produced yet.

Next steps:
1. Acquire and process ESA WorldCover 2021 v200 for the Syria boundary; aggregate class proportions to each hexagon.
2. Acquire and process Copernicus DEM GLO-30; aggregate elevation and terrain metrics.
3. Revisit source-specific and taxonomic sampling patterns with spatially explicit models and appropriate spatial validation.
4. Consider temporal alignment: the occurrence archive spans many decades, whereas WorldPop is a 2020 surface and OSM snapshot is November 2026.
5. Only after these steps, propose transparent monitoring-priority indicators with uncertainty and clear non-absence language.
