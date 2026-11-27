from pathlib import Path
import zipfile,sqlite3,json,rasterio,pyogrio
root=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
acq=root/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"/"01_ACQUISITION"
out=root/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"/"02_PROCESSING"
zpath=acq/"syria-latest-free.gpkg.zip"
gpkg=out/"syria_osm_latest.gpkg"
with zipfile.ZipFile(zpath) as z:
 print("README",z.read("README").decode("utf-8","replace")[:4000])
 if not gpkg.exists(): 
  with z.open("syria.gpkg") as src, gpkg.open("wb") as dst:
   import shutil; shutil.copyfileobj(src,dst)
layers=pyogrio.list_layers(gpkg)
print("LAYERS",layers.tolist())
con=sqlite3.connect(gpkg)
contents=con.execute("select table_name,data_type,srs_id from gpkg_contents").fetchall()
print("CONTENTS",contents)
con.close()
r=rasterio.open(acq/"syr_pd_2020_1km.tif")
print("POP_META",json.dumps({"crs":str(r.crs),"bounds":tuple(r.bounds),"shape":[r.height,r.width],"nodata":r.nodata,"dtype":r.dtypes,"resolution":r.res}))
