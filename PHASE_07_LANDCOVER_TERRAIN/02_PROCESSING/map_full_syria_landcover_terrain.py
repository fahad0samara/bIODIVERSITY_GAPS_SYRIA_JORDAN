from pathlib import Path
import geopandas as gpd,matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt,json
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
PH=ROOT/"PHASE_07_LANDCOVER_TERRAIN"; OUT=PH/"03_HEX_ENVIRONMENT"; MAP=ROOT/"04_MAPS"
g=gpd.read_file(OUT/"SYRIA_FULL_GBIF_HEX_LANDCOVER_TERRAIN_COVARIATES.gpkg")
def save(metric,title,file,legend):
 fig,ax=plt.subplots(figsize=(11,10))
 kw={"title":title} if legend else {"label":title,"shrink":.7}
 g.plot(column=metric,ax=ax,legend=True,categorical=legend,edgecolor="black",linewidth=.08,missing_kwds={"color":"#eeeeee","label":"No data"},legend_kwds=kw)
 ax.set_title("Syria — "+title+"\n10 km hexagons | full-country environmental context")
 ax.set_axis_off()
 fig.text(.02,.02,"Environmental context only; not a species-richness, abundance, habitat-quality or sampling-effort map.",fontsize=8)
 plt.tight_layout(); p=MAP/file; fig.savefig(p,dpi=300,bbox_inches="tight"); plt.close(fig); return str(p.relative_to(ROOT))
paths=[]
paths.append(save("worldcover_dominant_class_name","ESA WorldCover 2021 dominant land-cover class","SYRIA_FULL_WORLDCOVER_DOMINANT_CLASS.png",True))
paths.append(save("elevation_mean_m","Copernicus DEM GLO-30 mean elevation (m)","SYRIA_FULL_DEM_MEAN_ELEVATION.png",False))
paths.append(save("slope_mean_deg","Approximate mean slope (degrees)","SYRIA_FULL_DEM_MEAN_SLOPE.png",False))
print(json.dumps({"maps":paths},indent=2))
