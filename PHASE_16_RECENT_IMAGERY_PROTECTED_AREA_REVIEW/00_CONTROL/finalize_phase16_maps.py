from pathlib import Path
import geopandas as gpd, pandas as pd, matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from shapely.ops import unary_union
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=ROOT/"PHASE_16_RECENT_IMAGERY_PROTECTED_AREA_REVIEW"
cand=gpd.read_file(P/"04_SITE_REVIEW/PHASE16_SITE_REVIEW.gpkg").to_crs(6933)
pa=gpd.read_file(P/"03_PROTECTED_AREAS/WDPCA_LOCAL_QUERY_GEOMETRIES.gpkg").to_crs(6933)
boundary=ROOT/"01_DATA_RAW/BOUNDARIES/NE_10M_ADMIN_0_COUNTRIES_5_1_1/ne_10m_admin_0_countries.shp"
b=gpd.read_file(boundary)
name=next(c for c in ["ADMIN","NAME","SOVEREIGNT"] if c in b.columns)
syria=b[b[name].astype(str).str.contains("Syria",case=False,na=False)].to_crs(6933)
# Restrict plotted PA features to within 5 km of any candidate; retain all in source GPKG.
buf=unary_union(cand.geometry).buffer(5000)
near=pa[pa.intersects(buf)]
fig,ax=plt.subplots(figsize=(11,12))
syria.boundary.plot(ax=ax,color="#333333",linewidth=.9)
pol=near[near.geometry.geom_type.isin(["Polygon","MultiPolygon"])]
pts=near[near.geometry.geom_type.isin(["Point","MultiPoint"])]
if len(pol):pol.plot(ax=ax,facecolor="#D95F5F",edgecolor="#9E2A2B",alpha=.35,linewidth=.6)
if len(pts):pts.plot(ax=ax,color="#9467BD",markersize=18,marker="^")
res=cand[cand.candidate_role=="RESERVE"]; prim=cand[cand.candidate_role=="PRIMARY"]
if len(res):res.plot(ax=ax,color="#4C78A8",edgecolor="white",linewidth=.3,markersize=28)
if len(prim):prim.plot(ax=ax,color="#F28E2B",edgecolor="white",linewidth=.3,markersize=32)
flag=cand[cand.protected_area_review_status.isin(["REVIEW_REQUIRED","NEARBY_POINT_REVIEW"])]
if len(flag):flag.plot(ax=ax,facecolor="none",edgecolor="#D62728",linewidth=1.5,markersize=90)
handles=[
 Patch(facecolor="#4C78A8",label="Reserve candidates"),
 Patch(facecolor="#F28E2B",label="Primary candidates"),
 Patch(facecolor="#D95F5F",alpha=.35,edgecolor="#9E2A2B",label="WDPCA protected-area polygons (within 5 km)"),
 Line2D([0],[0],marker="^",color="w",markerfacecolor="#9467BD",markersize=7,label="WDPCA point records"),
 Line2D([0],[0],marker="o",color="#D62728",markerfacecolor="none",markersize=9,label="Site requiring protected-area review")]
ax.set_xlim(syria.total_bounds[0]-10000,syria.total_bounds[2]+10000)
ax.set_ylim(syria.total_bounds[1]-10000,syria.total_bounds[3]+10000)
ax.set_title("Syria pilot candidates — protected-area desktop screening\nWDPCA query features shown only within 5 km of candidate sites")
ax.set_axis_off();ax.legend(handles=handles,loc="lower left",fontsize=8,frameon=True);fig.tight_layout()
fig.savefig(P/"05_MAPS/PHASE16_PROTECTED_AREA_SITE_SCREENING.png",dpi=300,bbox_inches="tight");plt.close(fig)
# Scene availability map.
fig,ax=plt.subplots(figsize=(11,12))
syria.boundary.plot(ax=ax,color="#333333",linewidth=.9)
yes=cand[cand.scene_count_found>0]; no=cand[cand.scene_count_found==0]
if len(yes):yes.plot(ax=ax,color="#2A9D8F",edgecolor="white",linewidth=.3,markersize=30)
if len(no):no.plot(ax=ax,color="#E76F51",edgecolor="white",linewidth=.3,markersize=35)
handles=[Patch(facecolor="#2A9D8F",label="At least one Sentinel-2 footprint match"),Patch(facecolor="#E76F51",label="No matching scene in queried catalogue subset")]
ax.set_xlim(syria.total_bounds[0]-10000,syria.total_bounds[2]+10000);ax.set_ylim(syria.total_bounds[1]-10000,syria.total_bounds[3]+10000)
ax.set_title("Sentinel-2 L2A scene-footprint availability — candidate sites\n26 Nov 2025 to 26 Nov 2026; scene-level cloud filter <60%")
ax.set_axis_off();ax.legend(handles=handles,loc="lower left",fontsize=8);fig.tight_layout()
fig.savefig(P/"05_MAPS/PHASE16_SENTINEL2_COVERAGE.png",dpi=300,bbox_inches="tight");plt.close(fig)
# Concise site flags table.
reg=pd.read_csv(P/"04_SITE_REVIEW/PHASE16_SITE_REVIEW_REGISTER.csv")
flags=reg[reg.protected_area_review_status!="NO_MATCH_IN_QUERY_AREA_NOT_CLEARANCE"]
flags[["candidate_id","candidate_role","protected_area_review_status","protected_polygon_intersections","protected_polygon_nearby_5km","protected_point_nearby_5km","permission_status","safety_status","field_status"]].to_csv(P/"04_SITE_REVIEW/PHASE16_FLAGGED_SITES.csv",index=False)
print("MAPS_OK",len(cand),"PA_NEAR_5KM",len(near),"FLAGGED_SITES",len(flags),"NO_SCENE",int((reg.scene_count_found==0).sum()))
print(flags[["candidate_id","protected_area_review_status"]].to_string(index=False))
