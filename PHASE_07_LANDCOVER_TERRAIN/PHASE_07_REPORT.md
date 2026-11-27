# Phase 07 — Full-Country Land-Cover and Terrain Context for Syria

**Status:** FULL_COUNTRY_COVARIATES_BUILT_WITH_100M_DERIVATIVE_QUALIFICATIONS  
**Date:** 2026-11-26  
**Area:** Entire Syria polygon from the project's Natural Earth 10m Admin 0 boundary.
**Hex grid:** 2,289 cells; 10 km across-flats; EPSG:6933.

## 1. Scope correction and audit trail

An initial trial used only four ESA WorldCover tiles and six Copernicus DEM tiles around the south-western study-area extent. That trial did not cover the whole country and is explicitly superseded for country-wide interpretation. Its files were retained as partial test outputs; no prior phase data were overwritten.

The corrected full-Syria extent is:
- WGS84 bounds: 35.72339929, 32.31304169, 42.37718551, 37.32490631.
- ESA WorldCover 2021 v200: 8 intersecting 3° tiles.
- Copernicus DEM GLO-30: 34 intersecting 1° tiles.
- All 34 DEM tiles were read successfully.
- Only the required study-area windows were accessed from public Cloud-Optimized GeoTIFFs via HTTP range reads. The local outputs are clipped/resampled derivatives, not full global/source tile copies.

## 2. ESA WorldCover 2021 v200

- Native source resolution: 10 m.
- Processing grid: 100 m equal-area, nearest-neighbour resampling.
- Valid 100 m pixels inside the hex grid: 18,593,982.
- Hexagons with land-cover data: 2,288 of 2,289.
- DOI: 10.5281/zenodo.7254221.
- License: CC BY 4.0.
- Attribution required: © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.

Approximate class shares from the 100 m equal-area derivative:
- Bare/sparse vegetation: 51.25%.
- Cropland: 26.30%.
- Grassland: 17.29%.
- Tree cover: 1.99%.
- Built-up: 1.57%.
- Shrubland: 0.84%.
- Permanent water: 0.73%.
- Herbaceous wetland: 0.02%.
- Snow/ice, mangroves and moss/lichen: 0 pixels in this derivative.

These are proportions of resampled 100 m pixels, not native 10 m pixel statistics. They are suitable for broad hexagon-level environmental context only.

## 3. Copernicus DEM GLO-30

- Native source: approximately 30 m digital surface model (DSM).
- 34 intersecting tiles accessed successfully.
- Processing grid: 100 m equal-area; bilinear resampling.
- Valid pixels inside hex grid: 18,593,982.
- Hexagons with DEM data: 2,288 of 2,289.
- Elevation range in derivative: -66.60 m to 2,804.55 m.
- Median across-hex mean elevation: 446.83 m.
- Median across-hex mean slope: 0.93 degrees.

Copernicus DEM is a DSM, not a bare-earth terrain model. Slope is an approximate derivative calculated on the 100 m resampled surface; it should not be presented as a native 30 m slope product.

## 4. Exploratory land-cover and terrain associations

Selected unadjusted Spearman rank correlations with total GBIF record counts across 2,288 cells:
- Built-up proportion: rho = 0.657.
- Tree-cover proportion: rho = 0.626.
- Cropland proportion: rho = 0.370.
- Grassland proportion: rho = 0.358.
- Bare/sparse vegetation proportion: rho = -0.523.
- Mean elevation: rho = 0.044.
- Mean slope: rho = 0.404.

The association patterns differ when observation and specimen/material records are separated. This reinforces that pooled occurrence counts combine different sampling and data-creation processes.

These are exploratory bivariate associations only. Spatial autocorrelation, source-specific sampling design, taxonomic composition, temporal mismatch and confounding remain unadjusted. Nominal p-values are not confirmatory and no causal inference or sampling-effort correction is claimed.

## 5. Integrated output

The full-country land-cover and terrain covariates were joined to the Phase 06 accessibility/population covariates and the Phase 04 occurrence coverage metrics.

Main output:
- `03_HEX_ENVIRONMENT/SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg`
- `03_HEX_ENVIRONMENT/SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv`
- `03_HEX_ENVIRONMENT/SYRIA_FULL_WORLDCOVER_2021_100M_EQUALAREA.tif`
- `03_HEX_ENVIRONMENT/SYRIA_FULL_COPERNICUS_DEM_GLO30_100M_EQUALAREA.tif`
- `03_HEX_ENVIRONMENT/FULL_SYRIA_LANDCOVER_TERRAIN_SUMMARY.json`
- `03_HEX_ENVIRONMENT/LANDCOVER_TERRAIN_ASSOCIATIONS.csv`

Maps:
- `04_MAPS/SYRIA_FULL_WORLDCOVER_DOMINANT_CLASS.png`
- `04_MAPS/SYRIA_FULL_DEM_MEAN_ELEVATION.png`
- `04_MAPS/SYRIA_FULL_DEM_MEAN_SLOPE.png`

## 6. Interpretation and next gate

Environmental context is now available at the same hexagon scale as GBIF coverage. This does not mean the project has a corrected biodiversity surface. Population is a 2020 modelled surface, OSM roads are a 2026 mapped network snapshot, WorldCover represents 2021, DEM represents older elevation acquisitions, and GBIF records span multiple decades.

Next analytical phase should:
1. combine source/dataset strata with accessibility and environmental covariates;
2. test spatial autocorrelation and spatially blocked validation;
3. distinguish sampling gaps from environmental representation gaps;
4. avoid interpreting no-record cells as species absence;
5. only then develop a transparent, uncertainty-aware field-monitoring priority index.
