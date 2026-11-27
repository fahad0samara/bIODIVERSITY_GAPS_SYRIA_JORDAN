# Phase 62 — MCZ Numbered-Series Neighbourhood Audit

**Status: PASS_WITH_SCOPE_LIMITATIONS**

## Scope and method
Read-only audit of four local inputs: Phase 56 Keith Christianson Formicidae register, collection-series crosswalk and collecting-event register, plus Phase 58 candidate register. Input SHA-256 values are recorded in the input hash audit. Records were deduplicated by catalogue GUID, then filtered on the structured collector string Keith Christianson. Number-like tokens were extracted only from verbatim locality strings.

## Findings
- Six target specimens MCZ Ent 843621–843626 remain the only records explicitly carrying 135-c in this audited extract; all are event 1590239.
- Other numbered labels explicitly represented in the same collector extract include 235-b, 235-f, 264-e, 223 and 229.c. These occur in separate record groups and/or events.
- 235-f (MCZ Ent 843668) has an explicit 7–10 April 1953 date and Behr Ataibe wording; this remains a distinct event and is not a date source for 135-c.
- 264-e is a Litani River, Lebanon group dated 23 August 1953. 223 and 229.c refer to separate Lebanon localities/dates.
- The 235-b code is reused across distinct taxa/collector-agent/event groups in the earlier Phase 56 crosswalk; it is not a unique series identifier.

## Interpretation
The local records show that Keith Christianson-attributed material carries several field-number-like labels. They do not prove that these labels are consecutive, chronological, part of one continuous itinerary, or assigned under one numbering convention. Numeric adjacency is not evidence of a shared collecting event. The 135-c date remains unknown; its locality remains unresolved at specimen level.

## Safeguards
No date, locality, coordinates, taxonomy, collector identity, or event linkage was transferred to 135-c. Keith Christianson (agent 24172) was not merged with Kenneth A. Christiansen (agent 53750). No external requests, museum contact, or upstream edits were made.

## Outputs
- 01_ANALYSIS/numbered_series_record_crosswalk.csv
- 01_ANALYSIS/input_hash_audit.json
- 02_REPORTS/PHASE_62_SUMMARY.json
- 02_REPORTS/PHASE_62_REPORT.md
- PHASE_62_SHA256_MANIFEST.json

The output manifest is generated after analysis and excludes itself from its own hash list.
