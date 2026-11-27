from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np, rasterio, pyogrio, json, datetime, hashlib
from rasterio.features import rasterize
from matplotlib.colors import LogNorm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"
GRID=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg"
OSM=PH/"02_PROCESSING"/"syria_osm_latest.gpkg"
POP=PH/"01_ACQUISITION"/"syr_pd_2020_1km.tif"
OUT=PH/"03_HEX_COVARIATES"; OUT.mkdir(exist_ok=True)
MAP=ROOT/"04_MAPS"; MAP.mkdir(exist_ok=True)

grid=gpd.read_file(GRID,layer="syria_gbif_10km_hex_coverage")
if grid.cell_id.duplicated().any(): raise ValueError("Duplicate hex cell IDs")
if str(grid.crs)!="EPSG:6933": raise ValueError(f"Unexpected grid CRS {grid.crs}")
# OSM roads: the GeoPackage is a country extract; geometries are clipped to the hex grid.
roads=pyogrio.read_dataframe(OSM,layer="gis_osm_roads_free",columns=["osm_id","fclass","name","ref"])
roads=roads.set_crs("OGC:CRS84",allow_override=True).to_crs(grid.crs)
roads=roads[roads.geometry.notna() & ~roads.geometry.is_empty].copy()
roads["road_length_km"]=roads.geometry.length/1000
# Spatial join identifies all cells intersected by each OSM road segment.
j=gpd.sjoin(roads[["osm_id","fclass","road_length_km","geometry"]],grid[["cell_id","geometry"]],how="inner",predicate="intersects")
# Exact in-cell line length avoids assigning the full road length to every intersected hex.
right_geom=grid.set_index("cell_id").geometry
j["length_in_cell_km"]=[geom.intersection(right_geom.loc[c]).length/1000 for geom,c in zip(j.geometry,j.cell_id)]
major={"motorway","motorway_link","trunk","trunk_link","primary","primary_link","secondary","secondary_link","tertiary","tertiary_link"}
j["major_road_km"]=np.where(j.fclass.isin(major),j.length_in_cell_km,0.0)
road_agg=j.groupby("cell_id").agg(osm_road_segments=("osm_id","nunique"),osm_road_length_km=("length_in_cell_km","sum"),osm_major_road_length_km=("major_road_km","sum")).reset_index()
grid=grid.merge(road_agg,on="cell_id",how="left")
for c in ["osm_road_segments","osm_road_length_km","osm_major_road_length_km"]:
 grid[c]=grid[c].fillna(0)
grid["osm_road_density_km_per_100km2"]=grid["osm_road_length_km"]/grid["cell_area_km2"]*100
grid["osm_major_road_density_km_per_100km2"]=grid["osm_major_road_length_km"]/grid["cell_area_km2"]*100

# WorldPop raster is EPSG:4326, people per square kilometre, 2020, 30 arc-second.
grid_ll=grid.to_crs("EPSG:4326")
with rasterio.open(POP) as src:
 arr=src.read(1,masked=False)
 valid=np.isfinite(arr) & (arr!=src.nodata) & (arr>=0)
 # Rasterize cell identifiers; 0 means no hex assigned.
 shapes=((geom,int(i+1)) for i,geom in enumerate(grid_ll.geometry))
 ids=rasterize(shapes,out_shape=arr.shape,transform=src.transform,fill=0,dtype="int32",all_touched=False)
 flat_ids=ids.ravel(); flat_vals=arr.ravel(); good=(flat_ids>0)&valid.ravel()
 n=len(grid)
 counts=np.bincount(flat_ids[good],minlength=n+1)[1:]
 sums=np.bincount(flat_ids[good],weights=flat_vals[good],minlength=n+1)[1:]
 means=np.divide(sums,counts,out=np.full(n,np.nan),where=counts>0)
 # Approximate p90 from per-cell samples where available; small raster supports this safely.
 p90=np.full(n,np.nan,dtype="float64")
 for i in range(1,n+1):
  v=arr[(ids==i)&valid]
  if v.size: p90[i-1]=float(np.percentile(v,90))
 grid["worldpop_2020_valid_pixels"]=counts
 grid["worldpop_2020_mean_density_people_km2"]=means
 grid["worldpop_2020_p90_density_people_km2"]=p90

