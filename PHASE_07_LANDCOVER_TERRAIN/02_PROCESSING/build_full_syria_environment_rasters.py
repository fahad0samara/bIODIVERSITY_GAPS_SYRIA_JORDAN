from pathlib import Path
import geopandas as gpd,numpy as np,rasterio,json,datetime,math,requests
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
from rasterio.features import rasterize
from shapely.geometry import box
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"; OUT=PH/"03_HEX_ENVIRONMENT"; OUT.mkdir(exist_ok=True)
SHP=ROOT/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
country=gpd.read_file(SHP); syria=country[country.SOVEREIGNT.astype(str).str.casefold()=="syria"].to_crs("EPSG:4326")
poly=syria.geometry.iloc[0]; bounds=poly.bounds
grid=gpd.read_file(ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg",layer="syria_gbif_10km_hex_coverage")
# Use exact full-country hex-grid bounds, not a sub-basin or local study-area bbox.
b=grid.total_bounds; res=100.0
width=int(math.ceil((b[2]-b[0])/res)); height=int(math.ceil((b[3]-b[1])/res))
transform=from_origin(b[0],b[3],res,res); shape=(height,width); crs=grid.crs
wc_tiles=[]
for y in range(math.floor(bounds[1]/3)*3,math.floor(bounds[3]/3)*3+1,3):
 for x in range(math.floor(bounds[0]/3)*3,math.floor(bounds[2]/3)*3+1,3):
  if poly.intersects(box(x,y,x+3,y+3)):
   wc_tiles.append(f"{'N' if y>=0 else 'S'}{abs(y):02d}{'E' if x>=0 else 'W'}{abs(x):03d}")
dem_tiles=[]
for y in range(math.floor(bounds[1]),math.floor(bounds[3])+1):
 for x in range(math.floor(bounds[0]),math.floor(bounds[2])+1):
  if poly.intersects(box(x,y,x+1,y+1)): dem_tiles.append((y,x))
print("FULL_SYRIA_BOUNDS",bounds,"GRID_SHAPE",shape,"WC_TILES",wc_tiles,"DEM_TILES",len(dem_tiles),flush=True)
# ESA WorldCover: nearest-neighbour downsampling from native 10 m COGs to 100 m equal-area.
wc=np.zeros(shape,dtype="uint8"); wc_sources=[]
for tile in wc_tiles:
 url=f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"
 with rasterio.open(url) as src:
  tmp=np.zeros(shape,dtype="uint8")
  reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=0,dst_transform=transform,dst_crs=crs,dst_nodata=0,resampling=Resampling.nearest)
  fill=(tmp>0)&(wc==0); wc[fill]=tmp[fill]
  wc_sources.append({"tile":tile,"url":url,"source_crs":str(src.crs),"source_resolution":src.res,"nodata":src.nodata})
 print("WORLDCOVER_DONE",tile,"valid_pixels",int((wc>0).sum()),flush=True)
wcpath=OUT/"SYRIA_FULL_WORLDCOVER_2021_100M_EQUALAREA.tif"
wprof={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"uint8","crs":crs,"transform":transform,"nodata":0,"compress":"DEFLATE","tiled":True}
with rasterio.open(wcpath,"w",**wprof) as dst: dst.write(wc,1)
# Copernicus DEM GLO-30; read intersecting 1-degree COGs by HTTP range and resample bilinearly.
dem=np.full(shape,np.nan,dtype="float32"); dem_sources=[]
for y,x in dem_tiles:
 ident=f"Copernicus_DSM_COG_10_N{y:02d}_00_E{x:03d}_00_DEM"
 url=f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/{ident}/{ident}.tif"
 try:
  with rasterio.open("/vsicurl/"+url) as src:
   tmp=np.full(shape,np.nan,dtype="float32")
   reproject(source=rasterio.band(src,1),destination=tmp,src_transform=src.transform,src_crs=src.crs,src_nodata=src.nodata,dst_transform=transform,dst_crs=crs,dst_nodata=np.nan,resampling=Resampling.bilinear)
   fill=np.isfinite(tmp)&~np.isfinite(dem); dem[fill]=tmp[fill]
   dem_sources.append({"tile":ident,"url":url,"status":"READ_OK","source_crs":str(src.crs),"source_resolution":src.res,"nodata":src.nodata})
 except Exception as e:
  dem_sources.append({"tile":ident,"url":url,"status":"FAILED","error":repr(e)})
 print("DEM_TILE",ident,dem_sources[-1]["status"],"valid_pixels",int(np.isfinite(dem).sum()),flush=True)
dpath=OUT/"SYRIA_FULL_COPERNICUS_DEM_GLO30_100M_EQUALAREA.tif"
dprof={"driver":"GTiff","height":height,"width":width,"count":1,"dtype":"float32","crs":crs,"transform":transform,"nodata":-9999.0,"compress":"DEFLATE","predictor":3,"tiled":True}
with rasterio.open(dpath,"w",**dprof) as dst: dst.write(np.where(np.isfinite(dem),dem,-9999).astype("float32"),1)
register={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"country_boundary_bounds_wgs84":bounds,"full_country_hex_grid_shape_100m":shape,"worldcover":{"product":"ESA WorldCover 10m 2021 v200","doi":"10.5281/zenodo.7254221","license":"CC BY 4.0","tiles":wc_sources,"processing":"native 10m COGs read by HTTP range; nearest-neighbour resampled to 100m equal-area grid"},"copernicus_dem":{"product":"Copernicus DEM GLO-30","doi":"10.5270/ESA-c5d3d65","license":"Copernicus DEM free-use attribution terms","tiles":dem_sources,"processing":"30m COGs read by HTTP range; bilinear resampled to 100m equal-area grid","caution":"DSM, not bare-earth DTM"}}
(PH/"01_ACQUISITION"/"PHASE07_FULL_SYRIA_REMOTE_COG_SOURCE_REGISTER.json").write_text(json.dumps(register,indent=2,ensure_ascii=False),encoding="utf-8")
print("RASTER_BUILD_COMPLETE",json.dumps({"worldcover_tiles":len(wc_sources),"dem_tiles_ok":sum(x["status"]=="READ_OK" for x in dem_sources),"dem_tiles_failed":[x for x in dem_sources if x["status"]!="READ_OK"],"worldcover_valid_pixels":int((wc>0).sum()),"dem_valid_pixels":int(np.isfinite(dem).sum()),"worldcover_path":str(wcpath),"dem_path":str(dpath)},ensure_ascii=False),flush=True)
