import json,hashlib
from pathlib import Path
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
p=root/"PHASE_16_RECENT_IMAGERY_PROTECTED_AREA_REVIEW"
m=json.loads((p/"00_CONTROL/PHASE_16_SHA256_MANIFEST.json").read_text())
bad=[]
for x in m["files"]:
 f=root/x["path"]
 if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=x["sha256"]:bad.append(x["path"])
q=json.loads((p/"00_CONTROL/PHASE16_QA_VERIFICATION.json").read_text())
print("MANIFEST_FILES",len(m["files"]),"HASH_FAILURES",len(bad))
print("QA_STATUS",q["status"],"CANDIDATES",q["candidate_rows"],"UNIQUE",q["unique_candidate_ids"])
print("SCENE_COVERAGE",q["sites_with_sentinel2_scene_footprint"],"NO_SCENE",q["sites_without_scene_footprint"])
print("PROTECTED_FEATURES",q["protected_area_features_retrieved"],"REVIEW_FLAGS",q["sites_with_polygon_or_point_review_flags"])
print("INVALID_GEOMETRIES",q["candidate_gpkg_invalid_geometries"],"ALL_NOT_APPROVED",q["all_sites_not_approved"])
print("PHASE15_INTEGRITY",q["phase15_manifest_post"]["all_pass"],"OUTPUT_HASH_FAILURES",bad)
