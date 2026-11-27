# Phase 22 — Ecological Traits and Regional Evidence Extraction

## Status
PASS_WITH_METADATA_COVERAGE_LIMITATIONS

## Method
For each taxon with a COL XR usage key, queried the GBIF Species API v2 ChecklistBank taxon info endpoint. Raw JSON responses are retained. Extracted only fields supplied by the checklist: environment categories, taxonomic group, distribution records, bibliography, measurement/fact records, synonyms and vernacular names. Results are joined to Phase 21 site–taxon evidence rows.

## Results
- Unique source taxon keys in Phase 21: 2,262
- Taxa with a COL XR usage key queried: 2,258
- API status counts: {"OK": 2258}
- Taxa with environment metadata: 469
- Taxa with distribution records: 1,220
- Distribution records: 21,193
- Bibliography records: 33,068
- Measurement/fact records: 0
- Synonym records: 35,074
- Vernacular name records: 48,025
- Site–taxon rows joined: 3,396

## Syria–Jordan distribution context
The checklist distribution export was normalized using the source locationID and locality fields. Structured country codes (ISO/TDWG) are distinguished from free-text locality descriptions. The regional table is a checklist-level taxonomic distribution assertion, not a GBIF occurrence record, a range polygon, or evidence that a species currently occupies a particular candidate hexagon. Combined regions such as Lebanon–Syria are not assigned to Syria alone.

## Interpretation limits
Environment and taxonomic group are checklist metadata categories, not detailed habitat associations, habitat suitability, or evidence of local occupancy. Distribution data are only those explicitly returned by the COL XR checklist and are not exhaustive regional range maps. Empty distribution arrays do not imply absence. Bibliography entries are candidate references and require source-level reading before ecological claims are extracted. No diet, reproductive ecology, population trend, or field-confirmed habitat use is inferred. IUCN status remains independently unverified because the Red List API requires an API key and none was used.

## Source governance
The source register distinguishes datasets queried in this phase from follow-up sources that were only identified. IUCN, POWO, BirdLife and IUCN spatial layers were not queried or downloaded for taxon-level assertions in this phase.

## Integrity
Phase 21 manifest verified before and after processing: 12 entries; failures before=0, after=0. Phase 21 files remained byte-identical.
