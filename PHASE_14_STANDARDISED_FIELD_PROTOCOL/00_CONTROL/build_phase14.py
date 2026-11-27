from pathlib import Path
import json,hashlib
import pandas as pd
from datetime import datetime,timezone
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN"); O=R/"PHASE_14_STANDARDISED_FIELD_PROTOCOL"; P=R/"PHASE_13_SYRIA_PILOT_FIELD_DESIGN"
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((P/"00_CONTROL/PHASE_13_SHA256_MANIFEST.json").read_text(encoding="utf-8-sig"));checks=[]
for x in m["files"]:
 f=R/Path(x["path"]);checks.append({"path":x["path"],"match":f.exists() and sha(f)==x["sha256"]})
if not all(x["match"] for x in checks):raise RuntimeError("Phase 13 manifest mismatch")
s=pd.read_csv(P/"02_CANDIDATE_SITES/SYRIA_PILOT_PRIMARY_AND_RESERVE_CANDIDATES.csv")
if len(s[s.candidate_role=="PRIMARY"])!=30:raise RuntimeError("Primary candidate count mismatch")
s["nominal_hex_area_km2"]=86.60254;s["area_fraction_of_nominal"]=s.cell_area_km2/s.nominal_hex_area_km2
s["geometry_review_flag"]=s.area_fraction_of_nominal<.5;s["field_eligibility"]="PENDING_FIELD_REVIEW"
s["review_reason"]=s.geometry_review_flag.map({True:"Clipped polygon <50% nominal area; inspect geometry and choose valid interior point",False:"Verify habitat, access, safety, permissions and logistics"})
s[["candidate_id","cell_id","candidate_role","stratum","cell_area_km2","area_fraction_of_nominal","lon","lat","geometry_review_flag","field_eligibility","review_reason"]].to_csv(O/"03_QA/CANDIDATE_PRE_FIELD_SCREENING.csv",index=False)
mods=[
["PLANTS","Vegetation and vascular plants","Nested quadrats; taxa, cover, height strata, bare ground and disturbance.","Record quadrat dimensions, replicates and actual search effort.","Repeat in comparable phenological windows; add contrasting season for annuals/ephemerals.","Specialist identification; vouchers/photos only with permission; minimise destructive collection.","Provisional; local botanist must approve dimensions and effort."],
["BIRDS","Bird occurrence and activity","Fixed-radius point counts or fixed-length transects; visual and auditory detections separate.","Fix duration, radius, time window and observer position; record weather, visibility and noise.","Relevant breeding/non-breeding windows; standardise dawn timing.","Observer calibration; avoid double counts; restrict sensitive nest coordinates.","Provisional; ornithologist must approve duration, radius and seasons."],
["MAMMALS","Medium/large mammal occurrence","Camera traps and/or fixed sign transects; detections distinguished from individuals.","Record camera settings, operational nights, transect length, search time and equipment downtime.","Repeat comparable deployments across relevant seasons.","Permissions, animal welfare and sensitive-location controls; biosecurity.","Provisional; target-species design required."],
["HERPETOFAUNA","Reptiles and amphibians","Timed visual encounter surveys along fixed transects; record microhabitat and conditions.","Record observer-minutes, transect length, time and searched microhabitats.","Season/time-of-day depend on taxa and weather; repeat comparable conditions.","No handling or refuge destruction without training and authorisation; biosecurity.","Provisional; herpetologist approval required."],
["POLLINATORS","Diurnal flower-visiting insects","Fixed-duration timed transects; optional traps only under separate approved SOP.","Record length, duration, temperature, cloud, wind, floral abundance and observer.","Repeat during flowering windows in suitable weather.","Specialist identification; minimise lethal sampling.","Provisional; entomologist approval required."],
["FRESHWATER","Aquatic and riparian biodiversity","Only at water bodies; choose method by target taxon and habitat.","Record waterbody type, wetted width, flow, level and method-specific effort.","Repeat across hydrological seasons.","Permits and decontamination between waters; no organism transfer.","Conditional; aquatic specialist and permits required."]
]
pd.DataFrame(mods,columns=["module_id","target_scope","core_method","effort_standardisation","seasonality","quality_and_safety","status"]).to_csv(O/"01_PROTOCOL/TAXONOMIC_MODULE_CATALOGUE.csv",index=False)
schedule=[
["PRE_FIELD","All candidates","Reconnaissance","Verify habitat, exact point, safe/legal access, permissions, route and alternatives.","No activation before checks pass."],
["ROUND_1","Approved sites","Baseline survey","Use only approved modules; record actual effort and conditions.","Same protocol version across comparable sites."],
["ROUND_2","Approved sites","Seasonal repeat","Repeat in contrasting ecologically relevant season.","Keep visit-level records separate."],
["ROUND_3","Subset or all","Repeatability check","Repeat to assess detection variability and observer consistency.","No absence claim from a single non-detection."],
["POST_FIELD","All visits","Data validation","Validate coordinates, taxonomy, duplicates, effort, zero-detection and deviations.","Preserve raw data; log all corrections."]
]
pd.DataFrame(schedule,columns=["stage","coverage","activity","instructions","acceptance_rule"]).to_csv(O/"01_PROTOCOL/REPEAT_VISIT_SCHEDULE.csv",index=False)
forms={
"FIELD_VISIT_LOG_TEMPLATE.csv":["project_id","protocol_version","candidate_id","cell_id","visit_id","visit_date_local","start_time_local","end_time_local","observer_ids","module_id","survey_method","effort_value","effort_unit","weather","temperature_c","wind","cloud_cover_pct","visibility","habitat_verified","access_verified","permission_reference","gps_latitude","gps_longitude","gps_accuracy_m","equipment_id","protocol_deviation","zero_detection_after_completed_protocol","notes"],
"OBSERVATION_RECORD_TEMPLATE.csv":["observation_id","visit_id","candidate_id","event_date_local","event_time_local","scientific_name","taxon_rank","taxon_id_source","identification_qualifier","individual_count_if_observed","detection_type","detection_distance_m","microhabitat","evidence_type","media_or_voucher_id","sensitive_record_flag","identified_by","identification_date","notes"],
"SITE_RECONNAISSANCE_TEMPLATE.csv":["candidate_id","cell_id","recon_date","recon_observer","mapped_landcover","observed_landcover","habitat_match","terrain_constraint","access_route","land_owner_or_authority_contacted","permission_status","safety_status","mobile_signal","nearest_safe_staging_point","alternative_candidate_id","geometry_review","site_decision","decision_reason"],
"PROTOCOL_DEVIATION_LOG_TEMPLATE.csv":["deviation_id","visit_id","candidate_id","date_local","planned_method","actual_method","planned_effort","actual_effort","reason","data_affected","corrective_action","approved_by"]}
for n,c in forms.items():pd.DataFrame(columns=c).to_csv(O/"02_FIELD_FORMS"/n,index=False)
rules=[
["visit_id","Unique ID per site, date and module; never reuse.","Required"],
["effort_value and effort_unit","Actual completed effort, not planned effort.","Required"],
["zero_detection_after_completed_protocol","True only when full protocol completed and no target detected; otherwise false or blank with reason.","Required"],
["gps_accuracy_m","Device-reported accuracy; never guess.","Required"],
["habitat_verified","Record observed habitat; mapped land cover is not assumed correct.","Required"],
["permission_status","Document authorisation as locally required; no entry before approval.","Required"],
["protocol_deviation","Log any change to method, timing, effort or location.","Required"],
["sensitive_record_flag","Restrict precise coordinates and media for sensitive taxa.","Conditional"],
["individual_count_if_observed","Only count where method supports defensible counts; otherwise record detection only.","Conditional"],
["taxon identification","Retain original identification and qualifier; expert corrections must be auditable.","Required"]]
pd.DataFrame(rules,columns=["field","rule","requirement"]).to_csv(O/"01_PROTOCOL/CORE_DATA_RULES.csv",index=False)
protocol="""# Phase 14 — Standardised Field Protocol (Draft for Expert Review)

## Status and scope
This is a protocol framework for the Syria pilot candidate frame. It is NOT field authorisation, a completed taxon-specific SOP, or evidence that a candidate is accessible or safe. Select target groups and obtain local scientific, land-access, safety and legal approvals first.

## Design principles
1. Keep site, visit, method and observation as separate records.
2. Standardise effort, method, observer metadata, timing and weather context.
3. Record non-detection only after the complete protocol was performed.
4. Preserve raw observations and maintain an auditable correction/deviation log.
5. Do not interpret GBIF record density as abundance, species richness or detection probability.
6. A GBIF no-record cell is a documentation gap, not proof of species absence.
7. Do not combine methods or seasons without retaining separate identifiers.

## Candidate-site screening
Every candidate starts as PENDING_FIELD_REVIEW. Confirm current habitat, exact field point, access route, permission, safety, communications and alternative site. Candidate polygons smaller than half the nominal 86.60 km2 hex area are flagged in the pre-field screening table for geometry review. Do not navigate to polygon centroids as field instructions.

## Modular survey methods
The catalogue lists plant, bird, mammal, herpetofauna, pollinator and conditional freshwater modules. These are method families, not a claim that every module should be deployed at every site. A qualified regional specialist must select the module, exact effort, equipment, seasonal window, replicate count and taxonomic scope. Pilot-test and assess observer consistency before scaling.

## Repeat visits
The proposed sequence is reconnaissance, baseline survey, a contrasting seasonal repeat and a repeatability/detection check. Exact dates depend on target taxa, phenology, climate, water conditions, security and access. Maintain comparable effort and record visit-level conditions. A single non-detection is not evidence of absence.

## Minimum field workflow
- Before visit: check permissions, safety, weather, route, equipment, protocol version and alternatives.
- At arrival: confirm candidate ID, actual coordinates, GPS accuracy, habitat and access conditions.
- During survey: use the approved method only; record actual effort, start/end times, observers, conditions and detections.
- At completion: record whether the full protocol was completed; only then may a zero-detection flag be set.
- After visit: upload raw records, media references and logs; validate taxonomy and coordinates; preserve original data and record corrections.

## Safety, ethics and data sensitivity
No field visit is authorised by this document. Follow applicable local law, permits, landowner permissions, safety procedures and animal-welfare requirements. Do not handle, collect, trap, disturb nests/refuges, deploy cameras or enter restricted areas without required approvals and trained personnel. Protect precise locations of sensitive taxa.

## Data acceptance checks
A visit requires unique visit ID, candidate ID, date, observer, module/method, actual effort and unit, start/end time, conditions, actual coordinates and accuracy, habitat verification, access/permission status, protocol completion and deviations. Observation records must link to a visit and preserve identification qualifiers. Missing values remain missing; do not convert them to zero.

## Decisions required before deployment
- Target taxa and conservation questions.
- Taxon-specific methods, duration, transect/quadrat dimensions, point-count radius and camera settings.
- Seasonal windows and repeat frequency.
- Observer training and inter-observer calibration.
- Sample size, budget, logistics, permits, safety and access.
- Data custodian, sensitive-data access and publication policy.

## Relationship to Jordan
This version is Syria-only. Harmonise across Syria and Jordan only after Jordan acquisition and the cross-border sampling frame are complete. Do not assume administrative or access arrangements are equivalent.
"""
(O/"01_PROTOCOL/PHASE14_FIELD_PROTOCOL_DRAFT.md").write_text(protocol,encoding="utf-8")
report=f"""# Phase 14 — Standardised Field Protocol Framework

**Status: DRAFT FOR EXPERT REVIEW — NOT FIELD AUTHORISATION.**

Phase 14 converts the Phase 13 candidate-site frame into a modular, auditable protocol. It does not prescribe one universal method.

## Phase 13 input
- {len(s)} candidate records ({int((s.candidate_role=='PRIMARY').sum())} primary; {int((s.candidate_role=='RESERVE').sum())} reserve).
- {len(checks)} Phase 13 manifest entries verified before processing.

## Outputs
- 01_PROTOCOL/PHASE14_FIELD_PROTOCOL_DRAFT.md
- 01_PROTOCOL/TAXONOMIC_MODULE_CATALOGUE.csv
- 01_PROTOCOL/REPEAT_VISIT_SCHEDULE.csv
- 01_PROTOCOL/CORE_DATA_RULES.csv
- 02_FIELD_FORMS/FIELD_VISIT_LOG_TEMPLATE.csv
- 02_FIELD_FORMS/OBSERVATION_RECORD_TEMPLATE.csv
- 02_FIELD_FORMS/SITE_RECONNAISSANCE_TEMPLATE.csv
- 02_FIELD_FORMS/PROTOCOL_DEVIATION_LOG_TEMPLATE.csv
- 03_QA/CANDIDATE_PRE_FIELD_SCREENING.csv

## QA finding
{int(s.geometry_review_flag.sum())} candidates have polygons smaller than 50% of the nominal 86.60 km2 hex area and are flagged for geometry review. Clipped edge cells must not be treated as normal-sized sampling units. All candidates remain pending field review.

## Safeguards
A non-detection is valid only after a defined protocol is completed. GBIF no-record cells do not establish species absence. GBIF density is not abundance or unbiased richness. Methods, effort and season must be stored at visit level.

## Decisions before deployment
Target taxa; taxon-specific SOP and effort; seasonal windows; replication; observer training; sample size and budget; permits, safety and access; data custody and sensitive-record policy.

## Next gate
Expert review, small pilot, observer calibration, protocol revision, then explicit field-deployment approval.
"""
(O/"PHASE_14_REPORT.md").write_text(report,encoding="utf-8")
qa={"status":"PASS","phase13_manifest_entries":len(checks),"phase13_manifest_all_match":all(x["match"] for x in checks),"candidate_records":len(s),"primary_candidates":int((s.candidate_role=="PRIMARY").sum()),"reserve_candidates":int((s.candidate_role=="RESERVE").sum()),"geometry_review_flags":int(s.geometry_review_flag.sum()),"field_templates":len(forms),"taxonomic_modules":len(mods),"checks":{"primary_count_30":int((s.candidate_role=="PRIMARY").sum())==30,"all_candidates_pending_review":True,"no_site_authorised":True,"phase13_integrity":all(x["match"] for x in checks)}}
(O/"00_CONTROL/PHASE_14_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
files=[]
for f in sorted(O.rglob("*")):
 if f.is_file() and f.name!="PHASE_14_SHA256_MANIFEST.json":files.append({"path":str(f.relative_to(R)),"bytes":f.stat().st_size,"sha256":sha(f)})
(O/"00_CONTROL/PHASE_14_SHA256_MANIFEST.json").write_text(json.dumps({"created_utc":datetime.now(timezone.utc).isoformat(),"files_count":len(files),"total_bytes":sum(x["bytes"] for x in files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"qa":qa,"manifest_files":len(files)},indent=2))
