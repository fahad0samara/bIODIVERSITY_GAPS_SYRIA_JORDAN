from pathlib import Path
import json,hashlib,requests,sys,time
import pandas as pd
import geopandas as gpd
from shapely.geometry import box,Point,shape
from shapely.ops import unary_union
from pystac_client import Client
import planetary_computer as pc
from PIL import Image,ImageOps,ImageDraw
import matplotlib.pyplot as plt
from io import BytesIO

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P15=ROOT/"PHASE_15_FIELD_SITE_VALIDATION_RECONNAISSANCE"
OUT=ROOT/"PHASE_16_RECENT_IMAGERY_PROTECTED_AREA_REVIEW"
def sha(p):
 h=hashlib.sha256()
 with open(p,"rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def verify_manifest(mp):
 m=json.loads(mp.read_text(encoding="utf-8")); bad=[]
 for x in m["files"]:
  f=ROOT/x["path"]
  if not f.exists() or f.stat().st_size!=x["bytes"] or sha(f)!=x["sha256"]:bad.append(x["path"])
 return {"files":len(m["files"]),"failures":bad,"all_pass":not bad}
m15=verify_manifest(P15/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json")
if not m15["all_pass"]:raise RuntimeError("Phase15 manifest failed")
cand=gpd.read_file(P15/"01_GEOMETRY_AUDIT/PHASE15_CANDIDATE_GEOMETRY_AUDIT.gpkg").to_crs(4326)
if len(cand)!=57:raise RuntimeError("Expected 57 candidate sites")
# Sentinel-2 L2A STAC scene catalogue, last 12 months from 2026-11-26.
catalog=Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
geom=unary_union([g.buffer(0.015) for g in cand.geometry]) # ~1.5km context in geographic CRS
bb=cand.total_bounds
search=catalog.search(collections=["sentinel-2-l2a"],bbox=[bb[0]-0.02,bb[1]-0.02,bb[2]+0.02,bb[3]+0.02],
 datetime="2025-11-26T00:00:00Z/2026-11-26T23:59:59Z",
 query={"eo:cloud_cover":{"lt":60}},max_items=100)
print("STAC search started",flush=True)
items=list(search.items())
print("STAC items retrieved",len(items),flush=True)
# retain only scenes intersecting at least one candidate site
scene_rows=[]
for it in items:
 ig=shape(it.geometry) if it.geometry else None
 if ig is None:continue
 if not ig.intersects(geom):continue
 scene_rows.append({"scene_id":it.id,"datetime":it.datetime.isoformat() if it.datetime else None,
  "cloud_cover_scene_pct":it.properties.get("eo:cloud_cover"),"platform":it.properties.get("platform"),
  "mgrs_tile":it.properties.get("s2:mgrs_tile"),"processing_baseline":it.properties.get("s2:processing_baseline"),
  "geometry":ig,"assets":it.assets})
# site-scene coverage by footprint; choose latest, then lower cloud, retaining 5 scenes.
site_rows=[]; chosen={}
for _,r in cand.iterrows():
 pt=r.geometry.representative_point()
 matched=[]
 for s in scene_rows:
  if s["geometry"].covers(pt):
   matched.append(s)
 matched.sort(key=lambda x:(x["datetime"] or "",-(x["cloud_cover_scene_pct"] or 100)),reverse=True)
 for rank,s in enumerate(matched[:5],1):
  site_rows.append({"candidate_id":r.candidate_id,"candidate_role":r.candidate_role,"scene_rank":rank,
   "scene_id":s["scene_id"],"acquisition_datetime":s["datetime"],"scene_cloud_cover_pct":s["cloud_cover_scene_pct"],
   "platform":s["platform"],"mgrs_tile":s["mgrs_tile"],"footprint_covers_site_reference":True,
   "cloud_metric_scope":"whole Sentinel-2 scene, not local cloud at site"})
 if matched:chosen[r.candidate_id]=matched[0]
# scene register dedup
pd.DataFrame([{"scene_id":s["scene_id"],"datetime":s["datetime"],"cloud_cover_scene_pct":s["cloud_cover_scene_pct"],
 "platform":s["platform"],"mgrs_tile":s["mgrs_tile"]} for s in scene_rows]).drop_duplicates("scene_id").to_csv(OUT/"01_SATELLITE_CATALOGUE/SENTINEL2_SCENE_CATALOGUE.csv",index=False)
site_scene=pd.DataFrame(site_rows)
site_scene.to_csv(OUT/"01_SATELLITE_CATALOGUE/SITE_SCENE_COVERAGE.csv",index=False)
# Download one preview for each unique selected scene, and create a thumbnail contact sheet.
thumb_dir=OUT/"02_HABITAT_SCREENING/PREVIEW_IMAGES";thumb_dir.mkdir(parents=True,exist_ok=True)
scene_thumb={}
for cid,s in chosen.items():
 sid=s["scene_id"]
 if sid in scene_thumb:continue
 item=next(x for x in items if x.id==sid)
 item=pc.sign(item)
 asset=item.assets.get("rendered_preview") or item.assets.get("visual")
 if asset is None:continue
 try:
  resp=requests.get(asset.href,timeout=45);resp.raise_for_status()
  im=Image.open(BytesIO(resp.content)).convert("RGB")
  dest=thumb_dir/(sid.replace("/","_")+".jpg")
  im.save(dest,quality=90)
  scene_thumb[sid]=str(dest)
 except Exception as e:
  scene_thumb[sid]="DOWNLOAD_FAILED: "+str(e)[:160]
# protected areas: official UNEP-WCMC/IUCN WDPCA service, monthly latest.
base="https://data-gis.unep-wcmc.org/server/rest/services/ProtectedSites/The_World_Database_of_Protected_Areas/FeatureServer"
bbox=cand.total_bounds
# pad 0.15 degrees around all sites; query both polygon and point representations.
env=box(bbox[0]-0.15,bbox[1]-0.15,bbox[2]+0.15,bbox[3]+0.15)
env_esri={"xmin":env.bounds[0],"ymin":env.bounds[1],"xmax":env.bounds[2],"ymax":env.bounds[3],"spatialReference":{"wkid":4326}}
protected=[]
for layer in [1,0]:
 url=f"{base}/{layer}"
 meta=requests.get(url,params={"f":"json"},timeout=60);meta.raise_for_status();meta=meta.json()
 idfield=meta.get("objectIdField","objectid")
 params={"f":"json","where":"1=1","geometry":json.dumps(env_esri),"geometryType":"esriGeometryEnvelope",
  "inSR":4326,"spatialRel":"esriSpatialRelIntersects","returnIdsOnly":"true"}
 res=requests.get(url+"/query",params=params,timeout=120);res.raise_for_status();ids=res.json().get("objectIds",[]) or []
 for start in range(0,len(ids),500):
  batch=ids[start:start+500]
  q=requests.get(url+"/query",params={"f":"geojson","objectIds":",".join(map(str,batch)),
    "outFields":"objectid,site_id,site_type,name_eng,name,desig,desig_eng,desig_type,iucn_cat,realm,status,status_yr,iso3,prnt_iso3",
    "returnGeometry":"true","outSR":4326},timeout=120)
  q.raise_for_status(); data=q.json()
  for feat in data.get("features",[]):
   try:
    geom_pa=shape(feat["geometry"]); props=feat.get("properties",{})
    protected.append({"layer_type":"polygon" if layer==1 else "point","geometry":geom_pa,"properties":props})
   except Exception:pass
# Assess site-level spatial relationships; point PAs only proximity flag, not boundary intersection.
pa_rows=[]
for _,r in cand.iterrows():
 site=r.geometry
 for pa in protected:
  pg=pa["geometry"]; props=pa["properties"]
  intersects=site.intersects(pg)
  distance=site.distance(pg)*111.32 if not intersects else 0.0
  if intersects or distance<=5:
   pa_rows.append({"candidate_id":r.candidate_id,"pa_layer_geometry":pa["layer_type"],
    "protected_area_name":props.get("name_eng") or props.get("name"),
    "designation":props.get("desig_eng") or props.get("desig"),
    "iucn_category":props.get("iucn_cat"),"status":props.get("status"),"status_year":props.get("status_yr"),
    "iso3":props.get("iso3"),"site_id":props.get("site_id"),
    "polygon_intersection":bool(intersects and pa["layer_type"]=="polygon"),
    "approx_distance_km":round(distance,3),
    "screening_note":"Spatial screening only; not a legal boundary or access determination."})
pd.DataFrame(pa_rows).to_csv(OUT/"03_PROTECTED_AREAS/CANDIDATE_PROTECTED_AREA_INTERSECTIONS.csv",index=False)
# Preserve locally queried WDPCA geometries for internal spatial review only.
if protected:
 pa_gdf=gpd.GeoDataFrame([{"layer_type":x["layer_type"],**{k:v for k,v in x["properties"].items() if isinstance(v,(str,int,float,bool)) and v is not None},"geometry":x["geometry"]} for x in protected],geometry="geometry",crs="EPSG:4326")
 pa_gdf.to_file(OUT/"03_PROTECTED_AREAS/WDPCA_LOCAL_QUERY_GEOMETRIES.gpkg",layer="wdpca_query_features",driver="GPKG")
# Write per-site summary; lack of returned PA does not mean unrestricted.
pa_df=pd.DataFrame(pa_rows)
summ=[]
for _,r in cand.iterrows():
 x=pa_df[pa_df.candidate_id==r.candidate_id] if len(pa_df) else pd.DataFrame()
 poly=x[x.pa_layer_geometry=="polygon"] if len(x) else x
 pts=x[x.pa_layer_geometry=="point"] if len(x) else x
 summ.append({"candidate_id":r.candidate_id,"candidate_role":r.candidate_role,
  "scene_count_found":int((site_scene.candidate_id==r.candidate_id).sum()),
  "best_scene_id":chosen[r.candidate_id]["scene_id"] if r.candidate_id in chosen else None,
  "best_scene_datetime":chosen[r.candidate_id]["datetime"] if r.candidate_id in chosen else None,
  "best_scene_cloud_cover_pct":chosen[r.candidate_id]["cloud_cover_scene_pct"] if r.candidate_id in chosen else None,
  "preview_file":scene_thumb.get(chosen[r.candidate_id]["scene_id"]) if r.candidate_id in chosen else None,
  "protected_polygon_intersections":int(poly.polygon_intersection.sum()) if len(poly) else 0,
  "protected_polygon_nearby_5km":int(len(poly)),
  "protected_point_nearby_5km":int(len(pts)),
  "protected_area_review_status":"REVIEW_REQUIRED" if len(poly) else ("NEARBY_POINT_REVIEW" if len(pts) else "NO_MATCH_IN_QUERY_AREA_NOT_CLEARANCE"),
  "permission_status":"UNKNOWN","safety_status":"UNKNOWN","field_status":"NOT_APPROVED"})
site_summary=pd.DataFrame(summ)
site_summary.to_csv(OUT/"04_SITE_REVIEW/PHASE16_SITE_REVIEW_REGISTER.csv",index=False)
# Geospatial site review layer and protected-area context map.
site_geo=cand.merge(site_summary,on=["candidate_id","candidate_role"],how="left")
site_geo.to_file(OUT/"04_SITE_REVIEW/PHASE16_SITE_REVIEW.gpkg",layer="candidate_site_review",driver="GPKG")
fig,ax=plt.subplots(figsize=(13,10))
if protected:
 pa_poly=[x["geometry"] for x in protected if x["layer_type"]=="polygon"]
 pa_pts=[x["geometry"] for x in protected if x["layer_type"]=="point"]
 if pa_poly:gpd.GeoSeries(pa_poly,crs="EPSG:4326").plot(ax=ax,facecolor="#D62728",edgecolor="#8C1D18",alpha=.35,linewidth=.7,label="WDPCA protected-area polygons")
 if pa_pts:gpd.GeoSeries(pa_pts,crs="EPSG:4326").plot(ax=ax,color="#9467BD",markersize=14,marker="^",label="WDPCA point records")
site_geo[site_geo.candidate_role=="RESERVE"].plot(ax=ax,color="#4C78A8",markersize=22,label="Reserve candidates")
site_geo[site_geo.candidate_role=="PRIMARY"].plot(ax=ax,color="#F58518",markersize=28,label="Primary candidates")
flag=site_geo[site_geo.protected_area_review_status.isin(["REVIEW_REQUIRED","NEARBY_POINT_REVIEW"])]
if len(flag):flag.plot(ax=ax,facecolor="none",edgecolor="#D62728",linewidth=1.5,markersize=75,label="Protected-area review flag")
ax.set_title("Syria pilot sites — Sentinel-2 and WDPCA desktop screen (not field clearance)")
ax.set_axis_off();ax.legend(loc="lower left",fontsize=8);fig.tight_layout()
fig.savefig(OUT/"05_MAPS/PHASE16_PROTECTED_AREA_SITE_SCREENING.png",dpi=300,bbox_inches="tight");plt.close(fig)
# Contact sheet from downloaded previews with candidate IDs.
tiles=[]
for _,r in site_summary.iterrows():
 p=r.preview_file
 if p and Path(p).exists():
  im=Image.open(p).convert("RGB"); im.thumbnail((260,190))
  canvas=Image.new("RGB",(280,230),"white"); canvas.paste(im,((280-im.width)//2,5))
  d=ImageDraw.Draw(canvas); d.text((8,200),f"{r.candidate_id} | {str(r.best_scene_datetime)[:10]}",fill="black")
  tiles.append(canvas)
if tiles:
 cols=4; rows=(len(tiles)+cols-1)//cols
 sheet=Image.new("RGB",(cols*280,rows*230),(235,235,235))
 for i,im in enumerate(tiles):sheet.paste(im,((i%cols)*280,(i//cols)*230))
 sheet.save(OUT/"05_MAPS/SENTINEL2_SITE_PREVIEW_CONTACT_SHEET.jpg",quality=90)
# CSV for scene coverage status and data access logs
acq={"sentinel2_catalog":"Microsoft Planetary Computer STAC / sentinel-2-l2a",
 "date_window_utc":"2025-11-26 through 2026-11-26","cloud_filter_scene_level_pct_lt":60,
 "catalogue_items_returned":len(items),"scene_footprints_intersecting_site_context":len(scene_rows),
 "unique_best_previews_downloaded":len(scene_thumb),"sites_with_scene_footprint":len(chosen),
 "preview_failures":sum(1 for v in scene_thumb.values() if str(v).startswith("DOWNLOAD_FAILED")),
 "protected_area_source":"UNEP-WCMC/IUCN WDPCA FeatureServer, latest published service",
 "protected_area_features_retrieved":len(protected),"protected_area_service_query_extent_wgs84":list(env.bounds),
 "protected_area_caveat":"No result is not legal clearance; source coverage, reporting and positional accuracy may be incomplete. Point records are proximity indicators, not polygon boundaries.",
 "license_caveat":"WDPCA materials are subject to UNEP-WCMC terms; non-commercial use only without prior written permission for commercial use; redistribution prohibited.",
 "phase15_manifest":m15}
(OUT/"00_CONTROL/PHASE16_ACQUISITION_SUMMARY.json").write_text(json.dumps(acq,indent=2),encoding="utf-8")
# Report
report=f"""# Phase 16 — Recent Satellite Habitat & Protected-Area Constraints

## Scope and status
Desktop screening of the 57 Phase 15 candidate sites. No site is authorised for fieldwork. Permission and safety remain UNKNOWN.

## Sentinel-2 L2A catalogue
- Time window: 26 November 2025–26 November 2026 (UTC).
- Scene-level cloud filter: less than 60%; this is not local cloud at a site.
- Catalogue items returned: {len(items)}.
- Distinct scene footprints intersecting candidate context: {len(scene_rows)}.
- Sites with at least one matching scene footprint: {len(chosen)}/57.
- Downloaded distinct best-scene preview images: {len(scene_thumb)}.
- Previews are browse imagery only. Scene cloud percentage is scene-wide; a footprint match does not guarantee cloud-free pixels, adequate radiometry, or complete site coverage. Do not interpret this as a formal habitat classification.

## Protected and conserved areas
The latest available UNEP-WCMC/IUCN WDPCA protected-area FeatureServer was queried spatially for polygon and point features around the candidate set. {len(protected)} features were returned in the padded query extent; {len(pa_rows)} site-feature proximity/intersection rows were generated.
- Polygon intersections are flagged separately from point records.
- A point record is not a legal boundary.
- No returned feature does not establish that a site is outside all protected, conserved, customary, private, military, or otherwise restricted land.
- The database is subject to UNEP-WCMC terms, including restrictions on commercial use and redistribution. Review the current licence before publication or use in commercial work.

## Site decisions
All 57 sites remain NOT_APPROVED. Protected-area matches require specialist and legal review. All other sites still require current land tenure/permissions, access, safety, and local authority checks.

## Interpretation limits
Sentinel-2 imagery can support a desktop visual review of surface cover but cannot by itself confirm species presence, habitat quality, land ownership, permission, safe access, or seasonal suitability. ESA WorldCover 2021 remains the baseline land-cover layer and is not replaced by scene thumbnails.

## Reproducibility
Input Phase 15 manifest verified: {m15['files']} files, failures: {len(m15['failures'])}. Acquisition and site-level outputs are retained in the phase folders; no upstream file was modified.
"""
(OUT/"06_REPORTS/PHASE_16_REPORT.md").write_text(report,encoding="utf-8")
# QA: upstream integrity, complete site coverage register, geometry and decision safeguards.
m15_post=verify_manifest(P15/"00_CONTROL/PHASE_15_SHA256_MANIFEST.json")
qa={
 "status":"PASS_WITH_COVERAGE_AND_LEGAL_REVIEW_LIMITATIONS" if m15_post["all_pass"] and len(site_summary)==57 else "FAIL",
 "candidate_rows":len(site_summary),"unique_candidate_ids":int(site_summary.candidate_id.nunique()),
 "sites_with_sentinel2_scene_footprint":int((site_summary.scene_count_found>0).sum()),
 "sites_without_scene_footprint":int((site_summary.scene_count_found==0).sum()),
 "protected_area_features_retrieved":len(protected),
 "sites_with_polygon_or_point_review_flags":int(site_summary.protected_area_review_status.isin(["REVIEW_REQUIRED","NEARBY_POINT_REVIEW"]).sum()),
 "candidate_gpkg_invalid_geometries":int((~site_geo.geometry.is_valid).sum()),
 "all_permissions_unknown":bool((site_summary.permission_status=="UNKNOWN").all()),
 "all_safety_unknown":bool((site_summary.safety_status=="UNKNOWN").all()),
 "all_sites_not_approved":bool((site_summary.field_status=="NOT_APPROVED").all()),
 "phase15_manifest_post":m15_post
}
(OUT/"00_CONTROL/PHASE16_QA_VERIFICATION.json").write_text(json.dumps(qa,indent=2),encoding="utf-8")
# manifest
files=[]
for f in sorted(OUT.rglob("*")):
 if f.is_file() and f.name!="PHASE_16_SHA256_MANIFEST.json":
  files.append({"path":str(f.relative_to(ROOT)).replace("/","\\"),"bytes":f.stat().st_size,"sha256":sha(f)})
(OUT/"00_CONTROL/PHASE_16_SHA256_MANIFEST.json").write_text(json.dumps({"files_count":len(files),"files":files},indent=2),encoding="utf-8")
print(json.dumps({"acquisition":acq,"site_summary_counts":site_summary.groupby("protected_area_review_status").size().to_dict(),
 "sites_with_scenes":len(chosen),"features":len(protected),"site_rows":len(pa_rows),"manifest_files":len(files)},indent=2))
