# Phase 20 — Site-level taxonomic linkage

**Status:** SPATIAL_LINKAGE_COMPLETE; ECOLOGICAL_OCCUPANCY_NOT_ESTABLISHED

## Method
The Syria coordinate-filtered GBIF occurrence subset was deduplicated by gbifID, converted from WGS84 to the candidate polygon CRS (EPSG:6933), and spatially joined to the 57 candidate polygons using point–polygon intersects. Each candidate–taxon pair is summarized using accepted taxon key, species key, taxon key, then scientific-name fallback. This is a database-record linkage, not a field survey.

## Results
- Input occurrence rows with valid coordinates: 78,047
- Candidate polygons: 57
- Occurrence–polygon links: 8,495
- Unique occurrence IDs linked: 8,495
- Candidate–taxon pairs: 3,396
- Candidate polygons with at least one intersecting GBIF record: 38
- Candidate polygons with no intersecting GBIF record: 19
- Occurrences intersecting multiple candidate polygons (boundary cases): 0

## Interpretation
A matched point means only that the published GBIF coordinate intersects the candidate polygon. Coordinate uncertainty, georeferencing, taxonomic identification, historical date, and spatial boundary effects may affect interpretation. Zero matched points does not mean species absence. A matched point does not demonstrate current presence or breeding. Counts are records, not abundance.

## Taxonomic confidence
Metadata tiers describe completeness of GBIF fields only. HIGH_METADATA_ONLY is not an independent taxonomic verification. IUCN fields are not independently checked; NE is Not Evaluated, and blank is not supplied.

## Outputs
- 01_SPATIAL_LINKAGE/GBIF_OCCURRENCES_LINKED_TO_CANDIDATE_POLYGONS.csv
- 01_SPATIAL_LINKAGE/PHASE20_CANDIDATE_LINKAGE_SUMMARY.csv
- 02_SITE_TAXA/PHASE20_SPECIES_EVIDENCE_BY_CANDIDATE.csv
- 03_QUALITY_FLAGS/PHASE20_TAXONOMIC_REVIEW_FLAGS.csv
- 04_REPORTS/PHASE20_SUMMARY.json

No ecological suitability score, conservation priority ranking, or field authorisation is produced.
