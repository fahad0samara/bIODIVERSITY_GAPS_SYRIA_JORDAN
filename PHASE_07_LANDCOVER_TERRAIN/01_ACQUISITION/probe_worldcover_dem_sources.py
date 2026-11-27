import requests,json,math
s=requests.Session(); s.headers["User-Agent"]="Biodiversity-Gaps-Syria-Jordan/1.0"
tiles=["N30E033","N30E036","N33E033","N33E036"]
for t in tiles:
 u=f"https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{t}_Map.tif"
 try:
  r=s.head(u,timeout=30,allow_redirects=True); print("WORLDCOVER",t,r.status_code,r.headers.get("Content-Length"),r.headers.get("ETag"))
 except Exception as e: print("WORLDCOVER",t,"ERROR",repr(e))
url="https://earth-search.aws.element84.com/v1/search"
body={"collections":["cop-dem-glo-30"],"bbox":[35.5,32.3,37.0,33.5],"limit":100}
try:
 r=s.post(url,json=body,timeout=60); print("STAC_STATUS",r.status_code); r.raise_for_status()
 data=r.json(); print("STAC_FEATURES",len(data.get("features",[])))
 for f in data.get("features",[]):
  assets=f.get("assets",{})
  print("DEM_ITEM",f.get("id"),{k:v.get("href") for k,v in assets.items() if "data" in k.lower() or "dem" in k.lower()})
except Exception as e: print("STAC_ERROR",repr(e))
