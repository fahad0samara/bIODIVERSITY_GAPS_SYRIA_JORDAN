# Phase 08 — Spatially Blocked Sampling-Pattern Models for Syria

**Status:** EXPLORATORY_SPATIAL_CV_COMPLETE_WITH_RESIDUAL_SPATIAL_STRUCTURE  
**Date:** 2026-11-26  
**Input:** 2,289 Syria hexagons with GBIF record counts and Phase 06–07 accessibility/environment covariates.

## 1. Purpose

Test how much of the observed spatial distribution of GBIF records is statistically predictable from mapped roads, modelled population density, land cover, elevation and slope. The response is the number of records, not species richness or abundance.

## 2. Model design

- Estimator: HistGradientBoostingRegressor with Poisson loss.
- Validation: five-fold GroupKFold using 50 km equal-area spatial blocks.
- Spatial blocks: 96.
- Fold sizes: 457–458 held-out hexagons.
- Missing covariates: median imputation fitted only on each training fold.
- Predictor set: log-transformed road density and WorldPop density; WorldCover class proportions (selected classes); mean elevation, elevation variability and mean slope.
- Targets fitted separately:
  1. all GBIF records;
  2. human/machine observation records;
  3. specimen/material records;
  4. generic/other occurrence records.
- Baseline: training-fold mean count.
- Residual diagnostic: Moran's I with symmetric 8-nearest-neighbour weights and 499 permutations, using out-of-fold residuals.

## 3. Spatially blocked out-of-fold results

| Target | Model MAE | Mean-baseline MAE | Model Poisson deviance | Baseline deviance | OOF R² |
|---|---:|---:|---:|---:|---:|
| All records | 32.65 | 50.51 | 94.65 | 136.19 | 0.059 |
| Human/machine observations | 15.09 | 23.98 | 80.54 | 84.88 | approximately 0.000 |
| Specimen/material records | 8.27 | 11.91 | 26.59 | 35.84 | 0.026 |
| Generic/other occurrence records | 11.38 | 18.83 | 26.85 | 49.13 | 0.177 |

The covariate model improves MAE over the training-mean baseline for all four targets, but out-of-fold R² is low. Predictive skill is therefore limited, especially for the observation-only target.

## 4. Residual spatial autocorrelation

Out-of-fold residual Moran's I:
- All records: I = 0.1162; permutation p = 0.002.
- Human/machine observations: I = 0.0857; p = 0.002.
- Specimen/material records: I = 0.0501; p = 0.002.
- Generic/other occurrence records: I = 0.1279; p = 0.002.

These results indicate that positive spatial structure remains in model errors after accounting for the included accessibility and environmental covariates. The 499-permutation p-values have a minimum attainable value of 0.002 and are diagnostic, not final inferential tests.

## 5. Interpretation

1. Roads, population and environmental context explain some broad spatial variation in GBIF record intensity, but they do not explain most cell-level variation.
2. The different performance across record types confirms that pooling observations, specimens and generic occurrence records obscures different data-generation processes.
3. Significant residual spatial autocorrelation means a simple environmental/accessibility model is inadequate.
4. Residual hotspots indicate locations with more or fewer records than this model expects. They are not biodiversity-richness hotspots or confirmed survey gaps.
5. No record-count correction, species-richness model, absence inference, or field-priority ranking is produced in this phase.

## 6. Outputs

- `02_SPATIAL_CV/SPATIAL_BLOCKED_MODEL_METRICS.csv`
- `02_SPATIAL_CV/SPATIAL_BLOCKED_MODEL_SUMMARY.json`
- `02_SPATIAL_CV/SPATIAL_BLOCKED_OOF_PREDICTIONS.csv`
- `03_RESIDUAL_DIAGNOSTICS/SPATIAL_BIAS_OOF_RESIDUALS.gpkg`
- `04_MAPS/SYRIA_SPATIAL_BLOCKED_GBIF_RECORD_RESIDUALS.png`

## 7. Next analytical gate

Before building a field-monitoring priority index:
- identify source/dataset-level effects and dataset-year coverage;
- add a spatial random effect or another explicit spatial model, then repeat spatially blocked validation;
- test robustness to alternative hexagon sizes, road definitions and covariate resolutions;
- evaluate sensitivity to dominant datasets and remove/stratify curated distribution and germplasm records where scientifically appropriate;
- distinguish observation coverage gaps from environmental representation gaps;
- seek independent field-effort/absence data if any become available, without assuming their existence.

Until those gates are passed, results remain a documented observation-coverage and sampling-process analysis only.
