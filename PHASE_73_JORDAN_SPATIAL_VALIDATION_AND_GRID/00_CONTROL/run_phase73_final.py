from pathlib import Path
import geopandas as gpd,pandas as pd,numpy as np,json,math,datetime,hashlib
from shapely.geometry import Polygon
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
R=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
P=R/"PHASE_73_JORDAN_SPATIAL_VALIDATION_AND_GRID"
RAW=R/"PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION"/"02_NORMALISED"/"GBIF_JORDAN_COORDINATE_RECORDS_PARTITIONED.csv.gz"
SHP=R/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
EA="EPSG:6933"
countries=gpd.read_file(SHP)
if countries.crs is None: raise RuntimeError("Natural Earth boundary has no CRS")
jordan=countries[countries["SOVEREIGNT"].astype(str).str.casefold()=="jordan"]
if len(jordan)!=1: raise RuntimeError(f"Expected one Jordan polygon; found {len(jordan)}")
jordan=jordan[["geometry"]].to_crs("EPSG:4326")
poly=jordan.geometry.iloc[0]
if not poly.is_valid: raise RuntimeError("Jordan polygon invalid; do not proceed without repair review")
df=pd.read_csv(RAW,low_memory=False,dtype={"gbifID":"string","datasetKey":"string","taxonKey":"string","speciesKey":"string"})
n=len(df)
lon=pd.to_numeric(df["decimalLongitude"],errors="coerce").to_numpy()
lat=pd.to_numeric(df["decimalLatitude"],errors="coerce").to_numpy()
valid=np.isfinite(lon)&np.isfinite(lat)&(lon>=-180)&(lon<=180)&(lat>=-90)&(lat<=90)
inside=np.zeros(n,dtype=bool)
inside[valid]=np.asarray(shapely.covers(poly,shapely.points(lon[valid],lat[valid])),dtype=bool)
df["country_polygon_status"]=np.where(inside,"INSIDE_JORDAN","OUTSIDE_JORDAN_OR_BOUNDARY")
ins=df.loc[inside].copy(); outs=df.loc[~inside].copy()
ins.to_csv(P/"01_COUNTRY_VALIDATION"/"GBIF_JORDAN_OCCURRENCES_POINT_IN_POLYGON.csv.gz",index=False,compression="gzip")
outs.to_csv(P/"01_COUNTRY_VALIDATION"/"GBIF_JORDAN_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv.gz",index=False,compression="gzip")
boundary=gpd.GeoDataFrame({"country":["Jordan"]},geometry=[poly],crs="EPSG:4326").to_crs(EA)
boundary_geom=boundary.geometry.iloc[0]
side=10000/math.sqrt(3); dx=1.5*side; dy=math.sqrt(3)*side
# Use the exact Syria Phase 04 lattice origin, extended by integer column/row steps
# so Jordan and Syria hexagons are spatially aligned across the international border.
syria_geom=countries[countries["SOVEREIGNT"].astype(str).str.casefold()=="syria"].to_crs(EA)
if len(syria_geom)!=1: raise RuntimeError("Cannot resolve Syria lattice reference boundary")
sxmin,symin,sxmax,symax=syria_geom.total_bounds
jxmin,jymin,jxmax,jymax=boundary_geom.bounds
origin_x=sxmin-2*side; origin_y=symin-2*side
col_start=math.floor((jxmin-2*side-origin_x)/dx)
col_end=math.ceil((jxmax+2*side-origin_x)/dx)
hexes=[]
for col in range(col_start,col_end+1):
 x=origin_x+col*dx
 base_y=origin_y+(col%2)*(dy/2)
 row_start=math.floor((jymin-2*side-base_y)/dy)
 row_end=math.ceil((jymax+2*side-base_y)/dy)
 for row in range(row_start,row_end+1):
  y=base_y+row*dy
  coords=[(x+side*math.cos(math.radians(60*k)),y+side*math.sin(math.radians(60*k))) for k in range(6)]
  pg=Polygon(coords)
  if pg.intersects(boundary_geom):
   clipped=pg.intersection(boundary_geom)
   if not clipped.is_empty and clipped.area>1:
    hexes.append({"cell_id":f"J{col:+06d}_{row:+06d}","geometry":clipped,"cell_area_km2":clipped.area/1e6})
