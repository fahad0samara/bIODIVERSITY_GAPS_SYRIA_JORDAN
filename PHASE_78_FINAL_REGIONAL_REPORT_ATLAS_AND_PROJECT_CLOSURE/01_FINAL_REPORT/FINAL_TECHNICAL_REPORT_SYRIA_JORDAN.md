# Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan

**Final regional technical report**

**Status:** REGIONAL_DESKTOP_ASSESSMENT_COMPLETE_WITH_SCOPE_LIMITATIONS

**Assessment date:** 26 November 2026

## Abstract

This study assesses the spatial footprint, source concentration and metadata completeness of georeferenced GBIF occurrence records in Syria and Jordan using a common 10-km equal-area hexagonal framework. The established Syria analytical subset contains 78,047 in-country records across 2,289 grid cells, of which 1,237 (54.04%) contain at least one record. The Jordan public API snapshot yielded 193,490 coordinate-bearing records; 188,939 fall inside the Natural Earth Jordan polygon and were assigned to a 1,136-cell grid, of which 643 (56.60%) contain records. Dataset concentration and missing metadata are substantial and differ between countries. ESA WorldCover and Copernicus DEM covariates support a Jordan environmental representation screen and a stratified desktop candidate frame. The two country datasets have different acquisition provenance: Syria uses a registered GBIF bulk download (DOI 10.15468/dl.db66ec), while Jordan uses a dated public occurrence-search API snapshot without a download DOI. Results therefore describe documented observation coverage, not abundance, true species richness, occupancy, ecological condition or confirmed species absence. Candidate sites are not field-approved; field safety, permissions and ecological validation remain outstanding.

## 1. Study purpose and scope

The project evaluates where biodiversity occurrence records are documented, how unevenly records are distributed across space, how strongly the record footprint is dominated by particular datasets, and where future standardised monitoring may improve geographic and environmental representation. The final regional assessment covers Syria and Jordan, while explicitly retaining country-specific acquisition and data-quality limitations.

## 2. Data sources and acquisition provenance

- **Syria:** GBIF registered occurrence download 0018211-261118162104854; DOI https://doi.org/10.15468/dl.db66ec. The established analytical subset contains 78,047 coordinate-bearing records inside the Natural Earth Syria polygon.
- **Jordan:** GBIF public occurrence-search API query country=JO AND hasCoordinate=true. Initial and final API count: 193,490 and 193,490; rows retrieved: 193,490. The raw response pages, query partitions, page-level SHA-256 values and selected-field CSV are retained in Phase 72. This is not a registered GBIF bulk download and has no GBIF download DOI.
- **Country boundaries:** Natural Earth Admin 0 Countries 1:10m v5.1.1; point-in-polygon country screening was applied independently for each country.
- **Environmental context:** ESA WorldCover 2021 v200 (DOI 10.5281/zenodo.7254221; CC BY 4.0) and Copernicus DEM GLO-30 (DOI 10.5270/ESA-c5d3d65). WorldCover was aggregated to a 100-m equal-area processing grid; Copernicus DEM was resampled to 100 m.

## 3. Harmonised spatial framework

Both countries use 10-km across-flats hexagons in EPSG:6933, clipped to their respective Natural Earth national polygons. Each cell is assigned a count of coordinate-bearing GBIF records and related source/metadata diagnostics. A cell with one record is classed as represented for the binary footprint; this does not mean the cell has been adequately surveyed.

## 4. Comparative results

| Metric | Syria | Jordan | Interpretation |
|---|---:|---:|---|
| In-country coordinate records | 78,047.00 | 188,939.00 | Country polygon screen; API/bulk snapshot counts |
| 10-km hexagonal grid cells | 2,289.00 | 1,136.00 | EPSG:6933; clipped to Natural Earth country boundary |
| Cells with >=1 record | 1,237.00 | 643.00 | Binary observation footprint only |
| Cells with no records | 1,052.00 | 493.00 | Observation-coverage gap; not confirmed species absence |
| Cells with records (%) | 54.04 | 56.60 | Share of grid cells with >=1 record |
| Top-four dataset share (%) | 53.29 | 81.13 | Source concentration |
| Top-ten dataset share (%) | 81.49 | 91.27 | Source concentration |
| Missing coordinate uncertainty (%) | 84.41 | 89.53 | Unknown positional precision |
| Missing event year (%) | 28.33 | 4.93 | Temporal metadata completeness |
| Missing recorder (%) | 56.78 | 20.48 | Recorder metadata completeness |
| Missing sampling protocol (%) | 98.73 | 96.14 | Effort metadata completeness |
| Environmental strata used for candidate design | 23.00 | 18.00 | Valid dominant land-cover × elevation strata used for stratified candidates |
| Primary desktop candidates | 30.00 | 30.00 | Planning candidates only; not field-approved |
| Reserve desktop candidates | 27.00 | 23.00 | Alternative planning cells; not field-approved |

### 4.1 Observation footprint

Syria has 1,237 grid cells with at least one record and 1,052 without records. Jordan has 643 cells with records and 493 without records. These are record-footprint metrics. The no-record cells identify geographic coverage gaps in the available occurrence database; they do not establish that species are absent. Conversely, a cell with records may still have low taxonomic, seasonal or methodological coverage.

### 4.2 Source concentration and metadata

