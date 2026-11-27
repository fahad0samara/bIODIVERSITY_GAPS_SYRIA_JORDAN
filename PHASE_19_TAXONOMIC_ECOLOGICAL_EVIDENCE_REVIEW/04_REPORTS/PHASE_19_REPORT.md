# Phase 19 — Taxonomic and ecological evidence review

**Status:** TAXONOMIC_METADATA_AUDIT_COMPLETE; SPECIES ECOLOGICAL VALIDATION NOT PERFORMED

## Scope
A reproducible review of the established Syria coordinate-filtered GBIF occurrence subset and the 57-candidate taxonomic-context fields from Phase 18. No source occurrence data or previous phase outputs were edited.

## Core counts
- Raw input rows: 78,047
- Unique GBIF occurrence IDs: 78,047
- Duplicate GBIF ID rows removed for analysis: 0
- Unique species-level taxon keys: 5,796
- Candidate cells carried forward: 57 (unique IDs: 57)

## Taxonomic metadata completeness
- Missing scientific name: 0.0% of records
- Missing species key: 6.0476%
- Missing accepted taxon key: 0.0%
- Missing family: 0.8674%
- Records with a taxonomic issue flag: 38.8971%
- Records with a populated IUCN category field: 99.3709% (this includes NE = Not Evaluated).
- Records with a category other than NE or blank: 35.945%.
- Category breakdown (occurrence records): NE: 49,502, LC: 25,107, DD: 941, NT: 796, EN: 608, NOT_RECORDED: 491, VU: 464, CR: 138

## Interpretation guardrails
1. GBIF accepted-name and taxon-key fields are supplied metadata, not independent taxonomic adjudication.
2. NE means Not Evaluated. Empty values are not supplied. Neither state means Least Concern or demonstrates that a taxon is unthreatened. These are GBIF occurrence-level fields, not independently validated current Red List assessments.
3. Taxonomic record counts are not abundance, population size, occupancy, or local biodiversity richness.
4. Candidate-level taxonomic breadth is inherited from Phase 18 cell summaries; this phase does not claim a verified species list for each candidate.
5. No species ecology, habitat preference, endemicity, invasiveness, conservation status, or geographic range was independently checked against authoritative sources.
6. No ecological priority ranking or field authorisation is produced.

## Decision
This metadata audit may guide a later evidence-validation queue. Ecological interpretation and conservation-priority assessment remain pending independent authoritative review.
