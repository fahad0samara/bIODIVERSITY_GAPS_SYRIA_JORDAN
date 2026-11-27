# Phase 03 — Syria In-Country GBIF Record Profile

**Status:** PROFILE_COMPLETE_WITH_SIGNIFICANT_METADATA_AND_SOURCE_BIAS_LIMITATIONS  
**Date:** 2026-11-26  
**Input:** 78,047 coordinate-bearing GBIF records passing the Phase 02 Natural Earth Syria point-in-polygon screen.

## 1. Record and taxonomic profile

- Records profiled: 78,047.
- Unique GBIF IDs: 78,047; duplicate GBIF ID rows: 0.
- Unique dataset keys: 274.
- Dataset XML files in the source archive: 802.
- EML metadata resolved for all 274 dataset keys represented inside Syria.
- Unique taxon keys represented: 7,066.
- Unique species keys represented: 5,428.
- Unique species names represented: 5,415.
- Species name missing: 4,720 records.
- These are represented record/taxon counts, not a validated estimate of true species richness.

Kingdom composition by occurrence records:
- Plantae: 46,149 (59.1%).
- Animalia: 30,532 (39.1%).
- Fungi: 837 (1.1%).
- Incertae sedis: 491.
- Protozoa: 16; Bacteria: 14; Chromista: 6; Viruses: 2.

## 2. Temporal completeness

- Recorded year range: 1754–2026.
- Missing year: 22,108 records (28.3%).
- Missing eventDate: 21,939 records (28.1%).

The long historical range and large missing-date fraction require temporal analyses to use explicit date-validity rules and to distinguish collection date from publication or ingestion date.

## 3. Source concentration and dataset metadata

- 274 distinct dataset keys are represented inside Syria.
- The top 10 dataset keys account for 81.493% of in-country records.
- The top 20 dataset keys account for 91.695%.
- Four largest source datasets alone contribute 41,591 records (53.3%):
  - Crop Wild Relatives distribution dataset: 13,706.
  - iNaturalist Research-grade Observations: 12,381.
  - SINGER genetic-resources information network: 8,927.
  - eBird Observation Dataset: 6,577.
- Dataset names were missing in the occurrence table for 46,935 records; all 274 represented dataset keys were successfully enriched from the archive's EML dataset metadata. The original raw occurrence table was not edited.

This concentration means that apparent spatial, taxonomic and temporal patterns may be driven by a small number of major data providers and dataset designs. Some sources are observation platforms, while others represent collections, germplasm or curated distribution datasets. Their records should not be treated as one homogeneous sampling process.

## 4. Recorder and coordinate uncertainty

- Missing recordedBy: 44,313 records (56.8%).
- Missing coordinateUncertaintyInMeters: 65,879 records (84.4%).
- Positive reported coordinate uncertainty: 12,168 records.
- Median reported non-negative uncertainty: 250 m.
- 90th percentile: 25,143 m.
- 95th percentile: approximately 32,891 m.
- Unique coordinate pairs after rounding to five decimal places: 26,289.
- Records at coordinate pairs repeated more than once: 57,846.

Repeated coordinates may arise from sampling protocols, institutional centroids, grid-based generalisation, georeferencing or genuine shared sites. They are a diagnostic for further bias analysis, not proof of observer bias on their own.

## 5. Implications for the biodiversity-gap study

1. Do not equate occurrence density with species abundance, population size, or true biodiversity richness.
2. Model and report source/dataset effects explicitly; the top 10 datasets dominate the record pool.
3. Separate observation-platform records, specimen records, germplasm/distribution records, tracking data and other record types before interpreting ecological patterns.
4. Treat the large missing recorder and coordinate-uncertainty fractions as explicit data-quality limitations.
5. Use year and eventDate completeness rules before temporal trend analysis.
6. Preserve the outside-polygon review set and raw archive. Do not discard cross-border records from the raw source.
7. A country-filtered spatial dataset is not yet a bias-corrected biodiversity dataset.

## 6. Outputs

- `01_PROFILE/SYRIA_IN_COUNTRY_RECORD_PROFILE.json`
- `01_PROFILE/SYRIA_RECORD_PROFILE_REPORT.md`
- `01_PROFILE/ENRICHED_DATASET_SOURCE_PROFILE.csv`
- `01_PROFILE/DATASET_METADATA_ENRICHMENT_SUMMARY.json`
- `01_PROFILE/TOP_DATASET_KEYS_SYRIA.csv`
- `01_PROFILE/TOP_DATASETS_SYRIA.csv`
- Per-field taxonomy, basis-of-record, license, publishing-country and IUCN profiles.
- `01_PROFILE/ISSUE_FLAG_PROFILE.csv`
- `01_PROFILE/REPEATED_COORDINATE_PAIRS_5DP.csv`

## 7. Next gate

Before spatial gap mapping, complete a source-stratified sampling-bias assessment and coordinate-quality review. Candidate next analyses: dataset contribution by year and spatial grid, observation-versus-specimen contrasts, uncertainty thresholds, repeated-coordinate hotspots, and taxonomic completeness. Do not produce a single unqualified biodiversity-richness surface from the pooled records.
