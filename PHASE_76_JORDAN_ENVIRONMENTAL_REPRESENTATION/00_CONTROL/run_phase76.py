from pathlib import Path
import geopandas as gpd,numpy as np,rasterio,json,datetime,requests,math,pandas as pd,hashlib
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_76_JORDAN_ENVIRONMENTAL_REPRESENTATION"
GRID=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg"
grid=gpd.read_file(GRID,layer="jordan_gbif_10km_hex_coverage")
n=len(grid);assert grid.cell_id.nunique()==n
bounds=grid.total_bounds;res=100.0
width=int(math.ceil((bounds[2]-bounds[0])/res));height=int(math.ceil((bounds[3]-bounds[1])/res))
transform=from_origin(bounds[0],bounds[3],res,res);crs=grid.crs
cell_ids=rasterize(((geom,int(i+1)) for i,geom in enumerate(grid.geometry)),out_shape=(height,width),transform=transform,fill=0,dtype="int32",all_touched=False)
profile={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"uint8","crs":crs,"transform":transform,"nodata":0,"compress":"DEFLATE","predictor":2,"tiled":True}
# ESA WorldCover 2021 v200 10m tiles covering Jordan bbox (3-degree tiles).
wc_tiles=["N27E033","N27E036","N27E039","N30E033","N30E036","N30E039","N33E033","N33E036","N33E039"]
wc=np.zeros((height,width),dtype="uint8");wc_sources=[]
for tile in wc_tiles:
 url=f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
 try:
  with rasterio.open(url) as src:
   tmp=np.zeros((height,width),dtype="uint8")
   reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=0,dst_transform=transform,dst_crs=crs,dst_nodata=0,resampling=Resampling.nearest)
   fill=(tmp>0)&(wc==0);wc[fill]=tmp[fill]
   wc_sources.append({"tile":tile,"url":url,"status":"READ_OK","crs":str(src.crs),"resolution":src.res,"etag":requests.head(url,timeout=30).headers.get("ETag")})
 except Exception as e: wc_sources.append({"tile":tile,"url":url,"status":"FAILED","error":repr(e)})
with rasterio.open(P/"03_HEX_ENVIRONMENT"/"JORDAN_WORLDCOVER_2021_100M_EQUALAREA.tif","w",**profile) as dst:dst.write(wc,1)
classes=[10,20,30,40,50,60,70,80,90,95,100]
names={10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare/sparse vegetation",70:"Snow and ice",80:"Permanent water",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}
valid=(cell_ids>0)&(wc>0)
pairs=cell_ids[valid].astype("int64")*101+wc[valid].astype("int64")
counts=np.bincount(pairs,minlength=(n+1)*101).reshape(n+1,101);total=counts.sum(axis=1)
wc_rows=[]
for i in range(1,n+1):
 row={"cell_id":grid.iloc[i-1].cell_id,"worldcover_valid_100m_pixels":int(total[i])}
 for c in classes:row[f"wc_{c}_pct"]=float(counts[i,c]/total[i]*100) if total[i] else np.nan
 if total[i]:
  best=max(classes,key=lambda c:counts[i,c]);row["worldcover_dominant_class"]=best;row["worldcover_dominant_class_name"]=names[best]
 else:row["worldcover_dominant_class"]=None;row["worldcover_dominant_class_name"]="[NO_DATA]"
 wc_rows.append(row)
wc_df=pd.DataFrame(wc_rows)
# Copernicus DEM GLO-30, 1-degree COG tiles across Jordan bbox.
dem=np.full((height,width),np.nan,dtype="float32");dem_sources=[]
for lat in range(29,34):
 for lon in range(34,40):
  ident=f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
  url=f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{ident}/{ident}.tif"
  try:
   with rasterio.open("/vsicurl/"+url) as src:
    tmp=np.full((height,width),np.nan,dtype="float32")
    reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear)
    fill=np.isfinite(tmp)&~np.isfinite(dem);dem[fill]=tmp[fill]
    dem_sources.append({"tile":ident,"url":url,"status":"READ_OK","crs":str(src.crs),"resolution":src.res,"nodata":src.nodata})
  except Exception as e:dem_sources.append({"tile":ident,"url":url,"status":"FAILED","error":repr(e)})
