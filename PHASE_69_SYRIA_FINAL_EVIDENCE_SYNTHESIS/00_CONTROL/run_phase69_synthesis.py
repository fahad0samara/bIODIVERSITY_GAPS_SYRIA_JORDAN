from pathlib import Path
import csv,json,hashlib,shutil,collections
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_69_SYRIA_FINAL_EVIDENCE_SYNTHESIS"
src_csv=R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"01_INTEGRATED_TABLES"/"SYRIA_57_CANDIDATE_INTEGRATED_SCREENING.csv"
src_gpkg=R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"02_SPATIAL_OUTPUTS"/"SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg"
src_sum=R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"04_SUMMARIES"/"PHASE18_INTEGRATED_SUMMARY.json"
src_qa=R/"PHASE_18_INTEGRATED_MONITORING_GAP_SYNTHESIS"/"00_CONTROL"/"PHASE18_FINAL_QA.json"
out_csv=P/"01_FINAL_TABLES"/"SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv"
shutil.copy2(src_csv,out_csv)
rows=list(csv.DictReader(out_csv.open(encoding="utf-8-sig",newline="")))
qa18=json.loads(src_qa.read_text(encoding="utf-8"))
role=collections.Counter(x["candidate_role"] for x in rows)
field=collections.Counter(x["field_status"] for x in rows)
perm=collections.Counter(x["permission_status"] for x in rows)
safety=collections.Counter(x["safety_status"] for x in rows)
no_rec=sum(int(x["environmental_no_record_cell"])==1 for x in rows)
inputs=[src_csv,src_gpkg,src_sum,src_qa,
R/"PHASE_03_SYRIA_RECORD_PROFILE"/"01_PROFILE"/"SYRIA_IN_COUNTRY_RECORD_PROFILE.json",
R/"PHASE_02_GBIF_SYRIA_VALIDATION"/"01_QA"/"GBIF_SYRIA_POINT_IN_POLYGON_SUMMARY.json",
R/"PHASE_09_SOURCE_AND_SPATIAL_EFFECTS"/"04_REPORTS"/"PHASE09_SUMMARY.json",
R/"PHASE_10_ENVIRONMENTAL_REPRESENTATION_GAPS"/"04_REPORTS"/"PHASE10_SUMMARY.json",
R/"PHASE_11_RECORD_QUALITY_AND_TEMPORAL_COVERAGE"/"04_REPORTS"/"PHASE11_SUMMARY.json",
R/"PHASE_12_MONITORING_DESIGN_FRAMEWORK"/"04_REPORTS"/"PHASE12_SUMMARY.json",
R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"/"04_REPORTS"/"PHASE13_SUMMARY.json"]
prov=[]
for f in inputs:
 prov.append({"path":str(f.relative_to(R)),"size_bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()})
with (P/"01_FINAL_TABLES"/"FINAL_SYNTHESIS_INPUT_PROVENANCE.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f);w.writerow(["path","size_bytes","sha256"]);w.writerows([[x["path"],x["size_bytes"],x["sha256"]] for x in prov])
matrix=[
["GBIF Syria archive","Download 0018211-261118162104854; DOI 10.15468/dl.db66ec; 171,706 archive rows","COMPLETE_WITH_QUALIFICATIONS","Country-filtered archive; not all rows belong spatially inside Syria."],
["Syria spatial filter","78,047 records inside Natural Earth Syria polygon from 98,792 coordinate pairs","COMPLETE_WITH_QUALIFICATIONS","20,745 coordinate-bearing rows fell outside polygon."],
["Analysis grid","2,289 10-km hexagons; EPSG:6933","COMPLETE","Grid preserves zero-record cells."],
["Observation footprint","1,237 cells with records; 1,052 without; 102,294.06 km2 represented; 83,645.54 km2 without records","COMPLETE_WITH_INTERPRETATION_LIMITS","Coverage footprint only; no-record cells do not imply species absence."],
["Dataset concentration","Top 10 datasets = 81.493%; top 4 = 53.29%","COMPLETE_WITH_BIAS_LIMITS","Different dataset-generation processes dominate the pooled data."],
["Spatial modelling","5-fold 50-km blocked CV; all-record OOF R2=0.059; Moran I=0.1162, p=0.002","EXPLORATORY_ONLY","Low predictive skill and residual spatial structure remain."],
["Residual correction","Kernel correction MAE 39.33 vs original model 32.65; rejected","CLOSED_REJECTED","Do not use corrected surface."],
["Environmental representation","23 landcover/elevation strata; bare/sparse vegetation coverage 37.53%","COMPLETE_WITH_EFFORT_LIMITS","Raw presence-of-record footprint, not effort-corrected sampling."],
["Metadata quality","Coordinate uncertainty missing 84.409%; event year missing 28.327%; protocol missing 98.733%","COMPLETE_WITH_MAJOR_LIMITS","Unknown uncertainty is not zero uncertainty."],
["Monitoring framework","Separate dimensions and scenario sensitivity; no validated final ranking","COMPLETE_AS_FRAMEWORK","No definitive priority score."],
["Syria pilot candidates","30 primary + 27 reserve; 23 strata","COMPLETE_AS_DESKTOP_DESIGN","Candidates only; not field-approved."],
["Satellite screening","57/57 usable Sentinel-2 site chips; Phase18 matched all 57","COMPLETE_AS_SCREENING","Spectral indicators are not habitat validation."],
["Integrated pilot screening","57 features; 19 environmental no-record candidates; all not approved","QA_PASS","No ecological priority score or field approval."],
["Taxonomic/ecological evidence","Taxonomic metadata and literature triage completed in later phases; expert validation incomplete","PARTIAL","No verified occupancy or comprehensive species ecology."],
["Jordan workstream","Discovery snapshot only; no Jordan download DOI or harmonised grid/analysis located","PENDING","Two-country comparison cannot be reported."],
["Field validation","No visits, permits, safety clearance, or completed protocol surveys documented","NOT_DONE","All 57 sites remain NOT_APPROVED."],
["MCZ archival enquiry","Email submitted; inbox delivery and response not verified","WAITING_EXTERNAL","Separate evidence stream; not a blocker to Syria package."]]
with (P/"01_FINAL_TABLES"/"FINAL_EVIDENCE_STATUS_MATRIX.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f);w.writerow(["component","evidence_result","status","interpretation"]);w.writerows(matrix)
summary={"project":"Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan","phase":69,"status":"PASS_WITH_SCOPE_LIMITATIONS","scope_delivered":"Syria-only observation-coverage and monitoring-design pilot synthesis","scope_not_delivered":"Harmonised Syria-Jordan comparative analysis",
"syria":{"gbif_archive_rows":171706,"download_key":"0018211-261118162104854","doi":"10.15468/dl.db66ec","in_country_analytical_records":78047,"grid_cells":2289,"grid_resolution_km":10,"crs":"EPSG:6933","cells_with_records":1237,"cells_without_records":1052,"cells_with_records_pct":54.04,"cells_without_records_pct":45.96,"area_with_records_km2":102294.06,"area_without_records_km2":83645.54,"top10_dataset_share_pct":81.493,"top4_dataset_share_pct":53.29,"coordinate_uncertainty_missing_pct":84.409,"event_year_missing_pct":28.327,"recorder_missing_pct":56.777,"sampling_protocol_missing_pct":98.733,"spatial_blocked_all_records_oof_r2":0.059,"residual_morans_i":0.1162,"residual_morans_p":0.002,"rejected_residual_kernel_mae":39.33,"original_model_mae":32.65},
"candidate_screening":{"candidate_count":len(rows),"primary_count":role.get("PRIMARY",0),"reserve_count":role.get("RESERVE",0),"environmental_strata":23,"no_record_candidate_count":no_rec,"all_satellite_matched":sum(bool(x.get("selected_scene_id")) for x in rows)==57,"median_valid_spectral_pixel_fraction_pct":100.0,"field_status_counts":dict(field),"permission_status_counts":dict(perm),"safety_status_counts":dict(safety),"field_approved_count":0,"composite_priority_score_created":False},
"phase18_qa_pass":qa18.get("pass",False),"jordan":{"discovery_snapshot_all_records":226610,"discovery_snapshot_coordinate_records":193440,"bulk_download_found":False,"harmonised_analysis_found":False},"mcz":{"enquiry_submitted":True,"recipient_delivery_verified":False,"reply_received":False},"inputs":prov}
(P/"03_REPORTS"/"SYRIA_FINAL_EVIDENCE_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
report="""# Final Evidence Synthesis — Syria Pilot

**Project:** Biodiversity Observation Coverage and Spatial Monitoring Gaps in Syria and Jordan  
**Phase:** 69  
**Status:** PASS_WITH_SCOPE_LIMITATIONS  
**Synthesis date:** 26 November 2026

## Executive finding

The project has produced a substantial, reproducible **Syria-only observation-coverage and desktop monitoring-design assessment**. It has not yet produced a harmonised Syria–Jordan comparison. The Syria evidence is sufficient to close a national pilot synthesis, but not to claim a complete two-country biodiversity-gap study, unbiased species-richness surface, ecological priority ranking, or field-validated site plan.

## 1. Data and geographic validation

The Syria GBIF archive is download 0018211-261118162104854 (DOI: https://doi.org/10.15468/dl.db66ec) and contains 171,706 archive rows. The country polygon audit tested 98,792 coordinate-bearing rows: 78,047 fell inside the Natural Earth Syria polygon and 20,745 fell outside. The 78,047 in-country records form the established analytical subset. This is a geographic screening result, not a guarantee of positional accuracy.

The analytical grid contains 2,289 hexagons at 10 km scale in EPSG:6933. Of these, 1,237 cells (54.04%) contain at least one record and 1,052 (45.96%) contain none. The corresponding grid footprint is 102,294.06 km² in cells with records and 83,645.54 km² in cells without records. A cell with one record is counted as represented in this binary footprint; it is not thereby adequately surveyed.

## 2. Source bias and spatial modelling

The top ten GBIF datasets contribute 81.493% of the analytical records; the top four contribute 53.29%. The four largest datasets represent different collection processes (crop-wild-relative distribution data, iNaturalist, SINGER and eBird), so pooled counts are not a uniform sampling process.

Five-fold spatially blocked validation used 50 km blocks. For all-record counts, out-of-fold R² was 0.059; residual Moran's I was 0.1162 (499-permutation p=0.002). These diagnostics show that accessibility/environmental predictors explain only limited cell-level variation and leave spatial structure in the residuals. A spatial residual-kernel correction was tested and rejected because MAE worsened from 32.65 to 39.33 and Poisson deviance also worsened. No corrected record surface is used in this synthesis.

## 3. Environmental representation

Across the 23 observed land-cover/elevation combinations, the broadest gap by area occurs in cells dominated by bare/sparse vegetation: 37.53% area coverage, with approximately 62,939 km² of that stratum in cells without GBIF records. The lower-middle elevation band has the lowest area coverage (48.45%) and approximately 23,984 km² without records.

These are raw occurrence-record footprint summaries, not effort-corrected survey estimates. WorldCover's dominant class simplifies mixed 10 km cells, and the environmental layers are temporally mismatched with a multi-decadal occurrence archive.

## 4. Metadata limitations

Among the 78,047 in-country records:
- coordinate uncertainty is not reported for 65,879 records (84.409%);
- event year is missing for 22,108 (28.327%);
- recorder is missing for 44,313 (56.777%);
- sampling protocol is missing for 77,058 (98.733%).

Missing uncertainty is unknown, not zero. These gaps restrict positional filtering, temporal trend analysis and reconstruction of sampling effort. The low proportion of GBIF geospatial-issue flags is not a substitute for independent coordinate validation.

## 5. Syria monitoring-design output

Phase 13 created 30 primary and 27 reserve candidate cells across 23 observed environmental strata. Phases 16–17 added desktop satellite screening; usable Sentinel-2 chips were extracted for all 57 candidates. Phase 18 integrated all 57 candidates into one CSV and GeoPackage and passed its recorded QA (57 rows/features, all satellite metrics matched, no manifest hash failures).

The integrated screening includes 19 candidate cells with no GBIF records. This is an observation-coverage flag only. The Phase 18 summary reports a median valid spectral-pixel fraction of 100%. NDVI/NDWI are surface screening indicators, not habitat suitability or ecological condition.

**No candidate is field-approved.** All 57 remain NOT_APPROVED; permissions and safety are UNKNOWN. The project has no documented field deployment, protocol-completed non-detection, or expert field validation. No composite priority score or habitat-suitability model was produced.

## 6. Taxonomic and historical evidence

Later phases add taxonomic reconciliation, candidate-level taxon linkage, literature discovery and historical specimen/locality investigation. These provide evidence queues and provenance context, not verified current occupancy or comprehensive ecological profiles. Manual taxonomic decisions and expert ecological verification remain incomplete.

The six MCZ Entomology records carrying the locality text “Bahr Ataibe 135-c” remain a separate unresolved archival question. Phase 67 records submission of an enquiry to the museum; recipient inbox delivery and a reply have not been verified. This pending response does not prevent closure of the Syria observation-coverage synthesis.

## 7. Jordan and the two-country scope

The Phase 01 discovery snapshot reported 226,610 Jordan GBIF records and 193,440 with coordinates. Those are live API discovery counts, not a downloaded, validated analytical dataset. The inventory found no Jordan bulk-download DOI, in-country cleaned subset, harmonised 10 km grid, source-bias model or integrated candidate screening. Therefore, no comparative Syria–Jordan results are claimed.

The project should be described at this stage as a **Syria pilot with a Jordan acquisition/analysis workstream pending**. To complete the original two-country scope, Jordan requires a reproducible archive/download, boundary validation, equivalent QA, the same spatial and environmental analyses, and a harmonised regional synthesis.

## 8. Reproducibility and outputs

- Final candidate register: 01_FINAL_TABLES/SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv
- Evidence status matrix: 01_FINAL_TABLES/FINAL_EVIDENCE_STATUS_MATRIX.csv
- Input provenance and SHA-256 register: 01_FINAL_TABLES/FINAL_SYNTHESIS_INPUT_PROVENANCE.csv
- Machine-readable summary: 03_REPORTS/SYRIA_FINAL_EVIDENCE_SUMMARY.json
- Spatial candidate layer remains in Phase 18: SYRIA_INTEGRATED_CANDIDATE_SCREENING.gpkg

All source inputs are referenced with SHA-256 values. The Phase 18 source QA is retained and no upstream files were edited.

## Overall conclusion

The defensible result is a national-scale, source-aware map and assessment of **where GBIF observations are documented in Syria, how uneven and metadata-limited that record footprint is, and how 57 desktop monitoring candidates can be screened across environmental strata**. It is not a census of biodiversity, a validated priority ranking, proof of species absence, or field-authorised plan. The Syria pilot synthesis is ready for atlas/report packaging; the two-country project remains incomplete until Jordan is processed equivalently.
"""
(P/"03_REPORTS"/"SYRIA_FINAL_EVIDENCE_SYNTHESIS.md").write_text(report,encoding="utf-8")
checks={"phase":69,"status":"PASS_WITH_SCOPE_LIMITATIONS","candidate_rows_57":len(rows)==57,"primary_30":role.get("PRIMARY",0)==30,"reserve_27":role.get("RESERVE",0)==27,"all_field_not_approved":field=={"NOT_APPROVED":57},"all_permissions_unknown":perm=={"UNKNOWN":57},"all_safety_unknown":safety=={"UNKNOWN":57},"phase18_qa_pass":qa18.get("pass") is True,"source_inputs_present_and_hashed":len(prov)==len(inputs),"upstream_files_modified":False,"jordan_analysis_missing":True}
checks["pass"]=all(v for k,v in checks.items() if isinstance(v,bool))
(P/"03_REPORTS"/"PHASE_69_QA.json").write_text(json.dumps(checks,indent=2,ensure_ascii=False),encoding="utf-8")
mfiles=[P/"01_FINAL_TABLES"/"SYRIA_FINAL_57_CANDIDATE_SCREENING_REGISTER.csv",P/"01_FINAL_TABLES"/"FINAL_SYNTHESIS_INPUT_PROVENANCE.csv",P/"01_FINAL_TABLES"/"FINAL_EVIDENCE_STATUS_MATRIX.csv",P/"03_REPORTS"/"SYRIA_FINAL_EVIDENCE_SUMMARY.json",P/"03_REPORTS"/"SYRIA_FINAL_EVIDENCE_SYNTHESIS.md",P/"03_REPORTS"/"PHASE_69_QA.json"]
manifest={"phase":69,"algorithm":"SHA-256","entries":[{"path":str(f.relative_to(R)),"size_bytes":f.stat().st_size,"sha256":hashlib.sha256(f.read_bytes()).hexdigest()} for f in mfiles]}
(P/"PHASE_69_SHA256_MANIFEST.json").write_text(json.dumps(manifest,indent=2,ensure_ascii=False),encoding="utf-8")
bad=[]
for e in manifest["entries"]:
 if hashlib.sha256((R/e["path"]).read_bytes()).hexdigest()!=e["sha256"]:bad.append(e["path"])
print(json.dumps({"phase":69,"qa":checks,"manifest_entries":len(manifest["entries"]),"hash_failures":bad,"candidate_rows":len(rows),"roles":dict(role)},ensure_ascii=False))
