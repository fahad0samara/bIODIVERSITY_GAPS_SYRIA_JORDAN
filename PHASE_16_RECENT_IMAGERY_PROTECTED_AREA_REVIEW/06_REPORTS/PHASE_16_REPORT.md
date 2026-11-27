# Phase 16 — Recent Satellite Habitat & Protected-Area Constraints

## Scope and status
Desktop screening of the 57 Phase 15 candidate sites. No site is authorised for fieldwork. Permission and safety remain UNKNOWN.

## Sentinel-2 L2A catalogue
- Time window: 26 November 2025–26 November 2026 (UTC).
- Scene-level cloud filter: less than 60%; this is not local cloud at a site.
- Catalogue items returned: 100.
- Distinct scene footprints intersecting candidate context: 45.
- Sites with at least one matching scene footprint: 51/57.
- Downloaded distinct best-scene preview images: 19.
- Previews are browse imagery only. Scene cloud percentage is scene-wide; a footprint match does not guarantee cloud-free pixels, adequate radiometry, or complete site coverage. Do not interpret this as a formal habitat classification.

## Protected and conserved areas
The latest available UNEP-WCMC/IUCN WDPCA protected-area FeatureServer was queried spatially for polygon and point features around the candidate set. 120 features were returned in the padded query extent; 9 site-feature proximity/intersection rows were generated.
- Polygon intersections are flagged separately from point records.
- A point record is not a legal boundary.
- No returned feature does not establish that a site is outside all protected, conserved, customary, private, military, or otherwise restricted land.
- The database is subject to UNEP-WCMC terms, including restrictions on commercial use and redistribution. Review the current licence before publication or use in commercial work.

## Site decisions
All 57 sites remain NOT_APPROVED. Protected-area matches require specialist and legal review. All other sites still require current land tenure/permissions, access, safety, and local authority checks.

## Interpretation limits
Sentinel-2 imagery can support a desktop visual review of surface cover but cannot by itself confirm species presence, habitat quality, land ownership, permission, safe access, or seasonal suitability. ESA WorldCover 2021 remains the baseline land-cover layer and is not replaced by scene thumbnails.

## Reproducibility
Input Phase 15 manifest verified: 11 files, failures: 0. Acquisition and site-level outputs are retained in the phase folders; no upstream file was modified.

## Site-specific protected-area review flags

The following candidate sites need explicit follow-up:
- **SY-P13-039:** within 5 km of the proposed Yarmouk River (Shuleh) Special Conservation Area in Jordan (reported distance about 0.734 km) and several designated nature reserves in Israel (about 2.16–3.26 km). These are nearby features, not polygon intersections with the candidate geometry.
- **SY-P13-056:** within about 4.32 km of Soueyse Protected Forest in Lebanon; proximity screening only.
- **SY-P13-031:** near the Muzaireeb Lake protected-area point record (about 3.05 km).
- **SY-P13-046:** near two Sabkhat al-Jabboul protected-area point records (about 2.18–2.21 km).
- **SY-P13-010:** a Khatounia Lake protected-area point record is co-located with the candidate reference; this requires careful boundary and record review.

Point features are not protected-area polygons. Proposed designations are not equivalent to confirmed legal designation. Cross-border features are retained because the candidate context extends near national boundaries. None of these records constitutes a legal determination.

## Sites without a matching Sentinel-2 footprint in the queried subset

SY-P13-040, SY-P13-007, SY-P13-012, SY-P13-026, SY-P13-003, SY-P13-030.

The catalogue search was limited to 100 returned items over the candidate bounding box, with a scene-wide cloud filter below 60%. Therefore, these six sites are **not proven to lack imagery**; they had no matching footprint in this bounded catalogue result. A broader or site-specific search may find additional scenes.

## Data version and use restrictions

The UNEP-WCMC/IUCN WDPCA service metadata identifies the October 2026 release. WDPCA data are subject to UNEP-WCMC licence terms, including restrictions on commercial use and redistribution. The local query copy is retained for internal project analysis only; obtain the appropriate permission before any commercial use or redistribution.
