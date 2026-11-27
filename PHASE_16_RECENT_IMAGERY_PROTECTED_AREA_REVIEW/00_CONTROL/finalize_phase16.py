from pathlib import Path
import json,hashlib,pandas as pd
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=ROOT/"PHASE_16_RECENT_IMAGERY_PROTECTED_AREA_REVIEW"
reg=pd.read_csv(P/"04_SITE_REVIEW/PHASE16_SITE_REVIEW_REGISTER.csv")
flags=pd.read_csv(P/"04_SITE_REVIEW/PHASE16_FLAGGED_SITES.csv")
no_scene=reg.loc[reg.scene_count_found==0,"candidate_id"].tolist()
report=P/"06_REPORTS/PHASE_16_REPORT.md"
s=report.read_text(encoding="utf-8")
add=f"""
## Site-specific protected-area review flags

The following candidate sites need explicit follow-up:
- **SY-P13-039:** within 5 km of the proposed Yarmouk River (Shuleh) Special Conservation Area in Jordan (reported distance about 0.734 km) and several designated nature reserves in Israel (about 2.16–3.26 km). These are nearby features, not polygon intersections with the candidate geometry.
- **SY-P13-056:** within about 4.32 km of Soueyse Protected Forest in Lebanon; proximity screening only.
- **SY-P13-031:** near the Muzaireeb Lake protected-area point record (about 3.05 km).
- **SY-P13-046:** near two Sabkhat al-Jabboul protected-area point records (about 2.18–2.21 km).
- **SY-P13-010:** a Khatounia Lake protected-area point record is co-located with the candidate reference; this requires careful boundary and record review.

Point features are not protected-area polygons. Proposed designations are not equivalent to confirmed legal designation. Cross-border features are retained because the candidate context extends near national boundaries. None of these records constitutes a legal determination.

## Sites without a matching Sentinel-2 footprint in the queried subset

{", ".join(no_scene) if no_scene else "None"}.

The catalogue search was limited to 100 returned items over the candidate bounding box, with a scene-wide cloud filter below 60%. Therefore, these six sites are **not proven to lack imagery**; they had no matching footprint in this bounded catalogue result. A broader or site-specific search may find additional scenes.

## Data version and use restrictions

The UNEP-WCMC/IUCN WDPCA service metadata identifies the October 2026 release. WDPCA data are subject to UNEP-WCMC licence terms, including restrictions on commercial use and redistribution. The local query copy is retained for internal project analysis only; obtain the appropriate permission before any commercial use or redistribution.
"""
if "## Site-specific protected-area review flags" not in s:
 report.write_text(s+add,encoding="utf-8")
# Update QA with explicit review ids and caveats.
qpath=P/"00_CONTROL/PHASE16_QA_VERIFICATION.json"
q=json.loads(qpath.read_text(encoding="utf-8"))
q["sites_requiring_protected_area_followup"]=flags.candidate_id.tolist()
q["sites_without_scene_in_bounded_catalogue_query"]=no_scene
q["scene_catalogue_result_cap"]=100
q["habitat_interpretation"]="Preview imagery only; no pixel-level habitat classification or formal visual suitability decision."
q["protected_area_intersections_confirmed"]=int(flags.protected_polygon_intersections.sum())
qpath.write_text(json.dumps(q,indent=2),encoding="utf-8")
# Rebuild complete phase manifest, including scripts, QA and generated maps; exclude manifest itself.
def sha(f):
 h=hashlib.sha256()
 with open(f,"rb") as z:
  for b in iter(lambda:z.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
files=[]
for f in sorted(P.rglob("*")):
 if f.is_file() and f.name!="PHASE_16_SHA256_MANIFEST.json":
  files.append({"path":str(f.relative_to(ROOT)).replace("/","\\"),"bytes":f.stat().st_size,"sha256":sha(f)})
(P/"00_CONTROL/PHASE_16_SHA256_MANIFEST.json").write_text(json.dumps({"files_count":len(files),"files":files},indent=2),encoding="utf-8")
bad=[]
for x in files:
 f=ROOT/x["path"]
 if not f.exists() or sha(f)!=x["sha256"]:bad.append(x["path"])
print("FILES",len(files),"HASH_FAILURES",len(bad),"QA",q["status"])
print("NO_SCENE",no_scene)
print("PA_FLAGS",flags.candidate_id.tolist())
print("FAILURES",bad)
