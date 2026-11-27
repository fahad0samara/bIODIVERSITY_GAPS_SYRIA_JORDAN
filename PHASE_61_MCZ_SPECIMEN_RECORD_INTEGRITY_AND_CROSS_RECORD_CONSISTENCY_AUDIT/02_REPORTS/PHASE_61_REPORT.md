# Phase 61 — MCZ Specimen Record Integrity & Cross-Record Consistency Audit

## Status
PASS_WITH_SCOPE_LIMITATIONS

## Scope
Read-only consistency audit of six target MCZ records (843621–843626) using Phase56 record register, event crosswalk and stored summary/media endpoint responses. No live API requests made.

## Findings
- All six target records are mapped to the same collection event 1590239, locality 1193178 and collector agent 24172 in the existing register.
- Shared event metadata and the verbatim locality field are consistent across six rows.
- Verbatim collector string is Christiansen; structured agent authority is Keith Christianson (24172). This discrepancy is preserved, not normalized.
- The generic database date interval 1700–2013 is not interpreted as collection date.
- Coordinates 35, 38 and 462,859 m uncertainty are not accepted as specimen coordinates; the existing georeference reason remains unable to be located.
- Media counts in stored summaries are zero for shows, ledger and documents; summary headers show date unknown.
- Catalog numbers and occurrence IDs remain separate record identifiers.

## Conclusion
The six rows are consistent as a grouped event-level dataset in the available database fields. Consistency does not constitute original label evidence, independent corroboration, specimen-level locality validation or accurate date. The 135-c series remains unresolved.

No taxonomy, coordinates, dates, linkage, priorities, field permissions or other decisions changed. No contact was sent.

## QA
Input files hashed; derived analysis and report preserved with SHA-256 manifest.
