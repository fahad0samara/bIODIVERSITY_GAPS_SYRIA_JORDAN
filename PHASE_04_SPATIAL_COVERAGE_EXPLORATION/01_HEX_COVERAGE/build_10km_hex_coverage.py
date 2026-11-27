from pathlib import Path
import geopandas as gpd, pandas as pd, numpy as np, json, math, datetime, hashlib
from shapely.geometry import Polygon
import matplotlib
matplotlib.use('Agg')
from matplotlib.colors import LogNorm
import matplotlib.pyplot as plt

ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
INP=ROOT/"PHASE_02_GBIF_SYRIA_VALIDATION"/"02_COUNTRY_FILTERED"/"GBIF_SYRIA_OCCURRENCES_POINT_IN_POLYGON.csv"
SHP=ROOT/"01_DATA_RAW"/"BOUNDARIES"/"NE_10M_ADMIN_0_COUNTRIES_5_1_1"/"ne_10m_admin_0_countries.shp"
OUT=ROOT/"PHASE_04_SPATIAL_COVERAGE_EXPLORATION"/"01_HEX_COVERAGE"
MAP=ROOT/"04_MAPS"; MAP.mkdir(parents=True,exist_ok=True)
EQUAL_AREA="EPSG:6933"
country=gpd.read_file(SHP)
syria=country[country["SOVEREIGNT"].astype(str).str.casefold()=="syria"][["geometry"]].to_crs(EQUAL_AREA)
boundary=syria.geometry.iloc[0]
# 10 km across-flats hexagons: side = 10,000/sqrt(3) metres.
side=10000/math.sqrt(3)
dx=1.5*side
dy=math.sqrt(3)*side
xmin,ymin,xmax,ymax=boundary.bounds
hexes=[]; col=0; x=xmin-2*side
while x<=xmax+2*side:
    y=ymin-2*side+(col%2)*(dy/2)
    row=0
    while y<=ymax+2*side:
        coords=[(x+side*math.cos(math.radians(60*k)),y+side*math.sin(math.radians(60*k))) for k in range(6)]
        poly=Polygon(coords)
        if poly.intersects(boundary):
            clipped=poly.intersection(boundary)
            if not clipped.is_empty and clipped.area>1:
                hexes.append({"cell_id":f"H{col:04d}_{row:04d}","geometry":clipped,"cell_area_km2":clipped.area/1e6})
        y+=dy
        row+=1
    x+=dx; col+=1
grid=gpd.GeoDataFrame(hexes,crs=EQUAL_AREA)
df=pd.read_csv(INP,usecols=["gbifID","decimalLatitude","decimalLongitude","datasetKey","taxonKey","speciesKey","basisOfRecord"],dtype={"gbifID":"string","datasetKey":"string","taxonKey":"string","speciesKey":"string"},low_memory=False)
pts=gpd.GeoDataFrame(df,geometry=gpd.points_from_xy(df["decimalLongitude"],df["decimalLatitude"]),crs="EPSG:4326").to_crs(EQUAL_AREA)
joined=gpd.sjoin(pts,grid[["cell_id","geometry"]],how="left",predicate="within")
if joined["cell_id"].isna().any():
    # Assign any rare boundary-coincident point to the intersecting cell with minimum cell_id.
    missing=joined[joined["cell_id"].isna()].copy()
    if len(missing):
        ix=gpd.sjoin(missing.drop(columns=["index_right"],errors="ignore"),grid[["cell_id","geometry"]],how="left",predicate="intersects")
        ix=ix.sort_values("cell_id").drop_duplicates(subset="gbifID")
        joined.loc[ix.index,"cell_id"]=ix["cell_id"]
