# Phase 33 — Evidence-to-Site Validation Audit

Status: PASS_WITH_SCOPE_LIMITATIONS
Completed UTC: 2026-11-26T10:52:33.352340+00:00

## Scope
Audited all 57 candidate sites against Phase13 candidate metadata, Phase18 integrated screening, Phase20 GBIF point-in-polygon linkage and occurrence metadata, Phase24 source claims, Phase29 source-taxon/site links, Phase31 country-scope guardrails, and Phase32 pending taxonomic decisions.

## Main counts
- Candidate sites: 57
- Phase20 occurrence-to-polygon rows: 8495
- Unique GBIF IDs: 8495
- Phase29 source-taxon/site link rows: 32
- Phase24 source-level claims: 15
- Contextual source-claim/site rows: 33
- Upstream manifest files verified: 83

## Occurrence metadata audit
- phase20_occurrence_link_rows: 8495
- unique_gbif_ids: 8495
- gbif_ids_linked_to_multiple_candidate_polygons: 0
- rows_with_missing_year: 3186
- rows_with_missing_coordinate_uncertainty: 7285
- rows_with_taxonomic_issue: 2103
- rows_not_species_or_subspecies_rank: 695
- rows_with_missing_dataset_name: 6281
- rows_with_generic_or_missing_basis_of_record: 3064
- rows_marked_multi_candidate_boundary: 0
- distinct_candidate_sites_with_gbif_links: 38
- phase24_claims: 15
- phase29_taxon_site_links: 32
- phase32_taxa_pending_author_decision: 8

## Interpretation boundaries
- A source claim was associated with a site only through an exact Phase29 source_id and source-taxon/site link. The claim itself remains source-level and is not presumed to describe every linked taxon.
- GBIF records intersecting a candidate polygon are occurrence evidence in the polygon, not proof of historical source-site location or current occupancy.
- Occurrence counts are not abundance, population size, species richness, or conservation value.
- Phase20 extract does not contain decimal coordinates; spatial linkage geometry could not be independently recomputed here.
- Phase32 author decisions remain pending; this audit makes no taxonomic or site-link changes.

## Recommended handling
Treat the 57-site ledger as an evidence traceability and metadata-quality audit. Before field selection, require separate checks of source full text, record-level coordinates and uncertainty, access permission, safety, and local expert review. No site is field-authorised by this phase.
