# Phase 21 â€” Species Ecological Evidence and Conservation Context

## Status
PASS_WITH_TAXONOMIC_AND_IUCN_LIMITATIONS

## Method
Deduplicated Phase 20 siteâ€“taxon evidence by source taxon key and reconciled each unique source name against Catalogue of Life eXtended Release through the GBIF Species API v2. COL XR checklist key: 7ddf754f-d193-4cc9-b351-99906754a03b. Match results are linked back to all siteâ€“taxon rows.

## Results
- Source siteâ€“taxon rows: 3,396
- Unique source taxon keys: 2,262
- Siteâ€“taxon rows with reconciliation: 3,396
- COL XR match status counts: {"MATCHED": 1992, "REVIEW_MATCH": 200, "SYNONYM_MATCH_REVIEW": 66, "NO_MATCH": 4}
- Taxonomic review queue: 270 taxa
- Independently verified IUCN assessments: 0

## Ecological evidence scope
This phase does not yet verify habitat associations, diet/trophic roles, reproductive ecology, or regional distribution for the taxa. These fields are explicitly marked NOT_ASSESSED_IN_PHASE21 in the conservation queue and require a dedicated follow-on evidence review.

## IUCN limitation
The IUCN Red List API requires a registered API key. No key was available or used. GBIF occurrence fields with IUCN-like codes are retained as unverified leads, not current assessments. NE means Not Evaluated in the category vocabulary; blank means no value supplied.

## Interpretation limits
COL XR matching is nomenclatural reconciliation, not expert validation. Fuzzy, higher-rank, synonym, unmatched, and API-error results require review. Historical GBIF points intersecting candidate polygons do not establish current occupancy, abundance, habitat use, breeding, or field detection. Zero linked points do not establish absence. No site is field-approved by this phase.

## Source register
The source register records the GBIF COL XR matching endpoint, the GBIF taxonomy interpretation documentation, and the IUCN API access limitation.

## Integrity
Phase 20 manifest verified before and after processing: 11 entries; failures before=0, after=0. Phase 20 files remained byte-identical.
