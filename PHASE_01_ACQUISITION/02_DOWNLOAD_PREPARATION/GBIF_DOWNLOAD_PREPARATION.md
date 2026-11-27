# GBIF bulk download preparation — Phase 01

## Scope
Two separate Darwin Core Archive (DWCA) downloads:
- Syria: all taxa, all GBIF occurrence records where COUNTRY = SY.
- Jordan: all taxa, all GBIF occurrence records where COUNTRY = JO.

The downloads intentionally retain records without coordinates. Spatial analysis will use a separately derived coordinate-valid subset, while non-coordinate records remain available for completeness diagnostics and species-list context.

## Why DWCA
DWCA retains the occurrence core and associated metadata/extensions more completely than a minimal flat export. The download record provides the download key, DOI and citation once prepared.

## Authentication
GBIF requires a registered GBIF account and authenticated API requests for bulk downloads. Use the GBIF username (not email). Do not send credentials in ChatGPT, do not place them in source code, and do not save them in project files.

## Submission
On the user's Windows computer:
1. Open PowerShell.
2. Run:
   `python "C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\02_DOWNLOAD_PREPARATION\submit_gbif_downloads.py"`
3. Enter the GBIF username when prompted. Enter the password at the hidden prompt.
4. The script submits separate requests for SY and JO and writes only response metadata/keys to `GBIF_DOWNLOAD_REQUESTS.json`.

The script does not download archives automatically. A separate controlled retrieval step will verify status, DOI, file size, archive integrity and citation before extraction.

## Technical safeguards
- No credentials are persisted.
- No API pagination scraping is used.
- No occurrence records are silently truncated at the 100,000 search endpoint ceiling.
- Separate national download keys and DOIs are preserved.
- The original archive will be stored under `01_DATA_RAW\GBIF\` and never edited.
- License counts, dataset attribution, sensitive-location policy and point-in-polygon checks are mandatory before analysis/publication.