dem_profile={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"float32","crs":crs,"transform":transform,"nodata":-9999.0,"compress":"DEFLATE","predictor":3,"tiled":True}
with rasterio.open(P/"03_HEX_ENVIRONMENT"/"JORDAN_COPERNICUS_DEM_GLO30_RESAMPLED_100M_EQUALAREA.tif","w",**dem_profile) as dst:dst.write(np.where(np.isfinite(dem),dem,-9999).astype("float32"),1)
gy,gx=np.gradient(dem,res,res);slope=np.degrees(np.arctan(np.sqrt(gx*gx+gy*gy)))
dem_valid=(cell_ids>0)&np.isfinite(dem);ids=cell_ids[dem_valid];vals=dem[dem_valid];svals=slope[dem_valid]
cnt=np.bincount(ids,minlength=n+1);sums=np.bincount(ids,weights=vals,minlength=n+1)
means=np.divide(sums,cnt,out=np.full(n+1,np.nan),where=cnt>0)
ss=np.bincount(ids,weights=vals*vals,minlength=n+1)
stds=np.sqrt(np.maximum(0,np.divide(ss,cnt,out=np.full(n+1,np.nan),where=cnt>0)-means*means))
slopes=np.bincount(ids,weights=svals,minlength=n+1)
smean=np.divide(slopes,cnt,out=np.full(n+1,np.nan),where=cnt>0)
terrain=[]
for i in range(1,n+1):
 v=dem[(cell_ids==i)&np.isfinite(dem)]
 terrain.append({"cell_id":grid.iloc[i-1].cell_id,"dem_valid_100m_pixels":int(cnt[i]),"elevation_mean_m":float(means[i]) if cnt[i] else np.nan,"elevation_std_m":float(stds[i]) if cnt[i] else np.nan,"elevation_p10_m":float(np.percentile(v,10)) if len(v) else np.nan,"elevation_p90_m":float(np.percentile(v,90)) if len(v) else np.nan,"slope_mean_deg":float(smean[i]) if cnt[i] else np.nan})
env=grid.drop(columns="geometry").merge(wc_df,on="cell_id").merge(pd.DataFrame(terrain),on="cell_id")
# Elevation quartiles based on equal-frequency hexagon mean elevation.
valid_e=env["elevation_mean_m"].notna()
env["elevation_band"]="No elevation data"
if valid_e.sum()>=4:
 ranks=env.loc[valid_e,"elevation_mean_m"].rank(method="first")
 env.loc[valid_e,"elevation_band"]=pd.qcut(ranks,4,labels=["Q1 lowest","Q2 lower-middle","Q3 upper-middle","Q4 highest"]).astype(str)
env["environment_stratum"]=env["worldcover_dominant_class_name"].astype(str)+" | "+env["elevation_band"].astype(str)
csv= P/"03_HEX_ENVIRONMENT"/"JORDAN_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv"
gpkg=P/"03_HEX_ENVIRONMENT"/"JORDAN_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
env.to_csv(csv,index=False)
gdf=grid.merge(env.drop(columns="geometry"),on="cell_id",how="left")
gdf.to_file(gpkg,layer="jordan_hex_landcover_terrain",driver="GPKG")
# Representation summaries by land cover, elevation, and joint strata.
def stats(col):
 rows=[]
 for name,g in env.groupby(col,dropna=False):
  total_area=float(g.cell_area_km2.sum());covered=float(g.loc[g.record_count>0,"cell_area_km2"].sum())
  rows.append({col:str(name),"hex_cells":len(g),"hex_cells_with_records":int((g.record_count>0).sum()),"hex_cells_without_records":int((g.record_count==0).sum()),"total_area_km2":total_area,"area_with_any_record_km2":covered,"area_without_records_km2":total_area-covered,"area_coverage_pct":100*covered/total_area if total_area else None,"gbif_record_count":int(g.record_count.sum())})
 return rows
