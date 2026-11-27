# Phase 38 — Historical Coordinate Provenance and Candidate-Site Impact Review

Status: PASS_WITH_SCOPE_LIMITATIONS

## Main results
- NTNU invertebrate archive records: 99; all publisher-matched with 100,000m uncertainty. Candidate link distribution: {'SY-P13-013': 89, 'SY-P13-022': 10}.
- NTNU bird archive record: 1; Hamah / Salamiyah locality and MGRS text; 100,000m uncertainty retained.
- RBINS direct backend records: 17; no publisher coordinates in 17 records.
- Harvard MCZ GBIF metadata rows: 27; direct HTTP 403 checks in Phase37: 17; the remaining Phase36 metadata rows were not part of that 17-URL check.
- Harvard metadata rows with Bahr Ataibe locality: 17; Damascus locality text: 7.
- Candidate sites reviewed: 57; precise publisher-verified candidate localities: 0.
- Phase34 unreturned IDs retained: 4.

## Interpretation
- NTNU coordinates are present in the publisher archive but have 100km uncertainty; candidate intersections are not precise site evidence.
- MGRS numeric precision does not override publisher uncertainty.
- RBINS publisher catalogue payloads are country-level only; GBIF coordinate links are not museum-verified.
- Harvard 403 is an access restriction. Phase36 GBIF metadata is kept separate from direct Harvard verification.
- Bahr Ataibe literature is contextual and relates to NMPC material, not direct MCZ specimen confirmation.
- No absence inference from missing links.

## Change control
- Upstream manifests: 9; declared files: 727; hash failures: 0.
- Coordinate corrections: 0; candidate reassignments: 0; priority changes: 0; field approvals: 0.
- Prior phases were not edited.
