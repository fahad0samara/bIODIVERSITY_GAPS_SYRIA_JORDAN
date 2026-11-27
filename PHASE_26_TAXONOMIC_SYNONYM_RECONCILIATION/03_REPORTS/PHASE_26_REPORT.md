# Phase 26

Status: PASS_WITH_SCOPE_LIMITATIONS

{
  "phase": 26,
  "input_crosswalk_rows": 30,
  "synonym_records_scanned": 35074,
  "site_taxon_rows": 3396,
  "status_counts": {
    "UNRESOLVED": 18,
    "EXACT_NAME_SITE_MATCH": 9,
    "DOCUMENTED_SYNONYM_AND_SITE_MATCH": 3
  },
  "status": "PASS_WITH_SCOPE_LIMITATIONS",
  "limitations": [
    "Normalized literal name comparisons only; no fuzzy matching.",
    "Synonym links use Phase22 recorded synonym data.",
    "No georeferencing or inference of current occupancy.",
    "No field approvals or ecological ranking."
  ]
}