grid=gpd.GeoDataFrame(hexes,crs=EA)
pts=gpd.GeoDataFrame(ins,geometry=gpd.points_from_xy(ins["decimalLongitude"],ins["decimalLatitude"]),crs="EPSG:4326").to_crs(EA)
joined=gpd.sjoin(pts,grid[["cell_id","geometry"]],how="left",predicate="within")
if joined["cell_id"].isna().any():
 miss=joined[joined["cell_id"].isna()].copy()
 if len(miss):
  ix=gpd.sjoin(miss.drop(columns=["index_right"],errors="ignore"),grid[["cell_id","geometry"]],how="left",predicate="intersects")
  ix=ix.sort_values("cell_id").drop_duplicates(subset="gbifID")
  joined.loc[ix.index,"cell_id"]=ix["cell_id"]
validj=joined.dropna(subset=["cell_id"]).copy()
obs={"HUMAN_OBSERVATION","MACHINE_OBSERVATION","OBSERVATION"}
spec={"PRESERVED_SPECIMEN","LIVING_SPECIMEN","MATERIAL_SAMPLE","FOSSIL_SPECIMEN"}
validj["observation_record"]=validj["basisOfRecord"].isin(obs).astype(int)
validj["specimen_material_record"]=validj["basisOfRecord"].isin(spec).astype(int)
agg=validj.groupby("cell_id").agg(record_count=("gbifID","size"),unique_dataset_keys=("datasetKey","nunique"),unique_taxon_keys=("taxonKey","nunique"),unique_species_keys=("speciesKey","nunique"),observation_records=("observation_record","sum"),specimen_material_records=("specimen_material_record","sum")).reset_index()
src=validj.groupby(["cell_id","datasetKey"]).size().rename("n").reset_index()
dom=src.sort_values(["cell_id","n"],ascending=[True,False]).drop_duplicates("cell_id").rename(columns={"datasetKey":"dominant_dataset_key","n":"dominant_dataset_records"})
agg=agg.merge(dom[["cell_id","dominant_dataset_key","dominant_dataset_records"]],on="cell_id",how="left")
agg["dominant_dataset_share_pct"]=100*agg["dominant_dataset_records"]/agg["record_count"]
grid=grid.merge(agg,on="cell_id",how="left")
for c in ["record_count","unique_dataset_keys","unique_taxon_keys","unique_species_keys","observation_records","specimen_material_records","dominant_dataset_records"]:
 grid[c]=grid[c].fillna(0).astype(int)
