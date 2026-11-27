from pathlib import Path
import geopandas as gpd,numpy as np,rasterio,pandas as pd,json,datetime
from rasterio.features import rasterize
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"; OUT=PH/"03_HEX_ENVIRONMENT"
GRID=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
base=gpd.read_file(ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"/"03_HEX_COVARIATES"/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg")
grid=gpd.read_file(GRID,layer="syria_gbif_10km_hex_coverage")
classes=[10,20,30,40,50,60,70,80,90,95,100]
names={10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare/sparse vegetation",70:"Snow and ice",80:"Permanent water",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}
with rasterio.open(OUT/"SYRIA_FULL_WORLDCOVER_2021_100M_EQUALAREA.tif") as w:
 wc=w.read(1); transform=w.transform; shape=wc.shape; crs=w.crs
with rasterio.open(OUT/"SYRIA_FULL_COPERNICUS_DEM_GLO30_100M_EQUALAREA.tif") as d:
 dem=d.read(1); dem_nodata=d.nodata
assert shape==dem.shape and crs==grid.crs
cell_ids=rasterize(((geom,int(i+1)) for i,geom in enumerate(grid.geometry)),out_shape=shape,transform=transform,fill=0,dtype="int32",all_touched=False)
n=len(grid)
# WorldCover proportions, using only cells inside the hex grid.
good=(cell_ids>0)&(wc>0)
pairs=cell_ids[good].astype("int64")*101+wc[good].astype("int64")
counts=np.bincount(pairs,minlength=(n+1)*101).reshape(n+1,101)
tot=counts.sum(axis=1)
wrows=[]
for i in range(1,n+1):
 row={"cell_id":grid.iloc[i-1].cell_id,"worldcover_valid_100m_pixels":int(tot[i])}
 for c in classes: row[f"wc_{c}_pct"]=float(counts[i,c]/tot[i]*100) if tot[i] else np.nan
 if tot[i]:
  best=max(classes,key=lambda c:counts[i,c]); row["worldcover_dominant_class"]=best; row["worldcover_dominant_class_name"]=names[best]
 else: row["worldcover_dominant_class"]=None; row["worldcover_dominant_class_name"]="[NO_DATA]"
 wrows.append(row)
# DEM statistics within hexagons.
dem_valid=np.isfinite(dem)&(dem!=dem_nodata)&(cell_ids>0)
ids=cell_ids[dem_valid]; vals=dem[dem_valid]
cnt=np.bincount(ids,minlength=n+1)
sums=np.bincount(ids,weights=vals,minlength=n+1)
means=np.divide(sums,cnt,out=np.full(n+1,np.nan),where=cnt>0)
ss=np.bincount(ids,weights=vals*vals,minlength=n+1)
stds=np.sqrt(np.maximum(0,np.divide(ss,cnt,out=np.full(n+1,np.nan),where=cnt>0)-means*means))
# Approximate 100 m slope using central differences. Pixels touching NoData are excluded.
valid=np.isfinite(dem)&(dem!=dem_nodata)
slope=np.full(dem.shape,np.nan,dtype="float32")
dx=(dem[:,2:]-dem[:,:-2])/200.0
dy=(dem[2:,:]-dem[:-2,:])/200.0
inner_valid=valid[1:-1,1:-1]&valid[1:-1,2:]&valid[1:-1,:-2]&valid[2:,1:-1]&valid[:-2,1:-1]
inner=np.degrees(np.arctan(np.sqrt(dx[1:-1,:]**2+dy[:,1:-1]**2)))
slope[1:-1,1:-1]=np.where(inner_valid,inner,np.nan)
slope_valid=np.isfinite(slope)&(cell_ids>0)
sids=cell_ids[slope_valid]
sumslope=np.bincount(sids,weights=slope[slope_valid],minlength=n+1)
scount=np.bincount(sids,minlength=n+1)
slope_mean=np.divide(sumslope,scount,out=np.full(n+1,np.nan),where=scount>0)
trows=[]
for i in range(1,n+1):
 trows.append({"cell_id":grid.iloc[i-1].cell_id,"dem_valid_100m_pixels":int(cnt[i]),"elevation_mean_m":float(means[i]) if cnt[i] else np.nan,"elevation_std_m":float(stds[i]) if cnt[i] else np.nan,"slope_mean_deg":float(slope_mean[i]) if scount[i] else np.nan})
wcdf=pd.DataFrame(wrows); tdf=pd.DataFrame(trows)
merged=base.merge(wcdf,on="cell_id").merge(tdf,on="cell_id")
csv=OUT/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv"
gpkg=OUT/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg"
merged.drop(columns="geometry").to_csv(csv,index=False)
merged.to_file(gpkg,layer="syria_full_hex_environment",driver="GPKG")
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"grid_cells":n,"grid_shape_100m":list(shape),"worldcover_valid_pixels_inside_hexes":int(good.sum()),"worldcover_cells_with_data":int((wcdf.worldcover_valid_100m_pixels>0).sum()),"worldcover_classes_pixel_counts":{str(c):int(counts[:,c].sum()) for c in classes},"dem_valid_pixels_inside_hexes":int(dem_valid.sum()),"dem_cells_with_data":int((cnt[1:]>0).sum()),"dem_cells_without_data":int((cnt[1:]==0).sum()),"elevation_min_m":float(np.nanmin(vals)),"elevation_max_m":float(np.nanmax(vals)),"median_hex_mean_elevation_m":float(np.nanmedian(means[1:])),"median_hex_mean_slope_deg":float(np.nanmedian(slope_mean[1:])),"worldcover_resolution_note":"10 m native COGs resampled by nearest neighbour to 100 m equal-area pixels before class proportions were computed.","dem_resolution_note":"Copernicus GLO-30 DSM resampled bilinearly to 100 m equal-area pixels; slope is an approximate 100 m derivative.","record_sum":int(merged.record_count.sum()),"output_gpkg":str(gpkg.relative_to(ROOT))}
(OUT/"FULL_SYRIA_LANDCOVER_TERRAIN_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
