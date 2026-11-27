from pathlib import Path
import geopandas as gpd,numpy as np,rasterio,json,datetime,pandas as pd
from rasterio.features import rasterize
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"; OUT=PH/"03_HEX_ENVIRONMENT"
grid=gpd.read_file(ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg",layer="syria_gbif_10km_hex_coverage")
n=len(grid)
with rasterio.open(OUT/"SYRIA_WORLDCOVER_2021_100M_EQUALAREA.tif") as w:
 wc=w.read(1); transform=w.transform; shape=wc.shape; crs=w.crs
with rasterio.open(OUT/"SYRIA_COPERNICUS_DEM_GLO30_RESAMPLED_100M_EQUALAREA.tif") as d:
 dem=d.read(1); nod=d.nodata
assert shape==dem.shape and crs==grid.crs
cell_ids=rasterize(((geom,int(i+1)) for i,geom in enumerate(grid.geometry)),out_shape=shape,transform=transform,fill=0,dtype="int32",all_touched=False)
classes=[10,20,30,40,50,60,70,80,90,95,100]
names={10:"Tree cover",20:"Shrubland",30:"Grassland",40:"Cropland",50:"Built-up",60:"Bare/sparse vegetation",70:"Snow and ice",80:"Permanent water",90:"Herbaceous wetland",95:"Mangroves",100:"Moss and lichen"}
good=(cell_ids>0)&(wc>0)
pair=cell_ids[good].astype("int64")*101+wc[good].astype("int64")
counts=np.bincount(pair,minlength=(n+1)*101).reshape(n+1,101)
tot=counts.sum(axis=1)
wrows=[]
for i in range(1,n+1):
 row={"cell_id":grid.iloc[i-1].cell_id,"worldcover_valid_100m_pixels":int(tot[i])}
 for c in classes: row[f"wc_{c}_pct"]=float(counts[i,c]/tot[i]*100) if tot[i] else np.nan
 if tot[i]:
  best=max(classes,key=lambda c:counts[i,c]); row["worldcover_dominant_class"]=best; row["worldcover_dominant_class_name"]=names[best]
 else: row["worldcover_dominant_class"]=None; row["worldcover_dominant_class_name"]="[NO_DATA]"
 wrows.append(row)
# DEM zonal summaries via one grouped sort, avoiding a full-raster scan for every hexagon.
dem_good=(cell_ids>0)&np.isfinite(dem)&(dem!=-9999)
ids=cell_ids[dem_good]; vals=dem[dem_good]
cnt=np.bincount(ids,minlength=n+1)
sums=np.bincount(ids,weights=vals,minlength=n+1)
means=np.divide(sums,cnt,out=np.full(n+1,np.nan),where=cnt>0)
ss=np.bincount(ids,weights=vals*vals,minlength=n+1)
stds=np.sqrt(np.maximum(0,np.divide(ss,cnt,out=np.full(n+1,np.nan),where=cnt>0)-means*means))
# Slope from 100 m DEM. Fill missing with nearest local finite values only for gradient computation; retain original mask.
valid_dem=np.isfinite(dem)&(dem!=-9999)
filled=dem.astype("float64").copy()
if (~valid_dem).any():
 from scipy.ndimage import distance_transform_edt
 inds=distance_transform_edt(~valid_dem,return_distances=False,return_indices=True)
 filled=filled[tuple(inds)]
gy,gx=np.gradient(filled,100.0,100.0)
slope=np.degrees(np.arctan(np.sqrt(gx*gx+gy*gy)))
slope[~valid_dem]=np.nan
svals=slope[dem_good]
sumslope=np.bincount(ids,weights=svals,minlength=n+1)
meanslope=np.divide(sumslope,cnt,out=np.full(n+1,np.nan),where=cnt>0)
order=np.argsort(ids,kind="stable"); sorted_ids=ids[order]; sorted_vals=vals[order]
starts=np.r_[0,np.flatnonzero(np.diff(sorted_ids))+1] if len(sorted_ids) else np.array([],dtype=int)
ends=np.r_[starts[1:],len(sorted_ids)] if len(starts) else np.array([],dtype=int)
p10=np.full(n+1,np.nan); p90=np.full(n+1,np.nan)
for st,en in zip(starts,ends):
 cid=int(sorted_ids[st]); v=sorted_vals[st:en]
 p10[cid]=np.percentile(v,10); p90[cid]=np.percentile(v,90)
trows=[]
for i in range(1,n+1):
 trows.append({"cell_id":grid.iloc[i-1].cell_id,"dem_valid_100m_pixels":int(cnt[i]),"elevation_mean_m":float(means[i]) if cnt[i] else np.nan,"elevation_std_m":float(stds[i]) if cnt[i] else np.nan,"elevation_p10_m":float(p10[i]),"elevation_p90_m":float(p90[i]),"slope_mean_deg":float(meanslope[i]) if cnt[i] else np.nan})
wcdf=pd.DataFrame(wrows); tdf=pd.DataFrame(trows)
merged=grid.merge(wcdf,on="cell_id").merge(tdf,on="cell_id")
merged.drop(columns="geometry").to_csv(OUT/"SYRIA_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.csv",index=False)
merged.to_file(OUT/"SYRIA_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg",layer="syria_hex_landcover_terrain",driver="GPKG")
dem_urls=[f"https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM/Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM.tif" for lat,lon in [(32,35),(32,36),(32,37),(33,35),(33,36),(33,37)]]
wc_tiles=["N30E033","N30E036","N33E033","N33E036"]
source={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"worldcover":{"product":"ESA WorldCover 10m 2021 v200","doi":"10.5281/zenodo.7254221","license":"CC BY 4.0","tiles":wc_tiles,"source_resolution":"10 m","processing_resolution":"100 m equal-area nearest-neighbour; hex class fractions are approximate at 100 m"},"copernicus_dem":{"product":"Copernicus DEM GLO-30","doi":"10.5270/ESA-c5d3d65","license":"Copernicus DEM free-use attribution terms","tiles":dem_urls,"processing_resolution":"100 m equal-area bilinear","caution":"Copernicus DEM is a digital surface model (DSM), not a bare-earth terrain model."}}
(PH/"01_ACQUISITION"/"PHASE07_REMOTE_COG_SOURCE_REGISTER.json").write_text(json.dumps(source,indent=2,ensure_ascii=False),encoding="utf-8")
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"grid_cells":n,"grid_shape_100m":list(shape),"worldcover_tiles":wc_tiles,"worldcover_valid_pixels":int(good.sum()),"worldcover_cells_with_data":int((wcdf.worldcover_valid_100m_pixels>0).sum()),"worldcover_class_pixel_counts":{str(c):int((wc==c).sum()) for c in classes},"dem_tiles":dem_urls,"dem_valid_100m_pixels":int(dem_good.sum()),"dem_cells_with_data":int((cnt[1:]>0).sum()),"elevation_min_m":float(np.nanmin(dem[dem_good])),"elevation_max_m":float(np.nanmax(dem[dem_good])),"mean_hex_elevation_m":float(np.nanmean(means[1:])),"mean_hex_slope_deg":float(np.nanmean(meanslope[1:])),"caveat":"100m derivatives are suitable for broad hexagon context only. WorldCover classes are nearest-neighbour downsampled from 10m, so proportions are approximate; DEM is a DSM. No richness or abundance inference."}
(OUT/"LANDCOVER_TERRAIN_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