grid["dominant_dataset_share_pct"]=grid["dominant_dataset_share_pct"].fillna(0)
grid["coverage_class"]=pd.cut(grid["record_count"],bins=[-1,0,1,10,50,200,100000000],labels=["0","1","2-10","11-50","51-200",">200"]).astype(str)
gpkg=P/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.gpkg"
csv=P/"02_HEX_COVERAGE"/"JORDAN_GBIF_10KM_HEX_COVERAGE.csv"
grid.to_file(gpkg,layer="jordan_gbif_10km_hex_coverage",driver="GPKG")
grid.drop(columns="geometry").to_csv(csv,index=False)
fig,ax=plt.subplots(figsize=(10,9))
plot=grid.copy();plot["records_plot"]=plot["record_count"].replace(0,np.nan)
plot.plot(column="records_plot",ax=ax,legend=True,norm=LogNorm(vmin=1,vmax=max(2,int(grid["record_count"].max()))),edgecolor="black",linewidth=.1,missing_kwds={"color":"#eeeeee","label":"0 records"},legend_kwds={"label":"GBIF records per 10-km hexagon (log scale)","shrink":.7})
boundary.boundary.plot(ax=ax,color="black",linewidth=.8)
ax.set_title("Jordan — GBIF occurrence-record coverage\n10 km across-flats hexagons | public API coordinate records")
ax.set_axis_off()
fig.text(.02,.02,"Record coverage only; not species richness, abundance, or proof of absence.",fontsize=8)
plt.tight_layout()
png=P/"03_MAPS"/"JORDAN_GBIF_10KM_HEX_RECORD_COVERAGE.png"
fig.savefig(png,dpi=300,bbox_inches="tight");plt.close(fig)
summary={
"phase":73,"status":"SPATIAL_VALIDATION_AND_GRID_COMPLETE_WITH_QUALIFICATIONS",
"api_coordinate_rows":n,"valid_numeric_coordinate_rows":int(valid.sum()),"invalid_or_missing_coordinate_rows":int((~valid).sum()),
"inside_jordan_polygon":int(inside.sum()),"outside_jordan_polygon":int((~inside).sum()),
"inside_share_of_api_rows_pct":round(100*inside.sum()/n,4) if n else None,
"country_boundary_source":"Natural Earth Admin 0 Countries 1:10m v5.1.1","country_boundary_feature":"Jordan (SOVEREIGNT=Jordan)","boundary_crs":"EPSG:4326","boundary_valid":bool(poly.is_valid),"shared_lattice_origin_epsg6933":{"x":float(origin_x),"y":float(origin_y)},"lattice_alignment_reference":"Syria Phase 04 grid origin and orientation",
"grid_cells":len(grid),"grid_definition":"10 km across-flats hexagons; EPSG:6933; clipped to Natural Earth Jordan polygon; exact lattice origin and orientation shared with Syria Phase 04 grid",
"records_assigned_to_grid":int(grid.record_count.sum()),"records_unassigned_after_country_filter":int(len(ins)-grid.record_count.sum()),
"cells_with_records":int((grid.record_count>0).sum()),"cells_without_records":int((grid.record_count==0).sum()),
"area_cells_with_records_km2":round(float(grid.loc[grid.record_count>0,"cell_area_km2"].sum()),3),
"area_cells_without_records_km2":round(float(grid.loc[grid.record_count==0,"cell_area_km2"].sum()),3),
"max_records_per_cell":int(grid.record_count.max()),"median_records_nonempty_cell":float(grid.loc[grid.record_count>0,"record_count"].median()),
"outputs":{"inside_csv_gzip":str((P/"01_COUNTRY_VALIDATION"/"GBIF_JORDAN_OCCURRENCES_POINT_IN_POLYGON.csv.gz").relative_to(R)),"outside_review_csv_gzip":str((P/"01_COUNTRY_VALIDATION"/"GBIF_JORDAN_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv.gz").relative_to(R)),"grid_csv":str(csv.relative_to(R)),"grid_gpkg":str(gpkg.relative_to(R)),"map":str(png.relative_to(R))},
"interpretation":"Point-in-polygon country scope screen only; no claim of coordinate precision or ecological validity. Zero-record cells are observation-coverage gaps, not species absence."}
(P/"04_REPORTS"/"PHASE_73_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
(P/"04_REPORTS"/"PHASE_73_REPORT.md").write_text(f"""# Phase 73 — Jordan Spatial Validation and 10-km Grid

**Status:** {summary['status']}

## Results
- API coordinate records: {n}
- Numeric valid coordinate pairs: {int(valid.sum())}
- Points inside Natural Earth Jordan polygon: {int(inside.sum())}
- Points outside Jordan polygon: {int((~inside).sum())}
- Inside share: {summary['inside_share_of_api_rows_pct']}%
- Equal-area 10-km hexagons: {len(grid)} (EPSG:6933)
- Records assigned to grid: {int(grid.record_count.sum())}
- Cells with records: {int((grid.record_count>0).sum())}
- Cells without records: {int((grid.record_count==0).sum())}

## Outputs
- Country-filtered coordinate records: 01_COUNTRY_VALIDATION/GBIF_JORDAN_OCCURRENCES_POINT_IN_POLYGON.csv.gz
- Outside-country review: 01_COUNTRY_VALIDATION/GBIF_JORDAN_COORDINATES_OUTSIDE_COUNTRY_REVIEW.csv.gz
- Grid CSV and GeoPackage: 02_HEX_COVERAGE/
- Coverage map: 03_MAPS/JORDAN_GBIF_10KM_HEX_RECORD_COVERAGE.png

## Limitations
This is a country-scope QA screen using Natural Earth, not a full coordinate-accuracy audit. The API acquisition is a changing public-search snapshot rather than a registered GBIF download DOI. Occurrence coverage is not abundance, true richness, occupancy or species absence.
""",encoding="utf-8")
print(json.dumps(summary,ensure_ascii=False))
