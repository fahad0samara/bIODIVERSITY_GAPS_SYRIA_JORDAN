# Phase 45 — Targeted MCZ Darwin Core Archive Extraction

**Execution (UTC):** 2026-11-26T12:37:39.154610+00:00  
**Status:** BLOCKED_EXTERNAL_SOURCE_ACCESS

## Objective
Acquire the current official MCZbase Darwin Core Archive (DwC-A), extract only six MCZ Entomology records (843621–843626), inspect occurrence and identification data, and link any multimedia extension rows to the target specimens.

## Source metadata
The official MCZ IPT resource page currently advertises a DwC-A published 1 September 2026, containing 2,335,737 occurrence core records, 3,080,453 identification extension rows and 566,865 multimedia extension rows. The resource is CC-BY-NC 4.0 and its dataset DOI is 10.15468/p5rupv. Official archive endpoint: https://digir.mcz.harvard.edu/ipt/archive.do?r=mczbase . EML endpoint: https://digir.mcz.harvard.edu/ipt/eml.do?r=mczbase .

## What was actually retrieved
- All six GBIF occurrence records were fetched successfully from the live GBIF API (HTTP 200) and saved as individual JSON files.
- All six resolve to genus-level *Monomorium*.
- All six current GBIF occurrence records contain zero media items.
- The legacy iDigBio record-search endpoint returned HTTP 410 Gone for all six queries; this endpoint did not provide a usable record response.
- Direct connection tests from the user's device to both MCZ IPT endpoints (archive and EML) returned connection timeouts. No archive bytes were downloaded, and no Darwin Core tables were extracted.

## Interpretation
This is a source-access blockage, not a negative biological or collection finding. Zero GBIF media does not establish that MCZbase has no internal media. The public IPT resource page confirms that a multimedia extension exists at dataset scale, but without the archive we cannot determine whether any of its 566,865 rows refer to the six target specimens.

The six 135-c records therefore remain unresolved. No image or label transcription is claimed. They remain distinct from MCZ Ent 543980 (235-b) and the separately published 235-c *Patapius spinosus* series.

## QA and preservation
- Phase44 manifest entries audited: 11; verified: 11; failures: 0.
- No Phase44 or earlier phase files were modified.
- No coordinates, candidate-site links, priorities or field authorizations changed.
- Phase45 did not complete its core archive-extraction objective because the official IPT host was unreachable from the device.

## Next practical route
Retry the official archive from a network path that can reach digir.mcz.harvard.edu, or use the MCZbase/Harvard public web interface through an interactive browser session. If access remains blocked, request a targeted export for MCZ:Ent:843621–843626 from the MCZ Collections Operations / database team. Keep the unresolved classification until original catalogue or specimen-label evidence is obtained.
