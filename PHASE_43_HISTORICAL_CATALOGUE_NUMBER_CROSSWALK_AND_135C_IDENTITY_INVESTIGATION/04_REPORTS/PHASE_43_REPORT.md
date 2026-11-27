# Phase 43 - Historical Catalogue Number Crosswalk and 135-c Identity Investigation

**Execution date UTC:** 2026-11-26T12:26:44.692918+00:00
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Question
Can the MCZ 135-c records be identified or linked to the directly imaged 235-b record or the published 235-c series?

## Record-level comparison
- Six MCZ Ent records (843621, 843622, 843623, 843624, 843625, 843626) retain verbatim locality “Bahr Ataibe 135-c; Christiansen leg. Syria”. GBIF presents their taxon only at genus level: *Monomorium*.
- MCZ Ent 543980 is *Tetramorium caespitum*. Its downloaded original MCZ image visibly reads “Bahr Ataibe; 235-b”, adjacent to catalogue identifier 00543980.
- Thus 135-c and 235-b refer to separate catalogue records and the available evidence does not establish equivalence.

## Historical literature check
Hoberlandt (1983), page 103, reports “Syria: Bahr Ataibe, 7-10 April 1953 (loc. no. 235 c)” with 18 males and 27 females of *Patapius spinosus*, collected by K. Christiansen. This is a published 235-c series, but it is taxonomically distinct from the ant records:
- *Patapius spinosus*: Hemiptera, Leptopodidae.
- *Tetramorium caespitum*: Hymenoptera, Formicidae.
- *Monomorium* sp. records: Hymenoptera, Formicidae.

This taxonomic mismatch means the 1983 235-c publication is not a direct identity bridge for the MCZ ant records. The shared locality and collector do not justify merging specimen series.

## Adjudication
**135-c identity remains unresolved.** Preserve three separate evidence entities:
1. 135-c: six MCZ Ent *Monomorium* genus-level records; no label image established.
2. 235-b: MCZ Ent 543980, *Tetramorium caespitum*, directly imaged label.
3. 235-c: Hoberlandt 1983 published *Patapius spinosus* material, 18♂ + 27♀.

No catalogue number normalization, specimen identity transfer, locality coordinate derivation, or cross-series merger is permitted.

## Safeguards and QA
- Phase42 manifest: 28 entries; verified 28; failures 0.
- Phase43 raw record crosswalk contains 7 records (six 135-c records plus 543980 comparator).
- No coordinate edits, candidate reassignment, priority change, or field authorization.
- No Phase01-42 files were modified.
- Remaining limitation: no original MCZ label image for the six 135-c records; GBIF genus-level identification is not a specimen-level redetermination.
