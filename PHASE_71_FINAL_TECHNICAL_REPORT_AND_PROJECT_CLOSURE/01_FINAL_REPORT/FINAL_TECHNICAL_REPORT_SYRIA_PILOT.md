# Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan

## Final Technical Report — Syria Pilot and Project Closure Status

**Date:** 26 November 2026

## Abstract

This report consolidates the available project evidence on the geographic distribution and metadata quality of GBIF biodiversity occurrence records in Syria, and the resulting desktop monitoring-design framework. The Syrian analytical subset contains 78,047 records within the Natural Earth country polygon, distributed across 2,289 equal-area hexagons at 10 km scale (EPSG:6933). A total of 1,237 cells contain at least one record and 1,052 contain none. Dataset concentration is substantial: the top ten datasets contribute 81.493% of records. Metadata limitations are also material: 84.409% of records lack reported coordinate uncertainty and 98.733% lack sampling-protocol metadata. Spatially blocked modelling has limited explanatory power and residual spatial structure; a residual correction was tested and rejected. A 57-cell Syria pilot candidate frame (30 primary, 27 reserve) was screened with Sentinel-2 imagery and integrated in Phase 18, but no site is field-approved. The inventory found no corresponding Jordan bulk download or harmonised analysis. The defensible output is therefore a Syria-only observation-coverage pilot, not a completed comparative Syria–Jordan assessment, biodiversity census, species-absence map, or field-authorised priority plan.

**Keywords:** GBIF; biodiversity occurrence records; observation coverage; sampling bias; environmental representation; Syria; Jordan; monitoring design

## Key results

| Indicator | Result | Interpretation |
|---|---|---|
| Syria analytical subset | 78,047 records | Inside Natural Earth Syria polygon |
| Analysis grid | 2,289 hexagons | 10 km; EPSG:6933 |
| Cells with records | 1,237 (54.04%) | Observation footprint only |
| Cells without records | 1,052 (45.96%) | Not confirmed species absence |
| Top 10 dataset share | 81.493% | Strong source concentration |
| Coordinate uncertainty missing | 84.409% | Unknown precision |
| Sampling protocol missing | 98.733% | Effort reconstruction constrained |
| Pilot candidates | 30 primary + 27 reserve | All NOT_APPROVED |
| Satellite chips | 57 / 57 | Screening only |
| Jordan harmonised analysis | Not found | Two-country comparison pending |

## 1. Introduction

The project was designed to assess where biodiversity occurrence records have been documented in Syria and Jordan, how record coverage varies in space and time, how strongly the observed pattern is affected by source and accessibility biases, and where additional monitoring may be useful. The analysis treats GBIF occurrences as records of reported events, not as direct measurements of abundance, true species richness, occupancy or ecosystem condition.

## 2. Geographic scope and data acquisition

The established analytical backbone is Syria-only. The GBIF archive is download 0018211-261118162104854 (DOI 10.15468/dl.db66ec) and contains 171,706 archive rows. Of 98,792 coordinate-bearing rows, 78,047 fell within the Natural Earth Admin 0 Syria polygon and 20,745 fell outside. The in-country 78,047-record subset was used for subsequent analysis. Country polygon membership is a scope screen and does not prove positional accuracy. The study grid comprises 2,289 hexagonal cells at 10 km scale in EPSG:6933.

## 3. Data processing and analytical methods

The workflow includes archive QA and point-in-polygon filtering; taxonomic, temporal, coordinate and dataset profiling; record-coverage mapping; source stratification; accessibility and population context; ESA WorldCover 2021 and Copernicus DEM terrain context; five-fold spatially blocked predictive diagnostics using 50 km spatial blocks; source-removal sensitivity; environmental representation metrics across land-cover/elevation strata; record metadata completeness; and a monitoring-design framework. The later candidate workflow selected 30 primary and 27 reserve cells across 23 observed environmental strata, then added Sentinel-2 L2A site-chip screening and Phase 18 integration. The final candidate register is carried forward without altering the source Phase 18 data.

## 4. Results: observation footprint

Across 2,289 cells, 1,237 (54.04%) contain one or more GBIF records and 1,052 (45.96%) contain none. The grid area within cells containing records is 102,294.06 km2; the area within no-record cells is 83,645.54 km2. This binary footprint counts a cell with one occurrence as represented; it does not imply adequate survey effort. No-record cells are observation-coverage gaps, not confirmed absences.

