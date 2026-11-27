# Final Evidence Synthesis — Syria Pilot

**Project:** Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan  
**Phase:** 69  
**Status:** PASS_WITH_SCOPE_LIMITATIONS  
**Synthesis date:** 26 November 2026

## Executive finding

The project has produced a substantial, reproducible **Syria-only observation-coverage and desktop monitoring-design assessment**. It has not yet produced a harmonised Syria–Jordan comparison. The Syria evidence is sufficient to close a national pilot synthesis, but not to claim a complete two-country biodiversity-gap study, unbiased species-richness surface, ecological priority ranking, or field-validated site plan.

## 1. Data and geographic validation

The Syria GBIF archive is download 0018211-261118162104854 (DOI: https://doi.org/10.15468/dl.db66ec) and contains 171,706 archive rows. The country polygon audit tested 98,792 coordinate-bearing rows: 78,047 fell inside the Natural Earth Syria polygon and 20,745 fell outside. The 78,047 in-country records form the established analytical subset. This is a geographic screening result, not a guarantee of positional accuracy.

The analytical grid contains 2,289 hexagons at 10 km scale in EPSG:6933. Of these, 1,237 cells (54.04%) contain at least one record and 1,052 (45.96%) contain none. The corresponding grid footprint is 102,294.06 km² in cells with records and 83,645.54 km² in cells without records. A cell with one record is counted as represented in this binary footprint; it is not thereby adequately surveyed.

## 2. Source bias and spatial modelling

The top ten GBIF datasets contribute 81.493% of the analytical records; the top four contribute 53.29%. The four largest datasets represent different collection processes (crop-wild-relative distribution data, iNaturalist, SINGER and eBird), so pooled counts are not a uniform sampling process.

Five-fold spatially blocked validation used 50 km blocks. For all-record counts, out-of-fold R² was 0.059; residual Moran's I was 0.1162 (499-permutation p=0.002). These diagnostics show that accessibility/environmental predictors explain only limited cell-level variation and leave spatial structure in the residuals. A spatial residual-kernel correction was tested and rejected because MAE worsened from 32.65 to 39.33 and Poisson deviance also worsened. No corrected record surface is used in this synthesis.

## 3. Environmental representation

Across the 23 observed land-cover/elevation combinations, the broadest gap by area occurs in cells dominated by bare/sparse vegetation: 37.53% area coverage, with approximately 62,939 km² of that stratum in cells without GBIF records. The lower-middle elevation band has the lowest area coverage (48.45%) and approximately 23,984 km² without records.

These are raw occurrence-record footprint summaries, not effort-corrected survey estimates. WorldCover's dominant class simplifies mixed 10 km cells, and the environmental layers are temporally mismatched with a multi-decadal occurrence archive.

## 4. Metadata limitations

Among the 78,047 in-country records:
- coordinate uncertainty is not reported for 65,879 records (84.409%);
- event year is missing for 22,108 (28.327%);
- recorder is missing for 44,313 (56.777%);
- sampling protocol is missing for 77,058 (98.733%).

Missing uncertainty is unknown, not zero. These gaps restrict positional filtering, temporal trend analysis and reconstruction of sampling effort. The low proportion of GBIF geospatial-issue flags is not a substitute for independent coordinate validation.

## 5. Syria monitoring-design output

Phase 13 created 30 primary and 27 reserve candidate cells across 23 observed environmental strata. Phases 16–17 added desktop satellite screening; usable Sentinel-2 chips were extracted for all 57 candidates. Phase 18 integrated all 57 candidates into one CSV and GeoPackage and passed its recorded QA (57 rows/features, all satellite metrics matched, no manifest hash failures).

The integrated screening includes 19 candidate cells with no GBIF records. This is an observation-coverage flag only. The Phase 18 summary reports a median valid spectral-pixel fraction of 100%. NDVI/NDWI are surface screening indicators, not habitat suitability or ecological condition.

**No candidate is field-approved.** All 57 remain NOT_APPROVED; permissions and safety are UNKNOWN. The project has no documented field deployment, protocol-completed non-detection, or expert field validation. No composite priority score or habitat-suitability model was produced.

## 6. Taxonomic and historical evidence

Later phases add taxonomic reconciliation, candidate-level taxon linkage, literature discovery and historical specimen/locality investigation. These provide evidence queues and provenance context, not verified current occupancy or comprehensive ecological profiles. Manual taxonomic decisions and expert ecological verification remain incomplete.

The six MCZ Entomology records carrying the locality text “Bahr Ataibe 135-c” remain a separate unresolved archival question. Phase 67 records submission of an enquiry to the museum; recipient inbox delivery and a reply have not been verified. This pending response does not prevent closure of the Syria observation-coverage synthesis.

## 7. Jordan and the two-country scope

The Phase 01 discovery snapshot reported 226,610 Jordan GBIF records and 193,440 with coordinates. Those are live API discovery counts, not a downloaded, validated analytical dataset. The inventory found no Jordan bulk-download DOI, in-country cleaned subset, harmonised 10 km grid, source-bias model or integrated candidate screening. Therefore, no comparative Syria–Jordan results are claimed.

The project should be described at this stage as a **Syria pilot with a Jordan acquisition/analysis workstream pending**. To complete the original two-country scope, Jordan requires a reproducible archive/download, boundary validation, equivalent QA, the same spatial and environmental analyses, and a harmonised regional synthesis.

## 8. Reproducibility and outputs

- Final candidate register: 01_FINAL_TABLES/SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv
- Evidence status matrix: 01_FINAL_TABLES/FINAL_EVIDENCE_STATUS_MATRIX.csv
- Input provenance and SHA-256 register: 01_FINAL_TABLES/FINAL_SYNTHESIS_INPUT_PROVENANCE.csv
- Machine-readable summary: 03_REPORTS/SYRIA_FINAL_EVIDENCE_SUMMARY.json
- Spatial candidate layer remains in Phase 18: SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg

All source inputs are referenced with SHA-256 values. The Phase 18 source QA is retained and no upstream files were edited.

## Overall conclusion

The defensible result is a national-scale, source-aware map and assessment of **where GBIF observations are documented in Syria, how uneven and metadata-limited that record footprint is, and how 57 desktop monitoring candidates can be screened across environmental strata**. It is not a census of biodiversity, a validated priority ranking, proof of species absence, or field-authorised plan. The Syria pilot synthesis is ready for atlas/report packaging; the two-country project remains incomplete until Jordan is processed equivalently.