valid=joined.dropna(subset=["cell_id"]).copy()
obs_types={"HUMAN_OBSERVATION","MACHINE_OBSERVATION","OBSERVATION"}
spec_types={"PRESERVED_SPECIMEN","LIVING_SPECIMEN","MATERIAL_SAMPLE","FOSSIL_SPECIMEN"}
valid["observation_record"]=valid["basisOfRecord"].isin(obs_types).astype(int)
valid["specimen_material_record"]=valid["basisOfRecord"].isin(spec_types).astype(int)
agg=valid.groupby("cell_id").agg(record_count=("gbifID","size"),unique_dataset_keys=("datasetKey","nunique"),unique_taxon_keys=("taxonKey","nunique"),unique_species_keys=("speciesKey","nunique"),observation_records=("observation_record","sum"),specimen_material_records=("specimen_material_record","sum")).reset_index()
src=valid.groupby(["cell_id","datasetKey"]).size().rename("n").reset_index()
dominant=src.sort_values(["cell_id","n"],ascending=[True,False]).drop_duplicates("cell_id")
dominant=dominant.rename(columns={"datasetKey":"dominant_dataset_key","n":"dominant_dataset_records"})
agg=agg.merge(dominant[["cell_id","dominant_dataset_key","dominant_dataset_records"]],on="cell_id",how="left")
agg["dominant_dataset_share_pct"]=100*agg["dominant_dataset_records"]/agg["record_count"]
grid=grid.merge(agg,on="cell_id",how="left")
for c in ["record_count","unique_dataset_keys","unique_taxon_keys","unique_species_keys","observation_records","specimen_material_records","dominant_dataset_records"]:
    grid[c]=grid[c].fillna(0).astype(int)
grid["dominant_dataset_share_pct"]=grid["dominant_dataset_share_pct"].fillna(0)
grid["coverage_class"]=pd.cut(grid["record_count"],bins=[-1,0,1,10,50,200,100000000],labels=["0","1","2-10","11-50","51-200",">200"]).astype(str)
grid.to_file(OUT/"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg",layer="syria_gbif_10km_hex_coverage",driver="GPKG")
tab=grid.drop(columns="geometry").copy()
tab.to_csv(OUT/"SYRIA_GBIF_10KM_HEX_COVERAGE.csv",index=False)
fig,ax=plt.subplots(figsize=(11,10))
plot_grid=grid.copy()
plot_grid["record_count_plot"]=plot_grid["record_count"].replace(0,np.nan)
plot_grid.plot(column="record_count_plot",ax=ax,legend=True,norm=LogNorm(vmin=1,vmax=max(2,int(grid["record_count"].max()))),edgecolor="black",linewidth=0.10,missing_kwds={"color":"#eeeeee","label":"0 records"},legend_kwds={"label":"Records per hexagon (log scale)","shrink":0.68})
syria.boundary.plot(ax=ax,color="black",linewidth=0.8)
ax.set_title("Syria — GBIF occurrence-record coverage\n10 km across-flats hexagons | country-filtered coordinate records")
ax.set_axis_off()
fig.text(0.02,0.02,"Records are observation coverage, not species abundance or biodiversity richness. Grey cells have zero records.",fontsize=8)
plt.tight_layout()
png=MAP/"SYRIA_GBIF_10KM_HEX_RECORD_COVERAGE.png"
fig.savefig(png,dpi=300,bbox_inches="tight"); plt.close(fig)
total=int(grid["record_count"].sum())
summary={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"input_records":len(df),"records_assigned_to_hexes":total,"records_unassigned":int(len(df)-total),"hex_cells_intersecting_syria":len(grid),"hex_cells_with_records":int((grid.record_count>0).sum()),"hex_cells_without_records":int((grid.record_count==0).sum()),"grid_definition":"10 km across-flats hexagons; EPSG:6933; clipped to Natural Earth Syria Admin 0 polygon","total_records_in_cells":total,"maximum_records_in_cell":int(grid.record_count.max()),"median_records_nonempty_cell":float(grid.loc[grid.record_count>0,"record_count"].median()),"top_10_cells_record_share_pct":round(100*grid.nlargest(10,"record_count").record_count.sum()/total,3) if total else None,"map":str(png.relative_to(ROOT)),"gpkg":"SYRIA_GBIF_10KM_HEX_COVERAGE.gpkg","csv":"SYRIA_GBIF_10KM_HEX_COVERAGE.csv","interpretation":"Exploratory observation-coverage surface only. It is not a biodiversity-richness surface and is not corrected for accessibility, effort, dataset/source bias, taxonomic bias, or coordinate uncertainty."}
(OUT/"HEX_COVERAGE_SUMMARY.json").write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps(summary,indent=2,ensure_ascii=False))
