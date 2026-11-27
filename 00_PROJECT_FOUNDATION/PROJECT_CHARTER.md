# Project Charter

## Working title
Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan

## Purpose
Assess the geographic and temporal coverage of openly available biodiversity occurrence records in Syria and Jordan, characterize data-quality limitations and sampling bias, and identify candidate areas where additional biodiversity monitoring may be valuable.

## Research questions
1. How are GBIF occurrence records distributed across the two countries?
2. How does record coverage vary by taxonomic group, year and geographic unit?
3. How strongly is observed record density associated with accessibility, settlement patterns and observer-effort proxies?
4. Which geographic areas have persistently low documented observation coverage?
5. How do coverage gaps relate to environmental and habitat diversity?

## Scope and exclusions
Initial work is a data-readiness and observation-coverage assessment. It is not a census of biodiversity, a definitive species-richness map, a population estimate, or proof of species absence. Habitat suitability modelling is optional and requires adequate data and an independently justified design.

## Geographic scope
Syria and Jordan, with country-level outputs and a combined regional view. Boundary source and any disputed or uncertain boundary treatment must be documented before analysis.

## Core data
GBIF occurrence records are the primary biodiversity source. Environmental and accessibility datasets are supporting context only and must have documented provenance, resolution, date and license.

## Expected outputs
Validated occurrence dataset; data-quality report; spatial and temporal coverage maps; sampling-bias assessment; monitoring-gap prioritization framework; reproducible scripts; scientific atlas; and optional WebGIS.

## Scientific safeguards
- An occurrence is evidence of a reported observation, subject to record quality.
- More records can reflect more observers, access, digitization or platform use.
- No-record areas are data gaps, not confirmed biodiversity absences.
- Species richness estimates require appropriate sampling or modelling and must report uncertainty.
- Sensitive species coordinates must be screened before public visualization.
- Country attribution and coordinate precision must be checked, not assumed.

## Phase gates
Phase 00: foundation and discovery. Phase 01: source acquisition. Phase 02: cleaning and QA. Phase 03: exploratory spatial analysis. Phase 04: sampling-bias analysis. Phase 05: environmental context. Phase 06: gap prioritization. Phase 07: atlas and WebGIS. Phase 08: independent validation and reporting.

## Change control
Do not overwrite raw data or alter prior phase outputs. Each phase receives its own folder, input/output inventory, run log and SHA-256 manifest. Material methodological changes require a decision-log entry.
