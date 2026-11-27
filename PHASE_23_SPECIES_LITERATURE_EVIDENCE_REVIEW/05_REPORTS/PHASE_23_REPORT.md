# Phase 23 — Species Literature Evidence Review

## Status
PASS — bibliographic metadata enrichment and regional keyword screening completed.

## Scope and inputs
- Input: Phase22 ChecklistBank/COL XR bibliography, 33,068 taxon-reference association rows.
- Phase22 manifest: 21 files verified before and after processing; no upstream files were modified.
- Deduplicated bibliographic entities: 25,981.
- DOI-bearing unique works: 346.
- Unique DOI metadata retrieval status: {'OK': 330, 'NO_DOI': 25635, 'NOT_FOUND': 16}.
- Taxon-reference association rows retained: 33,068.

## Regional keyword screening
| Screening class | References |
|---|---:|
| BROADER_LEVANT_OR_NEIGHBOUR_SIGNAL | 160 |
| JORDAN_EXPLICIT | 61 |
| NO_EXPLICIT_REGIONAL_SIGNAL | 25,696 |
| SYRIA_AND_JORDAN_EXPLICIT | 2 |
| SYRIA_EXPLICIT | 62 |

- Regional review queue: 285 unique references.
- Searchable metadata/citation fields: citation, Crossref title, abstract (when deposited) and subject terms; journal names are excluded to avoid false country matches.
- Abstract present in enriched metadata: 81; absent: 25,900.

## Interpretation rules
- Syria/Jordan keyword hits are bibliographic leads, not confirmation that the work's study area was in that country.
- A taxon-to-reference association in ChecklistBank is not proof of current occurrence, occupancy, abundance, habitat use or conservation status.
- Broader Levant/neighbour references are kept separate from explicit Syria/Jordan mentions.
- Citation-only hits and title/abstract hits remain screening signals and require human verification.
- This phase did not conduct a full-text review, expert taxonomic review, or independent IUCN assessment.
- No DOI does not invalidate a reference; Crossref's absence of metadata is not evidence that a work does not exist.

## Files produced
- 01_BIBLIOGRAPHY/PHASE23_DEDUPLICATED_BIBLIOGRAPHY.csv
- 01_BIBLIOGRAPHY/PHASE23_SOURCE_ROW_TO_REFERENCE_CROSSWALK.csv
- 02_METADATA_ENRICHMENT/PHASE23_REFERENCE_METADATA_ENRICHED.csv
- 02_METADATA_ENRICHMENT/PHASE23_CROSSREF_RAW_CACHE.jsonl
- 03_REGIONAL_SCREENING/PHASE23_REGIONAL_KEYWORD_SCREENING.csv
- 03_REGIONAL_SCREENING/PHASE23_REGIONAL_REVIEW_QUEUE.csv
- 04_TAXON_EVIDENCE/PHASE23_TAXON_REFERENCE_REGIONAL_EVIDENCE.csv
- 05_REPORTS/PHASE23_SOURCE_REGISTER.csv
- 05_REPORTS/PHASE23_SUMMARY.json
- 00_CONTROL/PHASE23_QA.json

## Reproducibility
Main pipeline: 00_CONTROL/run_phase23.py. Finalization and integrity checks: 00_CONTROL/finalize_phase23.py.
