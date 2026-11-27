# Phase 41 — Museum Label Evidence Acquisition and Historical Locality Adjudication

**Execution date (UTC):** 2026-11-26T12:18:38.851590+00:00
**Status:** PASS_WITH_SCOPE_LIMITATIONS

## Acquisition
- MCZ records in crosswalk: 27
- GBIF occurrence API successes: 26
- GBIF occurrence API errors: 1
- Records with media: 13
- Media items listed: 18
- Downloaded images: 18
- Label-named media items: 2
- Images visually reviewed in this adjudication: 2

## Direct label observations
1. **MCZ Ich 25539 / GBIFID 863123654** — The downloaded MCZ media image visibly shows handwritten specimen labels. The upper label reads *Rhodeus syriacus* (Lortet), “Lac du Damas”, “Syrie”; a lower label repeats the taxon and catalogue number 25539. The handwritten date appears to be 1880, but full transcription is not claimed. This is direct image evidence for a broad historical locality attached to this catalogue record, not a precise georeference.
2. **MCZ Ent 30876 / GBIFID 1436115618** — The downloaded image visibly shows a MCZ type/cotype label and a handwritten locality read provisionally as “Berzé, Antiliban”. This is a different catalogue record and locality. It must not be conflated with the Bahr Ataibe records or transferred to MCZ Ent 843621–843626.

## Key conclusion for the Bahr Ataibe cluster
The 27-record crosswalk includes records with verbatim locality “Bahr Ataibe; Syria” and the separate six-record “Bahr Ataibe 135-c; Christiansen leg. Syria” group. GBIF occurrence API returned no media for the six records 843621–843626. The downloaded images for other records are not yet visually adjudicated unless explicitly listed above. Therefore **no original label image evidence was obtained in this phase that resolves “Bahr Ataibe 135-c” or establishes its coordinates**. Historical literature mentioning Bahr Ataibe remains a separate contextual lead and is not proof of MCZ specimen identity.

## Constraints and safeguards
- No coordinate inferred from a historical toponym.
- No point relocated, no candidate-site reassignment, no priority change, and no field authorization.
- GBIF media metadata and occurrence locality fields are not substitutes for physical specimen inspection.
- No locality transfer between catalogue numbers, specimens, collectors, or historical literature records.
- One API request failed for catalogue number 543980; retry remains queued.
- Media items without direct visual inspection remain unadjudicated, even if the title/description contains a locality or taxon.

## QA summary
- Crosswalk rows: 27 (expected 27)
- Download summary reports: 18 successful downloads and 0 download failures.
- Adjudication rows: 27
- Manual review queue rows: 25
- Phase status is limited to acquisition and the two directly inspected images; not a complete historical locality resolution.
