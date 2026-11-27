# Phase 39 — Museum Record and Historical Locality Evidence Integration

Status: PASS_WITH_SCOPE_LIMITATIONS

## Critical correction to Phase38
Phase37 tested 17 Harvard MCZ URLs and all 17 returned HTTP 403. Those 17 checks do not establish the direct-page status of the other 10 records among the 27 MCZ rows in Phase36. Phase39 now labels only the 17 explicitly checked catalogue numbers as 403; the remaining 10 are marked NOT_CHECKED_IN_PHASE37_17_URL_SAMPLE. GBIF source-record fields are separate from direct MCZ page verification.

## Harvard MCZ
- 27 GBIF occurrence records include catalogue numbers, locality text, coordinates, uncertainty, and georeferencing metadata.
- 17 Bahr Ataibe records have 35N,38E and 462,859m uncertainty; these are not precise collection localities.
- Damascus-region georeferences are kept with their recorded uncertainties. Low-score/under-review GEOLocate remarks remain flags, not verified localities.
- Kment & Jindra (2005) concerns separate NMPC material; shared toponym/collector is a lead only, with no identity or coordinate transfer to MCZ.

## RBINS
- 17 publisher backend specimens, with exact catalogue-number matches.
- Associated GBIF IDs are crosswalked; publisher responses contain no coordinates.
- Legacy Phase20 intersections remain GBIF-derived, not museum-georeferenced positions.

## NTNU
- 99 invertebrate archive crosswalks plus one bird archive crosswalk.
- All 100 records retain 100,000m uncertainty. MGRS text does not override publisher uncertainty.

## Candidate impact
- All 57 sites reviewed. Counts are unique GBIF records linked by legacy Phase20 point intersection, not distinct collecting events or occupancy evidence.
- No coordinate corrections, candidate reassignment, priority changes, or field approvals.

## Integrity
- Upstream manifests checked: 10; files declared: 736; hash failures: 0.
- Four unreturned GBIF IDs remain unresolved.
