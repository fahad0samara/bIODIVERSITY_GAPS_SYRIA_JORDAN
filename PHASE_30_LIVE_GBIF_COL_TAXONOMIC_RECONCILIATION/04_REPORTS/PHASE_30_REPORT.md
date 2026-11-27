# Phase 30 — Live GBIF and Catalogue of Life XR Reconciliation

Status: PASS_WITH_SCOPE_LIMITATIONS

Completed UTC: 2026-11-26T10:39:25.823396+00:00

Source rows: 30; unique scientific names: 29; live API requests: 58; failures: 0.

Upstream manifests verified: 9; files checked: 92; integrity failures: 0.

## COL XR decisions
- COL_XR_EXACT_ACCEPTED_MATCH: 22
- COL_XR_SYNONYM_REQUIRES_ACCEPTED_CONCEPT_REVIEW: 5
- COL_XR_VARIANT_OR_HIGHER_RANK_REVIEW: 2

## Comparison of taxonomic status and accepted concepts
- SAME_ACCEPTED_CANONICAL_NAME_AND_STATUS: 23
- SAME_CANONICAL_NAME_BUT_STATUS_DIFFERENCE: 2
- SAME_SYNONYM_TARGET_AND_STATUS: 4

Unique names requiring review: 8. The 30-row source-scope crosswalk preserves country/source context, including the repeated Hyla savignyi row.

## Key review cases
- Laudakia stellio: COL XR accepted; GBIF Backbone synonym (accepted target Stellagama stellio).
- Pelophylax bedriagae: COL XR synonym to Pelophylax ridibundus; GBIF Backbone retains it as accepted.
- Cyrtopodion scaber: both services return Cyrtopodion scabrum as a variant match; manual confirmation required.
- Trapelus pallidus: both services return genus-level Trapelus only; no species-level match.
- Eumeces schneideri: both services treat the queried name as a synonym and return Eumeces schneiderii as accepted usage.
- Coluber nummifer: both services return synonym usage linked to Hemorrhois nummifer.
- Triturus vittatus: both services return synonym usage linked to Ommatotriton vittatus.
- Pseudepidalea viridis: both services return synonym usage linked to Bufotes viridis.

## Limitations
- Different usage keys are expected across different checklist datasets and do not by themselves imply conflict.
- Taxonomic name matching is not specimen-level identification or verification of historical source localities.
- GBIF occurrence/site links do not prove present occupancy, abundance, or population status.
- No previous phase outputs, raw occurrence records, or candidate-site links were modified.
- Variant, higher-rank, synonym, or cross-taxonomy status differences remain explicit for review.
