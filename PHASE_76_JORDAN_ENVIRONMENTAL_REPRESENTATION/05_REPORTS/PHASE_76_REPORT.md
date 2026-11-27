# Phase 76 — Jordan Environmental Representation

**Status:** ENVIRONMENTAL_REPRESENTATION_COMPLETE_WITH_REMOTE_TILE_LIMITATIONS

- Grid cells: 1136
- WorldCover valid cells: 1136
- DEM cells with valid elevation: 1136
- WorldCover tile URLs returning HTTP 200: 9 / 9
- DEM tile URLs returning HTTP 200: 29 / 30
- Joint land-cover/elevation strata: 18

Existing 100m equal-area WorldCover and DEM mosaics were reused; remote rasters were not downloaded again. Per-cell land-cover/terrain covariates, land-cover/elevation/joint-strata coverage tables and three maps are now generated. Elevation p10/p90 were not recalculated in this finalisation pass; mean, standard deviation and mean slope are retained.

This is environmental representation, not habitat suitability. No-record cells remain observation-coverage gaps, not confirmed absences. Tile URL checks are distinct from local mosaic coverage.
