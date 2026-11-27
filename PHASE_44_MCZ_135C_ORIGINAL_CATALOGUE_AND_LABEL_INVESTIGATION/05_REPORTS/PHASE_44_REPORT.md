# Phase 44 — MCZ 135-c Original Catalogue and Label Investigation

**Execution (UTC):** 2026-11-26T12:31:10.762385+00:00  
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Objective
Investigate the six MCZ Entomology catalogue records carrying the verbatim locality "Bahr Ataibe 135-c; Christiansen leg. Syria", seeking original MCZbase catalogue detail and specimen/label imagery. Do not merge them with the separately documented 235-b or 235-c evidence entities.

## Records examined
Six records were retained individually: MCZ Ent 843621, 843622, 843623, 843624, 843625 and 843626 (GBIF IDs 6181874806, 6181874865, 6181874871, 6181874812, 6181874828 and 6181874823 respectively). Phase43 source crosswalk reports genus-level Monomorium, no collection date, the same verbatim locality string and georeferenced point 35°N, 38°E with 462,859 m uncertainty. Phase43 reports zero GBIF media items for each.

## MCZbase direct access
The six official record URLs were requested directly from the user's device. All six returned HTTP 403 Forbidden; no HTML body, page metadata, media links or image bytes were received. This is an access restriction, not proof that the records or images do not exist. Public search indexing does expose neighbouring MCZbase Monomorium records (e.g. MCZ Ent 843619 and 843620), demonstrating that MCZbase catalogue pages are indexed, but this did not yield a verifiable page for any of the six target catalogue numbers.

## Publisher archive route
The official MCZ IPT resource page describes a public Darwin Core Archive for 2,335,737 occurrence records and two extension tables, including 566,865 multimedia rows. The archive is approximately 1 GB and is published under CC-BY-NC 4.0. The archive itself was not acquired or parsed in this phase; therefore no claim is made that the target records have no images in the publisher archive. Targeted archive extraction remains a follow-up route.

## Evidence adjudication
- All six remain UNRESOLVED_NO_SPECIMEN_LABEL_ORIGINAL_CATALOGUE_IMAGE.
- No original label image was obtained; no label transcription or date/collector refinement is justified.
- The genus-level Monomorium identification is retained without species-level inference.
- The 35°N, 38°E coordinate with 462,859 m uncertainty is not a precise locality and was not modified.
- The six 135-c records remain separate from 235-b (MCZ Ent 543980, Tetramorium caespitum) and 235-c (Hoberlandt 1983, Patapius spinosus). Shared collector/locality strings do not establish specimen-series identity.

## QA and preservation
- Phase43 manifest entries audited: 8; verified: 8; failures: 0.
- No Phase43 files were modified.
- No coordinates, candidate-site links, site priorities or field-authorization states were changed.
- Limitations: direct MCZbase pages blocked by HTTP 403; full MCZ IPT archive not acquired; original specimen labels not inspected.

## Recommended next investigation
Use targeted retrieval of the MCZ IPT Darwin Core Archive (occurrence, identification and multimedia extensions), or request catalogue/media access through MCZ Collections Operations if the archive does not expose the needed label images. Do not treat lack of GBIF media as proof of lack of MCZbase media.