land=stats("worldcover_dominant_class_name");elev=stats("elevation_band");joint=stats("environment_stratum")
summary={"phase":76,"status":"ENVIRONMENTAL_REPRESENTATION_COMPLETE_WITH_REMOTE_TILE_LIMITATIONS","grid_cells":n,"grid_shape_100m":[height,width],"worldcover_tiles":wc_sources,"worldcover_tiles_read_ok":sum(x["status"]=="READ_OK" for x in wc_sources),"worldcover_valid_cells":int((wc_df.worldcover_valid_100m_pixels>0).sum()),"dem_tiles":dem_sources,"dem_tiles_read_ok":sum(x["status"]=="READ_OK" for x in dem_sources),"dem_tiles_failed":[x for x in dem_sources if x["status"]!="READ_OK"],"dem_cells_with_data":int((cnt[1:]>0).sum()),"elevation_min_m":float(np.nanmin(dem)),"elevation_max_m":float(np.nanmax(dem)),"mean_cell_elevation_m":float(np.nanmean(means[1:])),"joint_strata_count":len(joint),"landcover_strata":land,"elevation_strata":elev,"joint_strata":joint,"method":"ESA WorldCover 2021 v200 at 10m COG resampled to 100m equal-area grid using nearest neighbour; Copernicus DEM GLO-30 COG resampled to 100m equal-area grid using bilinear; mean elevation per hexagon split into four equal-frequency bands; dominant land-cover class defines land-cover stratum.","interpretation":"Raw occurrence-record footprint by environmental strata, not effort-corrected representation or habitat suitability. WorldCover is aggregated at 100m; the Copernicus DEM is a DSM. Remote tile failures are retained explicitly."}
(P/"01_ACQUISITION"/"JORDAN_REMOTE_COG_SOURCE_REGISTER.json").write_text(json.dumps({"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"worldcover":{"product":"ESA WorldCover 10m 2021 v200","doi":"10.5281/zenodo.7254221","license":"CC BY 4.0","tiles":wc_sources},"copernicus_dem":{"product":"Copernicus DEM GLO-30","doi":"10.5270/ESA-c5d3d65","tiles":dem_sources,"note":"DSM, not bare-earth DTM."}},indent=2,ensure_ascii=False),encoding="utf-8")
(P/"05_REPORTS"/"PHASE_76_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
# Maps
fig,ax=plt.subplots(figsize=(10,9));gdf.plot(column="worldcover_dominant_class_name",ax=ax,legend=True,categorical=True,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No data"});ax.set_title("Jordan — dominant ESA WorldCover class by 10-km cell");ax.set_axis_off();plt.tight_layout();fig.savefig(P/"04_MAPS"/"JORDAN_DOMINANT_LANDCOVER.png",dpi=300,bbox_inches="tight");plt.close(fig)
fig,ax=plt.subplots(figsize=(10,9));gdf.plot(column="elevation_mean_m",ax=ax,legend=True,cmap="terrain",edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No data"});ax.set_title("Jordan — mean Copernicus DEM elevation by 10-km cell");ax.set_axis_off();plt.tight_layout();fig.savefig(P/"04_MAPS"/"JORDAN_MEAN_ELEVATION.png",dpi=300,bbox_inches="tight");plt.close(fig)
fig,ax=plt.subplots(figsize=(10,9));gdf.plot(column="record_count",ax=ax,legend=True,cmap="viridis",edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No records"});ax.set_title("Jordan — occurrence record count by environmental grid cell");ax.set_axis_off();plt.tight_layout();fig.savefig(P/"04_MAPS"/"JORDAN_ENVIRONMENTAL_RECORD_COVERAGE.png",dpi=300,bbox_inches="tight");plt.close(fig)
# CSV strata tables
pd.DataFrame(land).to_csv(P/"03_HEX_ENVIRONMENT"/"JORDAN_LANDCOVER_REPRESENTATION.csv",index=False)
pd.DataFrame(elev).to_csv(P/"03_HEX_ENVIRONMENT"/"JORDAN_ELEVATION_REPRESENTATION.csv",index=False)
pd.DataFrame(joint).to_csv(P/"03_HEX_ENVIRONMENT"/"JORDAN_JOINT_ENVIRONMENT_STRATA.csv",index=False)
(P/"05_REPORTS"/"PHASE_76_REPORT.md").write_text(f"""# Phase 76 — Jordan Environmental Representation

**Status:** {summary['status']}

- Grid cells: {n}
- WorldCover tiles read successfully: {summary['worldcover_tiles_read_ok']} / {len(wc_tiles)}
- DEM tiles read successfully: {summary['dem_tiles_read_ok']} / {len(dem_sources)}
- Joint land-cover/elevation strata: {len(joint)}
- Cells with valid WorldCover: {summary['worldcover_valid_cells']}
- Cells with valid DEM: {summary['dem_cells_with_data']}

Products: per-cell land-cover/terrain covariates, land-cover/elevation/joint-strata coverage tables, and three maps. WorldCover was aggregated at 100m and DEM GLO-30 was resampled at 100m. This is environmental representation, not habitat suitability. No-record cells remain observation-coverage gaps, not confirmed absences.
""",encoding="utf-8")
qa={"phase":76,"status":summary["status"],"grid_cells":n,"worldcover_valid_cells":summary["worldcover_valid_cells"],"dem_cells_with_data":summary["dem_cells_with_data"],"joint_strata_count":len(joint),"covariate_csv_exists":csv.exists(),"covariate_gpkg_exists":gpkg.exists(),"maps_exist":all((P/"04_MAPS"/x).exists() for x in ["JORDAN_DOMINANT_LANDCOVER.png","JORDAN_MEAN_ELEVATION.png","JORDAN_ENVIRONMENTAL_RECORD_COVERAGE.png"]),"tile_failures":sum(x["status"]!="READ_OK" for x in wc_sources+dem_sources)}
qa["pass"]=qa["covariate_csv_exists"] and qa["covariate_gpkg_exists"] and qa["maps_exist"] and qa["worldcover_valid_cells"]>0 and qa["dem_cells_with_data"]>0
(P/"05_REPORTS"/"PHASE_76_QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"summary":{k:v for k,v in summary.items() if k not in ["landcover_strata","elevation_strata","joint_strata","worldcover_tiles","dem_tiles"]},"qa":qa},ensure_ascii=False))
