# Phase 14 — Standardised Field Protocol Framework

**Status: DRAFT FOR EXPERT REVIEW — NOT FIELD AUTHORISATION.**

Phase 14 converts the Phase 13 candidate-site frame into a modular, auditable protocol. It does not prescribe one universal method.

## Phase 13 input
- 57 candidate records (30 primary; 27 reserve).
- 11 Phase 13 manifest entries verified before processing.

## Outputs
- 01_PROTOCOL/PHASE14_FIELD_PROTOCOL_DRAFT.md
- 01_PROTOCOL/TAXONOMIC_MODULE_CATALOGUE.csv
- 01_PROTOCOL/REPEAT_VISIT_SCHEDULE.csv
- 01_PROTOCOL/CORE_DATA_RULES.csv
- 02_FIELD_FORMS/FIELD_VISIT_LOG_TEMPLATE.csv
- 02_FIELD_FORMS/OBSERVATION_RECORD_TEMPLATE.csv
- 02_FIELD_FORMS/SITE_RECONNAISSANCE_TEMPLATE.csv
- 02_FIELD_FORMS/PROTOCOL_DEVIATION_LOG_TEMPLATE.csv
- 03_QA/CANDIDATE_PRE_FIELD_SCREENING.csv

## QA finding
16 candidates have polygons smaller than 50% of the nominal 86.60 km2 hex area and are flagged for geometry review. Clipped edge cells must not be treated as normal-sized sampling units. All candidates remain pending field review.

## Safeguards
A non-detection is valid only after a defined protocol is completed. GBIF no-record cells do not establish species absence. GBIF density is not abundance or unbiased richness. Methods, effort and season must be stored at visit level.

## Decisions before deployment
Target taxa; taxon-specific SOP and effort; seasonal windows; replication; observer training; sample size and budget; permits, safety and access; data custody and sensitive-record policy.

## Next gate
Expert review, small pilot, observer calibration, protocol revision, then explicit field-deployment approval.
