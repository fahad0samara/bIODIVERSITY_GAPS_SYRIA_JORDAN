# Phase 46 — MCZ Alternative Access and Specimen-Level Data Recovery

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Objective
Recover catalogue-level data for MCZ Ent 843621–843626 after direct specimen pages and the 2026 MCZ IPT archive were inaccessible through the previous route.

## Result
The official MCZbase Specimen Search API was identified from the museum API documentation and queried from the user's workstation. The successful fixed-search query used cat_num alone. Adding collection=MCZ:Ent returned an empty array for the tested record; omitting that filter returned one matching record.

All six target catalog numbers returned exactly one MCZbase row and the exact GUID MCZ:Ent:<catalog_number>. The six rows retain:
- Scientific identification: Monomorium (genus only)
- Verbatim locality: Bahr Ataibe 135-c; Christiansen leg. Syria
- Specific locality: Bahr Ataibe
- Locality remark: Bahrat-el-Atēbe near Dimashk is suggested as a possible interpretation (catalogue wording; explicitly tentative)
- Coordinates: 35 degrees N, 38 degrees E
- Coordinate uncertainty: 462,859 m
- Georeferencing method/source: GEOLocate
- Collection date: blank
- Collector field: Keith Christianson (catalogue spelling), distinct from the verbatim locality's Christiansen

The API response's BEGAN_DATE=1700-01-01 and ENDED_DATE=2013-12-31 are not treated as a specimen collection date. The date_collected field is blank. The MEDIA field is blank in all six returned specimen rows. Three documented MediaSearch endpoint query variants were also attempted for specimen 843621, but all timed out; this was not an exhaustive media search and is not proof that no media exist elsewhere in MCZbase.

## Access findings
- Direct /guid/MCZ:Ent:<number> HTML routes returned 403 in the device-side probe.
- The documented Specimen Search API returned HTTP 200 and one matching row per target when queried by cat_num alone.
- The official IPT archive was not downloaded in Phase45 and remains unnecessary for recovering these six targeted catalogue rows.
- No original label images were acquired in this phase.

## Interpretation safeguards
This is direct catalogue-record evidence, not physical label inspection. The museum's locality equivalence is a tentative catalogue remark, not an accepted georeference. The 462,859 m uncertainty is retained; 35N,38E must not be treated as a precise Bahr Ataibe coordinate or a reliable candidate-site location. The six records remain genus-level Monomorium. They are not linked to MCZ Ent 543980 (235-b) or Hoberlandt's published 235-c Patapius spinosus series.

## No downstream changes
No coordinates were corrected, no GBIF occurrence point was moved, no candidate site was reassigned, no site priority was changed, and no field authorization was granted. All previous phase directories remain untouched.

## QA
See PHASE46_FINAL_QA.json and PHASE_46_SHA256_MANIFEST.json. Phase45's 23-file manifest was re-audited before finalization.
