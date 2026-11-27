# Phase 47 — iDigBio Media Search and MCZ Label Recovery

**Status: BLOCKED_EXTERNAL_SOURCE_RETIREMENT**

## Objective
Independently test whether the retired iDigBio search and media services could provide an alternative path to original images for MCZ Ent 843621–843626.

## Execution
Executed on the user's workstation. Queried the documented iDigBio v2 metadata, specimen-search and media-search endpoints. For each of the six target catalogue numbers, three specimen search variants and four linked-media query variants were attempted.

## Results
- Specimen search: 18 requests; HTTP 410 on 18; HTTP 200 on 0.
- Media search: 24 requests; HTTP 410 on 24; HTTP 200 on 0.
- API field metadata endpoints: 2 returned HTTP 410.
- Media records returned: 0.
- Target-linked media URLs recovered: 0.
- Images downloaded: 0.
- No request-level exceptions were recorded.

The HTTP 410 response body states: “The legacy iDigBio API has been retired. Data remains available through https://idigbio.gbif.us and the GBIF API.” The endpoint is therefore no longer a viable media-search route. This does not establish that the six specimens lack images; it establishes that this legacy API route cannot currently retrieve them.

## Upstream integrity
Phase46 manifest: 44 entries; 43 verified; 1 mismatch in the prior phase's final QA JSON only. That file appears to have been updated after its manifest was generated; Phase46 was not modified.

## Interpretation and safeguards
- Zero media returned is an API-retirement result, not proof of no images in the museum's systems.
- The Phase46 MCZbase catalogue records remain the best direct catalogue-level evidence currently recovered.
- All six specimens remain genus-level *Monomorium* with no original label images.
- The catalogue's possible interpretation of Bahr Ataibe near Dimashk remains explicitly tentative.
- Coordinates 35°N, 38°E retain 462,859 m uncertainty and must not be used as precise locality evidence.
- No connection to the distinct 235-b MCZ specimen or 235-c published *Patapius spinosus* material is inferred.

## No downstream changes
No coordinates, GBIF point locations, candidate-site assignments, site priorities or field authorisations were changed. No previous phase files were modified.

## Next evidence route
The next technically defensible route is to query the current GBIF-hosted iDigBio portal and GBIF dataset/occurrence endpoints for media-linked references, then use MCZ's own media/search interface or a targeted museum-provided export if no label image is exposed. The official MCZ database information indicates that specimen records may link to digital media through its search protocols; direct museum confirmation is required if the public data routes do not expose the label images.
