# Data Availability Report — Live GBIF Discovery

**Retrieved:** 2026-11-26 (UTC)  
**API:** https://api.gbif.org/v1/occurrence/search  
**Evidence file:** GBIF_LIVE_DISCOVERY.json

## Live occurrence counts

| Country | All GBIF country-filter records | Records with coordinates | Coordinate share |
|---|---:|---:|---:|
| Syria (SY) | 171,706 | 98,792 | 57.5% |
| Jordan (JO) | 226,610 | 193,440 | 85.3% |

These are live API search counts, not a registered download, and may change over time.

## Basis of record among coordinate-bearing records

### Syria
| Basis of record | Count |
|---|---:|
| HUMAN_OBSERVATION | 40,252 |
| OCCURRENCE | 29,666 |
| PRESERVED_SPECIMEN | 13,474 |
| MATERIAL_SAMPLE | 6,343 |
| LIVING_SPECIMEN | 4,801 |
| MACHINE_OBSERVATION | 3,591 |
| MATERIAL_CITATION | 592 |
| FOSSIL_SPECIMEN | 73 |

### Jordan
| Basis of record | Count |
|---|---:|
| HUMAN_OBSERVATION | 165,344 |
| OCCURRENCE | 10,631 |
| PRESERVED_SPECIMEN | 8,974 |
| MACHINE_OBSERVATION | 4,843 |
| MATERIAL_SAMPLE | 1,412 |
| MATERIAL_CITATION | 1,352 |
| LIVING_SPECIMEN | 735 |
| FOSSIL_SPECIMEN | 149 |

## Initial interpretation
- Jordan currently has more coordinate-bearing GBIF records than Syria in the live country-filter query.
- The coordinate-bearing share differs substantially between the countries.
- Human observations dominate Jordan's coordinate-bearing records; Syria has a more mixed basis-of-record profile.
- This difference may reflect observer effort, digitization, data mobilization, taxonomic coverage and platform participation. It must not be interpreted directly as a difference in biodiversity.
- The API facet output is limited to the returned facet categories; use the full JSON evidence for exact response details.

## Critical limitations
1. These are occurrence records, not unique organisms or species.
2. Coordinates may be inaccurate, duplicated, generalized or assigned to the wrong country.
3. Country filter membership is not an independent spatial validation.
4. The counts do not establish species richness, abundance, population size or ecological condition.
5. The counts are a snapshot and may change.
6. No raw occurrence download has yet been performed.

## Phase 01 acquisition recommendation
Proceed with a controlled GBIF download for each country only after deciding whether to include all taxa or a defined taxonomic scope. Preserve the original download archives, DOI, query, license and citation. Start with all taxa only if storage and analysis capacity are adequate; otherwise use documented taxonomic groups and separate downloads.
