from pathlib import Path
import geopandas as gpd,numpy as np,rasterio,json,datetime,requests,math
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize
from scipy.ndimage import generic_filter
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"
GRID=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
OUT=PH/"03_HEX_ENVIRONMENT"; OUT.mkdir(exist_ok=True)
ACQ=PH/"01_ACQUISITION"; PROC=PH/"02_PROCESSING"
grid=gpd.read_file(GRID,layer="syria_gbif_10km_hex_coverage")
n=len(grid)
assert grid.cell_id.nunique()==n
bounds=grid.total_bounds
res=100.0
width=int(math.ceil((bounds[2]-bounds[0])/res))
height=int(math.ceil((bounds[3]-bounds[1])/res))
transform=from_origin(bounds[0],bounds[3],res,res)
crs=grid.crs
profile={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"uint8","crs":crs,"transform":transform,"nodata":0,"compress":"DEFLATE","predictor":2,"tiled":True}
# Cell ID raster at 100 m, cell IDs are one-based; zero is outside grid.
cell_ids=rasterize(((geom,int(i+1)) for i,geom in enumerate(grid.geometry)),out_shape=(height,width),transform=transform,fill=0,dtype="int32",all_touched=False)

# ESA WorldCover 2021 v200 10 m COGs. Only study-area windows are read via HTTP range requests.
wc_tiles=["N30E033","N30E036","N33E033","N33E036"]
wc_mosaic=np.zeros((height,width),dtype="uint8")
wc_urls=[]
for tile in wc_tiles:
 url=f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
 with rasterio.open(url) as src:
  tmp=np.zeros((height,width),dtype="uint8")
  reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=0,dst_transform=transform,dst_crs=crs,dst_nodata=0,resampling=Resampling.nearest)
  fill=(tmp>0)&(wc_mosaic==0)
  wc_mosaic[fill]=tmp[fill]
  wc_urls.append({"tile":tile,"url":url,"etag":requests.head(url,timeout=30).headers.get("ETag"),"http_status":200,"source_crs":str(src.crs),"source_resolution":src.res,"source_nodata":src.nodata})
with rasterio.open(OUT/"SYRIA_WORLDCOVER_2021_100M_EQUALAREA.tif","w",**profile) as dst: dst.write(wc_mosaic,1)
classes=[10,20,30,40,50,60,70,80,90,95,100]
class_names={10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare/sparse vegetation",70:"Snow and ice",80:"Permanent water",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}
valid=(cell_ids>0)&(wc_mosaic>0)
pairs=cell_ids[valid].astype("int64")*101+wc_mosaic[valid].astype("int64")
counts=np.bincount(pairs,minlength=(n+1)*101).reshape(n+1,101)
total=counts.sum(axis=1)
wc_rows=[]
for i in range(1,n+1):
 row={"cell_id":grid.iloc[i-1].cell_id,"worldcover_valid_100m_pixels":int(total[i])}
 for c in classes:
  row[f"wc_{c}_pct"]=float(counts[i,c]/total[i]*100) if total[i] else np.nan
 if total[i]:
  best=max(classes,key=lambda c:counts[i,c])
  row["worldcover_dominant_class"]=best
  row["worldcover_dominant_class_name"]=class_names[best]
 else:
  row["worldcover_dominant_class"]=None; row["worldcover_dominant_class_name"]="[NO_DATA]"
 wc_rows.append(row)
wc_df=__import__("pandas").DataFrame(wc_rows)
# Copernicus DEM GLO-30 STAC-discovered COGs; range-read and resampled to 100 m equal-area grid.
dem_tiles=[(32,35),(32,36),(32,37),(33,35),(33,36),(33,37)]
dem_mosaic=np.full((height,width),np.nan,dtype="float32")
dem_urls=[]
for lat,lon in dem_tiles:
 ident=f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
 url=f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{ident}/{ident}.tif"
 try:
  with rasterio.open("/vsicurl/"+url) as src:
   tmp=np.full((height,width),np.nan,dtype="float32")
   reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear)
   fill=np.isfinite(tmp)&~np.isfinite(dem_mosaic)
   dem_mosaic[fill]=tmp[fill]
   dem_urls.append({"tile":ident,"url":url,"status":"READ_OK","source_crs":str(src.crs),"source_resolution":src.res,"nodata":src.nodata})
 except Exception as e:
  dem_urls.append({"tile":ident,"url":url,"status":"FAILED","error":repr(e)})
