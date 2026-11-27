# Phase 12 — Monitoring Design Framework
## Purpose
A transparent framework for designing future field monitoring from completed Syria-only coverage and bias diagnostics. This phase does not issue a validated field-priority ranking.
## Basis
2,289 10-km hexagons and 78,047 records in the established analytical subset. Inputs: Phases 06, 07, 09, 10 and 11.
## Separate dimensions
- Environmental representation: cells with no GBIF records and their land-cover/elevation context. No records do not prove species absence.
- Dataset concentration: dominant and top-four dataset shares.
- Temporal metadata: event-year missingness and record-year composition; not a standardized effort trend.
- Coordinate metadata: missing uncertainty is unknown precision, distinct from known uncertainty thresholds.
- Taxonomic documentation: unique species keys are documented breadth, not true richness.
- Accessibility: mapped road density and population are logistical context, not safety, permission or ecological value.
## Scenario tests
Three weighting scenarios compare sensitivity of exploratory cell ordering. They are unvalidated and not operational priorities. No final composite score is endorsed.
## Outputs
01_DIMENSIONAL_METRICS/SYRIA_HEX_MONITORING_DIMENSIONS.csv
02_SCENARIO_TESTS/EXPLORATORY_SCENARIO_RANKS_NOT_FINAL_PRIORITIES.csv
02_SCENARIO_TESTS/SCENARIO_SENSITIVITY_SUMMARY.json
02_SCENARIO_TESTS/SCENARIO_RANK_SPEARMAN_CORRELATION.csv
03_MAPS/ six independent diagnostic maps (if geometry processing succeeds)
04_REPORTS/PHASE12_SUMMARY.json
## Limitations
Syria-only 78,047-record subset; Jordan bulk acquisition pending. Survey effort, detectability, seasonality, field safety, permits and expert validation are not fully represented. This is a planning framework, not a final allocation or ecological priority map.
