# Phase 49 — MCZbase Native Media Search Audit

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Objective
Search the native MCZbase media service for the six exact MCZ Ent catalogue records carrying the historical locality string Bahr Ataibe 135-c.

## Method
The public MCZbase autocomplete endpoint was queried using each exact catalogue number. The returned canonical GUID and internal collection_object_id were then passed to the native media component endpoint (method=getMedia). Two searches were made per specimen: unrestricted media and image-only media. Raw JSON responses were preserved individually.

## Results
- Exact specimen autocomplete matches: 6/6.
- Successful unrestricted media queries: 6/6.
- Successful image-only queries: 6/6.
- Total unrestricted media results: 0.
- Total image-only media results: 0.
- All six have zero linked media returned by the native service: True.

| MCZ catalogue | Internal collection_object_id | All media | Images |
|---|---:|---:|---:|
| MCZ:Ent:843621 | 5930562 | 0 | 0 |
| MCZ:Ent:843622 | 5930564 | 0 | 0 |
| MCZ:Ent:843623 | 5930566 | 0 | 0 |
| MCZ:Ent:843624 | 5930568 | 0 | 0 |
| MCZ:Ent:843625 | 5930572 | 0 | 0 |
| MCZ:Ent:843626 | 5930570 | 0 | 0 |

## Interpretation
This is a direct negative result from MCZbase itself: the public media service returns an empty array for both all-media and image-only queries for each of the six records. There are currently no media associations exposed through the tested public service.

It does not establish that original paper labels do not exist, that unlinked or unpublished scans do not exist, or that MCZ staff cannot retrieve archival images outside the public media association table. A targeted request to MCZ Collections Operations/database staff remains the route for original labels.

## Safeguards
- All six remain identified only to genus (Monomorium).
- Bahr Ataibe 135-c remains un-georeferenced.
- 135-c remains separate from MCZ Ent 543980 (235-b) and Hoberlandt's 1983 235-c Patapius spinosus series.
- No coordinate corrections, candidate-site reassignments, site priorities, or field authorisations were made.
- No previous phase files were modified.

## Upstream integrity
Phase47 manifest verification: 52/52 verified; 0 failures.