## 5. Results: dataset and spatial bias

The top ten datasets account for 81.493% of the in-country analytical records. The four largest account for 41,591 records (53.29%): crop-wild-relative distribution data, iNaturalist, SINGER and eBird. These sources have different data-generation and sampling processes. In five-fold 50 km spatially blocked validation, the all-record model achieved out-of-fold R2 of 0.059. Residual Moran's I was 0.1162 (499-permutation p=0.002), indicating remaining spatial structure. A residual-kernel correction increased MAE from 32.65 to 39.33 and was rejected. No corrected occurrence surface is used.

## 6. Results: environmental representation

The analysis identified 23 observed combinations of dominant land-cover class and elevation band. Bare/sparse vegetation has 37.53% area coverage by cells with at least one GBIF record, with approximately 62,939 km2 in cells without records. The lower-middle elevation band has the lowest area coverage (48.45%) and approximately 23,984 km2 without records. These are descriptive, raw record-footprint metrics, not effort-corrected estimates. Dominant land-cover labels simplify mixed 10 km cells and environmental layers are temporally mismatched with the multi-decadal occurrence archive.

## 7. Results: record metadata quality

Of 78,047 records, 65,879 (84.409%) lack reported coordinate uncertainty; 22,108 (28.327%) lack event year; 44,313 (56.777%) lack recorder metadata; and 77,058 (98.733%) lack sampling-protocol metadata. Missing coordinate uncertainty means unknown positional precision, not zero uncertainty. The GBIF geospatial-issue flag is not a comprehensive independent coordinate audit. These limitations constrain temporal trend analysis, spatial precision filtering and reconstruction of survey effort.

## 8. Syria pilot monitoring design

Phase 13 created 30 primary and 27 reserve candidate cells across 23 environmental strata. Phases 16–17 added desktop protected-area/imagery screening and extracted usable Sentinel-2 chips for all 57 candidates. Phase 18 integrated all candidates in a CSV and GeoPackage; its QA reports 57 rows and spatial features, all satellite metrics matched, and no manifest hash failures. Nineteen candidates fall in cells with no GBIF records. Satellite NDVI/NDWI and RGB imagery are screening context only, not habitat suitability or ecological validation. All 57 candidates remain NOT_APPROVED; permission and safety are UNKNOWN. No field visits or protocol-based non-detection surveys are documented.

## 9. Taxonomic and historical evidence stream

Subsequent phases conducted taxonomic reconciliation, candidate-level taxon linkage, literature discovery and historical locality/specimen research. These results support evidence triage and provenance review but do not establish current occupancy or comprehensive species ecology. Manual taxonomic decisions and expert ecological validation remain incomplete. The six MCZ Entomology specimens carrying the locality text Bahr Ataibe 135-c remain an unresolved archival matter. Phase 67 records that an enquiry was submitted to the museum contacts; recipient inbox delivery and a reply are not verified. This external response is not required to package the Syria coverage assessment.

## 10. Jordan status and project scope

The Phase 01 GBIF discovery snapshot reported 226,610 Jordan records and 193,440 coordinate-bearing records. These are API discovery counts, not a registered downloaded and validated archive. The project inventory found no Jordan bulk-download DOI, cleaned analytical subset, harmonised 10 km grid, source-bias model, or integrated candidate screening. No Syria–Jordan comparative result is therefore reported. The original two-country scope remains incomplete until Jordan is acquired, validated and analysed using equivalent methods.

## 11. Conclusions

The project has established a reproducible Syria-only assessment of GBIF observation coverage, dataset concentration, spatial-model limitations, environmental representation and metadata quality, together with a 57-cell desktop monitoring candidate frame and satellite screening. It has not established true species richness, abundance, occupancy, confirmed species absence, habitat suitability, a validated ecological priority ranking, or field-approved sites. The Syria pilot is ready for technical reporting and atlas use. The two-country comparison, Jordan analysis, field validation and institutional MCZ response remain open.

## 12. Data availability and reproducibility

The Syrian GBIF archive is identified by DOI 10.15468/dl.db66ec. The final candidate register and synthesis input SHA-256 register are in Phase 69; the 29-figure scientific atlas and figure register are in Phase 70. The Phase 18 GeoPackage remains the canonical integrated spatial layer. Phase 68 contains the full project inventory. Raw inputs and earlier phase outputs were not overwritten. Data source licensing and attribution should be carried forward from the individual source registers before public redistribution.
