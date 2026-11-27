# Phase 23 — Literature Abstract Screening and Regional Evidence Triage

## Status
PARTIAL_AUTOMATED_ABSTRACT_SCREEN_ONLY

## Processing
- Phase 22 title candidate rows: 156
- Unique OpenAlex works: 156
- Metadata fetches successful: 156; errors: 0
- Abstracts available: 52
- Exact canonical taxon-name matches in abstract: 43
- Automated screening classes: {"NO_ABSTRACT_AVAILABLE": 95, "ABSTRACT_TAXON_NO_REGIONAL_SIGNAL": 35, "REGIONAL_SIGNAL_NO_EXACT_TAXON_IN_ABSTRACT": 10, "NO_EXACT_TAXON_OR_REGION_SIGNAL": 7, "ABSTRACT_TAXON_AND_STRONG_REGIONAL_SIGNAL": 6, "ABSTRACT_TAXON_AND_BROAD_REGIONAL_SIGNAL": 2, "BROAD_REGION_SIGNAL_NO_EXACT_TAXON_IN_ABSTRACT": 1}
- Regional taxon-match candidate rows: 8; unique taxa: 7
- Open-access PDF links queued for review: 0

## Screening logic
Abstract text was reconstructed from OpenAlex's inverted-index metadata in memory and not stored in the output files. Candidate flags test exact canonical name strings, strong regional terms (Syria, Jordan, Levant, Palestine, Israel, Lebanon, Iraq), broader regional terms (Mediterranean, Eastern Mediterranean, Anatolia, Türkiye/Turkey), and ecological vocabulary. These are triage indicators, not validated findings.

## Evidence restrictions
A work is not accepted as ecological evidence until a reviewer checks the full source, taxonomic identity, study locality, dates, methods and whether the statement is primary evidence. Regional context alone is not proof that the focal taxon occurs in Syria or Jordan. No PDF was downloaded. OA PDF URLs are queued for later licence and source review. No trait or IUCN status was verified.

## Integrity
Upstream manifests verified before and after processing. Phase 20, 21 and 22 outputs were not modified.