The top four datasets contribute 53.29% of Syria's analytical records and 81.13% of Jordan's in-country records. Missing coordinate-uncertainty metadata affects 84.41% of Syria records and 89.53% of Jordan records. Missing event-year and sampling-protocol information limits temporal interpretation and reconstruction of survey effort. Missing coordinate uncertainty must be interpreted as unknown precision, not zero uncertainty.

### 4.3 Environmental representation

Jordan's environmental screen produced 18 joint land-cover × elevation combinations, including any explicit no-data class; 18 valid strata with complete covariates were used for candidate design. WorldCover tile URLs returning HTTP 200: 9; Copernicus DEM tile URLs returning HTTP 200: 29. Any failed remote tiles are explicitly recorded in the Phase 76 source register. The Syria candidate design used 23 observed land-cover/elevation strata. These are descriptive groupings, not ecological zones or habitat-suitability classes.

### 4.4 Desktop monitoring candidates

The Syria pilot retains 30 primary and 27 reserve candidate cells. Jordan's Phase 77 design produced 30 primary and 23 reserve candidates across 18 observed environmental strata (eligible cells with complete WorldCover and DEM covariates: 1,136). The method allocates one primary cell per stratum, distributes remaining allocations approximately in proportion to stratum size, and uses deterministic maximin spacing within strata. Candidate centroids are planning coordinates only.

## 5. Scientific interpretation

The comparison is an assessment of documented occurrence-record coverage and data characteristics. It is not a biodiversity census and does not estimate abundance, true species richness, occupancy, population trends or ecosystem condition. Dataset concentration reflects the composition of available sources and their collection processes; it is not by itself evidence that a dataset is invalid. Differences in the proportions of cells with records should not be interpreted as differences in biodiversity between countries.

## 6. Limitations and unresolved work

1. **Acquisition asymmetry:** Syria is based on a registered GBIF bulk download; Jordan is based on a public API snapshot. The snapshots are not perfectly synchronised and the Jordan API result can change over time. No Jordan download DOI is available for this acquisition.
2. **Coordinate precision:** A large fraction of records lack reported coordinate uncertainty. Point-in-polygon checks validate national assignment against the chosen boundary but do not establish positional accuracy at the collection site.
3. **Taxonomy and source bias:** Taxonomic reconciliation and literature evidence work are retained in earlier phases, but expert/manual taxonomic and ecological decisions remain incomplete. Dataset concentration and occurrence counts are not effort-corrected.
4. **Environmental layers:** WorldCover and DEM products are temporally and semantically different from multi-decadal occurrence records. Dominant land cover simplifies mixed 10-km cells; the Copernicus DEM is a digital surface model, not a bare-earth terrain model. Remote tile failures are documented.
5. **Field validation:** No site has field approval. Safety, access, legal permissions, target taxa, methods, seasons, replication, budget and expert review remain unresolved. No field deployment or protocol-completed non-detection surveys are documented.
6. **Historical MCZ evidence:** The archival enquiry concerning six MCZ Entomology records labelled “Bahr Ataibe 135-c” was submitted on 26 November 2026 and recorded in Phase 67. Gmail Sent verifies submission to Gmail, not delivery to recipient inboxes; no museum reply or primary archival evidence is yet verified.

## 7. Recommendations

- Treat the present outputs as a regional desktop observation-coverage baseline and preserve the acquisition date and provenance of the Jordan API snapshot.
- If a fully DOI-citable Jordan dataset is required, acquire a registered GBIF bulk download and rerun the Jordan validation and harmonised summaries against that frozen archive.
- Prioritise expert review of target taxa and sampling methods before any field deployment.
- Complete independent safety, access and permit checks for all candidate cells; verify exact habitat and field coordinates on the ground.
- Implement standardised repeat surveys with recorded effort, observer, method, date, weather and detection/non-detection outcomes.
- Update the MCZ historical evidence stream only if a museum reply or genuinely independent primary source becomes available; do not repeat already exhausted locality searches without new evidence.

## 8. Reproducibility and data availability

All phase outputs are retained in the project root with phase-specific QA and SHA-256 manifests. Phase 72 preserves Jordan API page responses and page hashes; Phases 73–77 preserve country validation, grids, metadata/source diagnostics, environmental covariates, maps and candidate registers. The final atlas figure register records each figure's source path, dimensions, file size and SHA-256 hash.

**Syria data:** GBIF download DOI 10.15468/dl.db66ec.  
**Jordan data:** Public GBIF occurrence-search API snapshot, query country=JO AND hasCoordinate=true, acquired 26 November 2026; raw page archive and checksums retained locally; no download DOI.  
**Environmental data:** ESA WorldCover 2021 v200, DOI 10.5281/zenodo.7254221; Copernicus DEM GLO-30, DOI 10.5270/ESA-c5d3d65.

## Overall conclusion

The project now supports a source-aware, two-country desktop assessment of where GBIF occurrence records are documented across Syria and Jordan, how that record footprint is distributed across a common 10-km equal-area grid, how concentrated the records are by dataset, and how metadata gaps constrain interpretation. The study also provides descriptive environmental representation outputs and stratified desktop candidate frames for both countries. It does not establish true biodiversity absence or richness, and it does not authorise fieldwork. The original regional desktop-analysis scope is packaged with explicit data-provenance and validation limitations; field and expert validation remain future work.
