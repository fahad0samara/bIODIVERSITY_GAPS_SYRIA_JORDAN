# Phase 25

Status: PASS_WITH_SCOPE_LIMITATIONS

Exact literal-name reconciliation only between the Phase 24 name crosswalk and Phase 20 site taxa. No fuzzy matching, site georeferencing, or current occupancy inference. Source-level claims preserved separately. Unmatched names require synonym/expert review; candidates remain unapproved.

{
  "phase": 25,
  "name": "Historical Evidence Reconciliation and Candidate-Site Taxon Validation",
  "status": "PASS_WITH_SCOPE_LIMITATIONS",
  "crosswalk_rows": 30,
  "exact_name_match_rows": 9,
  "unmatched_rows": 21,
  "site_taxon_source_links": 22,
  "candidate_sites": 57,
  "sites_with_historical_exact_links": 10,
  "source_claims_preserved": 15,
  "limitations": [
    "Only literal normalized scientific name matching; no fuzzy matching.",
    "Source-level evidence claims kept distinct from site-level evidence.",
    "No locality georeferencing or inference of current occupancy.",
    "Unmatched taxa may require synonym or expert review.",
    "No field sites approved."
  ]
}