# Phase 01 Report — GBIF Discovery and Acquisition Readiness

**Generated UTC:** 2026-11-26T05:05:27.037902+00:00

## Status

**DISCOVERY_COMPLETE — BULK_ACQUISITION_PENDING_GBIF_AUTHENTICATION**

## Live coverage summary

| Country | All GBIF records | With coordinates | Coordinates without GBIF geospatial issue flag | Coordinate share |
|---|---:|---:|---:|---:|
| Syria | 171,706 | 98,792 | 97,655 | 57.5% |
| Jordan | 226,610 | 193,440 | 192,180 | 85.4% |

## Taxonomic composition

Kingdom facets were corrected to the GBIF API key-based facet kingdomKey; the initial display-name facet returned no values. Corrected queries resolved 205 unique kingdom, phylum and class keys across both countries, with zero lookup errors.

| Country | Kingdom | Coordinate records | Share |
|---|---|---:|---:|
| Syria | Plantae | 57,913 | 58.6% |
| Syria | Animalia | 34,550 | 35.0% |
| Syria | Fungi | 4,652 | 4.7% |
| Syria | Chromista | 906 | 0.9% |
| Syria | Protozoa | 18 | 0.0% |
| Syria | Bacteria | 14 | 0.0% |
| Syria | incertae sedis | 3 | 0.0% |
| Syria | Viruses | 2 | 0.0% |
| Jordan | Animalia | 159,983 | 82.7% |
| Jordan | Plantae | 32,423 | 16.8% |
| Jordan | Bacteria | 492 | 0.3% |
| Jordan | Chromista | 91 | 0.0% |
| Jordan | Archaea | 83 | 0.0% |
| Jordan | Fungi | 79 | 0.0% |
| Jordan | Viruses | 28 | 0.0% |
| Jordan | Protozoa | 2 | 0.0% |

Full key/name resolution is in GBIF_TAXON_NAME_LOOKUP.json; class, phylum and kingdom facets are in GBIF_TAXONOMIC_FACETS.json.

## Data license composition

| Country | CC BY 4.0 | CC BY-NC 4.0 | CC0 1.0 |
|---|---:|---:|---:|
| Syria | 55.2% | 36.2% | 8.7% |
| Jordan | 78.4% | 19.6% | 2.0% |

All three license groups occur in both countries. Attribution and non-commercial conditions must be retained record-by-record; the project must not treat all records as if they shared one license.

## Dataset concentration and sampling-bias warning

Top dataset metadata has been resolved for 21 high-volume datasets. The largest contributor in Jordan is EOD - eBird Observation Dataset (122,042 coordinate records), representing a substantial share of Jordan's coordinate records. Syria's leading contributor in the queried top list is the global crop-wild-relative distribution dataset (14,674 records). Dataset composition differs markedly between countries and raw counts are affected by data mobilization, observation platforms and research programmes.

See TOP_DATASET_REGISTER.csv and GBIF_METADATA_ENRICHMENT.json for dataset titles, publishers, license URLs, DOIs where supplied, and country-specific counts.

## Acquisition plan

- Scope: All Taxa, both countries, separate national DWCA downloads.
- Preserve all records, including those without coordinates; derive coordinate-filtered analytical tables later.
- Download request script prepared: 02_DOWNLOAD_PREPARATION/submit_gbif_downloads.py.
- GBIF requires an authenticated registered account for bulk download. The prepared script prompts locally for username and hidden password and does not persist credentials.
- No bulk download request has yet been submitted; no GBIF account credentials were available to the automation session.
- After the user submits requests locally, verify each download key, status, DOI, citation, archive size and SHA-256 before extracting untouched archives into 01_DATA_RAW/GBIF/.

## Integrity and audit

Pre-phase baseline: 13 pre-existing project files. All 13 SHA-256 values match; no earlier project files were changed.

## Scientific limitations

- GBIF country filter is not a spatial point-in-polygon test.
- Coordinate presence and hasGeospatialIssue=false do not prove positional accuracy.
- GBIF occurrence records are not abundance, population size, or unbiased species richness.
- Missing records do not establish species absence.
- Sensitive species locations require review and possible spatial generalisation before public mapping.
- Spatial sampling bias and platform concentration must be modelled or explicitly described before ecological interpretation.

## Phase decision

**Phase 01 discovery and acquisition preparation are complete. Full acquisition is pending the user's authenticated GBIF download submission.**
