# Phase 29 — Taxonomic Decision Integration and Site-Linkage Reassessment

**Status: PASS_WITH_SCOPE_LIMITATIONS**

Integrated all 30 source-taxon rows from Phase26 with the 18 external authority decisions in Phase28. Reassessed links against Phase20 taxon/site evidence using literal species_name_field matches and explicit synonym relations only.

Decision counts:
- DOCUMENTED_SYNONYM_NO_PHASE20_SITE_LINK: 1
- DOCUMENTED_SYNONYM_TO_PHASE20_ACCEPTED_NAME: 3
- EXACT_NAME_PHASE20_SITE_LINK: 9
- MANUAL_TAXONOMIC_REVIEW_REQUIRED: 3
- NAME_SUPPORTED_EXTERNALLY_BUT_NO_PHASE20_SITE_LINK: 13
- REGIONAL_SOURCE_CLAIM_REJECTED_BY_TAXONOMIC_REVISION: 1

- Integrated historical source taxa: 30
- Phase20 taxon-to-candidate link rows: 32
- Candidate polygons summarized: 57

## Interpretation safeguards
A Phase20 link means GBIF taxon records occur inside a candidate polygon. It does not mean the historical source locality was georeferenced to that polygon, that the source country applies to the candidate, or that the species currently occupies the site. Country scope is retained separately.

No fuzzy, substring, or speculative synonym matching was performed. Names requiring manual taxonomic review remain flagged. The Lacon graecus Levant reports rejected by the 2019 revision are not counted as confirmed regional source evidence.

## Integrity
Eight upstream manifests (Phases 20, 21, 22, 24, 25, 26, 27, 28) were verified before processing. No upstream files were modified.
