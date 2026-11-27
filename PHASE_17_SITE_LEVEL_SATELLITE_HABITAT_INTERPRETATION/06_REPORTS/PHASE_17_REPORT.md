# Phase 17 — Site-level Sentinel-2 spectral screening

## Scope
Independent site-level STAC searches for all 57 Phase 13 pilot candidates, using Sentinel-2 L2A scenes from 2025-11-26T00:00:00Z to 2026-11-26T23:59:59Z. Each extracted chip covers up to 4 km × 4 km around the geometry representative point and is analysed on a 20 m grid aligned to the Scene Classification Layer (SCL).

## Results
- Candidate sites: 57
- Extracted usable site chips: 57
- Sites with no usable scene: 0
- Search-failed sites: 0
- Scene/site search matches recorded: 645
- Unique scenes encountered: 254
- Extraction failures logged: 0

## Processing
- Bands: B02, B03, B04, B08, SCL.
- SCL clear classes retained: 4 (vegetation), 5 (not-vegetated), 6 (water); other classes excluded from spectral statistics.
- Reflectance bands resampled to the 20 m SCL grid using average resampling.
- NDVI = (B08 − B04) / (B08 + B04).
- NDWI = (B03 − B08) / (B03 + B08), a water/moisture screening index.
- Scene choice prioritises greatest local valid spectral pixel fraction, then acquisition recency among tested scenes.
- Scene-wide cloud percentage is reported separately and is not treated as local cloud fraction.

## Interpretation and limitations
1. NDVI indicates spectral surface greenness, not habitat quality, species presence, richness, abundance, or biodiversity.
2. NDWI is a screening indicator; arid soils, sparse vegetation, shadows, and mixed pixels can affect interpretation.
3. Chips are centred on geometry representative points, not surveyed field plots or confirmed access points.
4. 20 m analysis is constrained by SCL resolution; visible bands were averaged to this grid.
5. SCL classes 4/5/6 are the valid surface classes. Their fraction is not a complete atmospheric quality assessment; residual haze and sub-pixel cloud may remain.
6. No scene match or failed extraction does not imply absence of satellite observations or habitat.
7. No site is field-approved. Permissions and safety remain UNKNOWN; all sites remain NOT_APPROVED.
8. This phase does not generate a final habitat suitability or biodiversity-priority ranking.

## Integrity
Phase 15 and Phase 16 SHA-256 manifests were checked before and after processing. See 00_CONTROL/PHASE17_QA_VERIFICATION.json.
