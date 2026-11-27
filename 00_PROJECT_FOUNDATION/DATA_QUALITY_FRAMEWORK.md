# Data Quality Framework

## Record-level checks
1. Presence of occurrenceID and stable source identifiers.
2. Coordinate presence, numeric validity and WGS84 range.
3. Coordinate uncertainty; flag missing and overly imprecise values rather than silently dropping them.
4. Coordinate-country consistency using selected study boundaries.
5. Marine or offshore points and country-boundary edge cases.
6. Event date validity and plausible temporal range.
7. Taxonomic identification, rank, accepted name and synonym handling.
8. Basis of record and occurrence status.
9. Duplicate detection using occurrenceID, institution/catalogue identifiers and spatial-temporal-taxonomic similarity.
10. License and sensitive-species restrictions.

## Recommended output flags
coord_missing, coord_invalid, coord_uncertainty_missing, coord_uncertainty_high, country_mismatch, date_missing, date_invalid, taxon_unresolved, possible_duplicate, sensitive_location.

## No silent deletion
Retain raw records. Derived clean tables must include exclusion and retention flags and a documented reason. Report record counts before and after every filter.

## Quality tiers
A: high-confidence georeferenced record with interpretable taxonomy/date and low coordinate uncertainty.
B: usable with a documented limitation.
C: uncertain or unsuitable for fine-scale mapping.
Excluded: invalid or out-of-scope for the specific analysis, but retained in raw archive and exclusion ledger.

Thresholds must be selected and justified before final analysis; do not invent universal cutoffs.
