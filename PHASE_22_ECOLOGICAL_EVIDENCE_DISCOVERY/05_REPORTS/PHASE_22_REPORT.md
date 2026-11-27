# Phase 22 — Ecological Evidence Discovery and Regional Source Framework

## Status
PARTIAL_EVIDENCE_DISCOVERY_ONLY

## Purpose
Build a reproducible discovery workflow for ecological, distributional and conservation evidence without converting occurrence counts or unverified GBIF category strings into ecological conclusions.

## Taxonomic scope
- COL XR taxa carried forward: 2,262
- Species-rank taxa: 1,919
- Non-direct COL XR matches placed in taxonomic review queue: 270
- Focal species selected for bounded literature discovery: 40
- Focal taxa carrying unverified CR/EN/VU/NT/DD GBIF field leads: 40

## Literature discovery
OpenAlex broad full-text queries attempted: 40; successful: 40; failed: 0. Refined title-field queries attempted: 40; successful: 40; failed: 0. Broad full-text discovery returned 77 candidate records (40/40 queries successful). A second, more restrictive title-field search returned 156 candidates across 40/40 successful queries; 154 records contain the literal canonical scientific name in the title, covering 40 focal taxa. Title matches are still discovery leads only: they have not been read or screened for taxonomic identity, geography, methods, or ecological relevance. They have not been read or screened for taxonomic identity, Syria/Jordan/Levant relevance, methods, or trait validity. No habitat/diet/reproduction/range trait is independently verified by this phase.

## Source framework
A taxon-group source matrix maps plants, birds, mammals, reptiles, amphibians, fishes, aquatic invertebrates, fungi, spiders, and other arthropods to relevant specialist taxonomic or ecological resources. The matrix records limitations and directs reviewers to primary references. IUCN API and spatial data are not queried/downloaded in this phase; API access requires a token and spatial data use has specific conditions.

## Priority-score interpretation
The literature-discovery score orders review effort only. It uses site-count and occurrence-record coverage plus GBIF conservation-category strings as unverified leads. It is not a biodiversity, rarity, extinction-risk, habitat-suitability, or field-site priority score.

## Integrity
Phase 20 manifest: 11 entries before and after; failures 0 / 0.
Phase 21 manifest: 12 entries before and after; failures 0 / 0.