# Store a reproducible derived elevation raster, NaN encoded as -9999.
dem_out=OUT/"SYRIA_COPERNICUS_DEM_GLO30_RESAMPLED_100M_EQUALAREA.tif"
dem_profile={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"float32","crs":crs,"transform":transform,"nodata":-9999.0,"compress":"DEFLATE","predictor":3,"tiled":True}
with rasterio.open(dem_out,"w",**dem_profile) as dst: dst.write(np.where(np.isfinite(dem_mosaic),dem_mosaic,-9999).astype("float32"),1)
# Terrain slope in degrees from the 100 m DEM; NaN edges/no-data retained.
dem_for_grad=dem_mosaic.copy()
dem_for_grad[~np.isfinite(dem_for_grad)]=np.nan
gy,gx=np.gradient(dem_for_grad,res,res)
slope=np.degrees(np.arctan(np.sqrt(gx*gx+gy*gy)))
dem_valid=(cell_ids>0)&np.isfinite(dem_mosaic)
ids=cell_ids[dem_valid]
vals=dem_mosaic[dem_valid]
svals=slope[dem_valid]
cnt=np.bincount(ids,minlength=n+1)
sums=np.bincount(ids,weights=vals,minlength=n+1)
means=np.divide(sums,cnt,out=np.full(n+1,np.nan),where=cnt>0)
ss=np.bincount(ids,weights=vals*vals,minlength=n+1)
stds=np.sqrt(np.maximum(0,np.divide(ss,cnt,out=np.full(n+1,np.nan),where=cnt>0)-means*means))
slope_sums=np.bincount(ids,weights=svals,minlength=n+1)
slope_means=np.divide(slope_sums,cnt,out=np.full(n+1,np.nan),where=cnt>0)
terrain=[]
for i in range(1,n+1):
 v=dem_mosaic[(cell_ids==i)&np.isfinite(dem_mosaic)]
 terrain.append({"cell_id":grid.iloc[i-1].cell_id,"dem_valid_100m_pixels":int(cnt[i]),"elevation_mean_m":float(means[i]) if cnt[i] else np.nan,"elevation_std_m":float(stds[i]) if cnt[i] else np.nan,"elevation_p10_m":float(np.percentile(v,10)) if len(v) else np.nan,"elevation_p90_m":float(np.percentile(v,90)) if len(v) else np.nan,"slope_mean_deg":float(slope_means[i]) if cnt[i] else np.nan})
import pandas as pd
env=grid.drop(columns="geometry").merge(wc_df,on="cell_id").merge(pd.DataFrame(terrain),on="cell_id")
csv=OUT/"SYRIA_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv"
gpkg=OUT/"SYRIA_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
grid_env=grid.merge(wc_df,on="cell_id").merge(pd.DataFrame(terrain),on="cell_id")
env.to_csv(csv,index=False)
grid_env.to_file(gpkg,layer="syria_hex_landcover_terrain",driver="GPKG")
source_register={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"worldcover":{"product":"ESA WorldCover 10m 2021 v200","doi":"10.5281/zenodo.7254221","license":"CC BY 4.0","tiles":wc_urls,"processing_resolution":"100 m equal-area grid using nearest-neighbour resampling; used for hexagon-level class composition"},"copernicus_dem":{"product":"Copernicus DEM GLO-30","doi":"10.5270/ESA-c5d3d65","license":"Copernicus DEM free-use attribution terms","tiles":dem_urls,"processing_resolution":"100 m equal-area grid using bilinear resampling","caution":"DEM is a digital surface model (DSM), not a bare-earth terrain model."}}
(ACQ/"PHASE07_REMOTE_COG_SOURCE_REGISTER.json").write_text(json.dumps(source_register,indent=2,ensure_ascii=False),encoding="utf-8")
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"grid_cells":n,"grid_shape_100m":[height,width],"worldcover_tiles_attempted":len(wc_urls),"worldcover_valid_pixels":int(valid.sum()),"worldcover_cells_with_data":int((wc_df.worldcover_valid_100m_pixels>0).sum()),"worldcover_class_pixel_counts":{str(c):int((wc_mosaic==c).sum()) for c in classes},"dem_tiles_read_ok":sum(x["status"]=="READ_OK" for x in dem_urls),"dem_tiles_failed":[x for x in dem_urls if x["status"]!="READ_OK"],"dem_valid_100m_pixels":int(np.isfinite(dem_mosaic).sum()),"dem_cells_with_data":int((cnt[1:]>0).sum()),"elevation_min_m":float(np.nanmin(dem_mosaic)),"elevation_max_m":float(np.nanmax(dem_mosaic)),"mean_cell_elevation_m":float(np.nanmean(means[1:])),"mean_cell_slope_deg":float(np.nanmean(slope_means[1:])),"worldcover_raster":str((OUT/"SYRIA_WORLDCOVER_2021_100M_EQUALAREA.tif").relative_to(ROOT)),"dem_raster":str(dem_out.relative_to(ROOT)),"hex_covariates_gpkg":str(gpkg.relative_to(ROOT)),"note":"10 m WorldCover and 30 m DEM source COGs were accessed by HTTP range reads; only 100 m equal-area study-area derivatives were stored locally. WorldCover class fractions are approximate at 100 m and should not be presented as native 10 m statistics."}
(OUT/"LANDCOVER_TERRAIN_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
