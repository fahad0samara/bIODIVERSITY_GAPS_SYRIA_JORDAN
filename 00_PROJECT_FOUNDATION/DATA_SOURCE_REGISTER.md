# Data Source Register

| Dataset | Role | Candidate provider | Status | Required checks |
|---|---|---|---|---|
| Biodiversity occurrences | Primary observations | GBIF | Discovery required | DOI, query, license, taxon, dates, coordinates, uncertainty |
| Species taxonomy | Names and classification | GBIF backbone / taxonomic authorities | Discovery required | Accepted name, synonym, rank, classification |
| Country boundaries | Study area | Natural Earth / geoBoundaries / authoritative open source | Not selected | Suitability, scale, license, disputed boundaries |
| Land cover | Environmental context | ESA WorldCover / Copernicus | Not acquired | Year, resolution, class schema, license |
| Elevation | Terrain context | Copernicus DEM / SRTM | Not acquired | Coverage, resolution, vertical datum, license |
| Climate | Environmental context | WorldClim / CHELSA / TerraClimate | Not acquired | Period, variable, resolution, license |
| Roads/accessibility | Sampling-effort proxy | OpenStreetMap | Not acquired | Snapshot date, completeness, ODbL attribution |
| Population/settlement | Sampling-effort proxy | WorldPop / GHSL | Not acquired | Year, resolution, license, interpretation |

## Source policy
Use primary provider documentation and dataset metadata. Record access date, version, DOI or stable identifier, license, citation, spatial and temporal coverage and known limitations. Do not assume a dataset is open merely because it can be downloaded.