# Outputs: preserve the source coverage metrics and append contextual covariates.
csv=OUT/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.csv"
gpkg=OUT/"SYRIA_GBIF_HEX_ACCESSIBILITY_ENVIRONMENT_COVARIATES.gpkg"
grid.drop(columns="geometry").to_csv(csv,index=False)
grid.to_file(gpkg,layer="syria_hex_accessibility_covariates",driver="GPKG")

def draw(metric,title,filename,log=False):
 fig,ax=plt.subplots(figsize=(11,10))
 pl=grid.copy()
 field="__plot"
 vals=pl[metric]
 if log:
  pl[field]=vals.where(vals>0)
  vmax=float(pl[field].max()) if pl[field].notna().any() else 2
  pl.plot(column=field,ax=ax,legend=True,norm=LogNorm(vmin=0.01,vmax=max(0.02,vmax)),edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No mapped value"},legend_kwds={"label":title+" (log scale)","shrink":.68})
 else:
  pl.plot(column=metric,ax=ax,legend=True,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No mapped value"},legend_kwds={"label":title,"shrink":.68})
 ax.set_title("Syria — "+title+"\n10 km hexagons | contextual covariate, not sampling effort")
 ax.set_axis_off()
 fig.text(.02,.02,"OSM road mapping completeness varies. WorldPop is a modelled 2020 population surface. Neither layer directly measures biodiversity or observer effort.",fontsize=8)
 plt.tight_layout()
 path=MAP/filename; fig.savefig(path,dpi=300,bbox_inches="tight"); plt.close(fig)
 return str(path.relative_to(ROOT))
maps=[]
maps.append(draw("osm_road_density_km_per_100km2","Mapped road-network density (km per 100 km²)","SYRIA_GBIF_10KM_HEX_OSM_ROAD_DENSITY.png",True))
maps.append(draw("worldpop_2020_mean_density_people_km2","WorldPop 2020 mean population density (people/km²)","SYRIA_GBIF_10KM_HEX_WORLDPOP_DENSITY.png",True))

nrec=int(grid["record_count"].sum())
summary={
 "created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
 "grid_cells":len(grid),"unique_cell_ids":int(grid.cell_id.nunique()),
 "input_gbif_records":nrec,
 "road_source_snapshot_utc":"2026-11-24T21:21:23Z",
 "osm_roads_features_loaded":len(roads),
 "osm_road_segments_intersecting_hexes":int(j.osm_id.nunique()),
 "osm_total_road_length_within_hex_grid_km":round(float(grid.osm_road_length_km.sum()),3),
 "osm_major_road_length_within_hex_grid_km":round(float(grid.osm_major_road_length_km.sum()),3),
 "cells_with_mapped_roads":int((grid.osm_road_length_km>0).sum()),
 "cells_without_mapped_roads":int((grid.osm_road_length_km==0).sum()),
 "worldpop_raster_shape":[int(arr.shape[0]),int(arr.shape[1])],
 "worldpop_valid_pixels_assigned_to_hexes":int(counts.sum()),
 "cells_with_worldpop_pixels":int((counts>0).sum()),
 "worldpop_mean_density_median_across_cells":float(np.nanmedian(means)),
 "worldpop_mean_density_p90_across_cells":float(np.nanpercentile(means,90)),
 "record_count_reconciliation":nrec==78047,
 "maps":maps,
 "interpretation":"Road density is mapped infrastructure availability, not verified travel time or observer effort. Population density is a modelled 2020 context layer, not sampling effort. OSM omissions are not evidence of absent roads. These covariates must be tested against source-stratified occurrence patterns before priority-gap classification."
}
(OUT/"ACCESSIBILITY_ENVIRONMENT_COVARIATE_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
