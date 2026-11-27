# Phase 48 — GBIF-Hosted Portal and Media Crosscheck

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Objective
Test the replacement iDigBio GBIF-hosted portal and official GBIF occurrence API as an alternative to the retired iDigBio v2 search/media endpoints for MCZ Ent 843621–843626.

## Execution
Executed on the user's workstation. The current GBIF-hosted iDigBio portal search URL returned HTTP 200 (HTML page reachability check). The official GBIF occurrence API was queried for each of the six exact catalogue numbers in MCZ dataset 4bfac3ea-8763-4f4b-a71a-76a6f5f243d3:
- one unrestricted media-type occurrence search per catalogue number;
- one StillImage, one MovingImage, and one Sound filtered search per catalogue number.

## Results
- Portal URL reachability: HTTP 200.
- GBIF API: 24/24 requests returned HTTP 200.
- Six catalogue records retrieved in unrestricted searches (sum of per-catalogue counts: 6).
- Every target catalogue number returned its matching record: True.
- Non-empty media arrays: 0.
- Still-image / moving-image / sound filtered searches with results: 0.
- Request errors: 0.

## Interpretation
The GBIF-hosted portal is reachable, and the official GBIF occurrence index continues to return the six target MCZ records. However, none of the returned records currently carries linked media in the GBIF occurrence API, and media-type filters return no records. This is stronger confirmation that the public GBIF occurrence representation does not expose images for these six specimens at the time of this audit. It is not proof that MCZ has no label images in its internal collection system or in an unindexed media archive.

## Upstream integrity
Phase47 manifest: 52 entries; 52 verified; 0 failures. Phase47's own QA notes one earlier Phase46 manifest mismatch in the prior QA JSON; Phase46 remains unchanged.

## Evidence boundaries
- Phase46 catalogue records remain direct catalogue-level evidence; no specimen label image was obtained.
- All six remain genus-level *Monomorium*.
- The possible Bahr Ataibe–Dimashk locality interpretation remains tentative.
- Coordinates 35°N, 38°E retain 462,859 m uncertainty and are not precise locality coordinates.
- The 135-c records remain separate from MCZ 235-b and the published 235-c *Patapius spinosus* series.

## No downstream changes
No coordinate corrections, point relocations, candidate-site reassignments, priority changes, or field authorisations were made. Previous phases were not modified.

## Next evidence route
The remaining high-value route is the MCZbase native Media search interface and/or a targeted MCZ Collections Operations export containing media-extension rows and original label images for MCZ Ent 843621–843626. Public GBIF routes have now been checked; repeating the retired iDigBio v2 requests is not useful.
