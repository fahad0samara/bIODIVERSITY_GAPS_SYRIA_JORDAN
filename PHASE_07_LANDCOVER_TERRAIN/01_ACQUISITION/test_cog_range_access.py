import rasterio,json
urls=[
"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N30E033_Map.tif",
"/vsicurl/https://copernicus-dem-30m.s3.eu-central-1.amazonaws.com/Copernicus_DSM_COG_10_N32_00_E035_00_DEM/Copernicus_DSM_COG_10_N32_00_E035_00_DEM.tif"
]
for u in urls:
 try:
  with rasterio.open(u) as r:
   print(json.dumps({"url":u,"crs":str(r.crs),"bounds":tuple(r.bounds),"shape":[r.height,r.width],"dtype":r.dtypes,"block_shapes":r.block_shapes,"nodata":r.nodata}))
   a=r.read(1,window=((0,min(32,r.height)),(0,min(32,r.width))))
   print("SAMPLE",a.shape,a.min().item(),a.max().item())
 except Exception as e: print("ERROR",u,repr(e))
