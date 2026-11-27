# GBIF Recovery Audit — 26 November 2026

## Verified state
- Syria download key: `0018211-261118162104854`
- GBIF API response: HTTP 200.
- Status: `RUNNING`.
- Total records reported: 171,706.
- Archive size at last check: 0 bytes; archive is not ready.
- Number of datasets at last check: 0; metadata may populate after processing.
- Format: Darwin Core Archive (DWCA).
- The download metadata currently reports license `unspecified`. This is not a basis for assigning one blanket license; preserve dataset and record-level license metadata for later audit.
- Jordan request: not submitted.

## Actions taken
- Created a separate recovery script; the original submission script was not modified.
- Python syntax compilation passed.
- Re-queried the public GBIF download status endpoint and refreshed `GBIF_RECOVERY_LOG.json`.
- No credentials were read, stored, or used.
- No archive was downloaded and no extraction occurred.

## Next gate
Wait until GBIF reports a completed status and a non-zero archive size. Then download to the raw-data area, verify ZIP integrity and SHA-256, preserve the original archive, and extract only into a separate working directory. Submit Jordan separately when secure authenticated submission is available.
