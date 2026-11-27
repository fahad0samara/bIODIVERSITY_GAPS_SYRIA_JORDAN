from pathlib import Path
import requests, hashlib, json, datetime, time
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN")
OUT=ROOT/"PHASE_06_ACCESSIBILITY_ENVIRONMENT"/"01_ACQUISITION"
OUT.mkdir(parents=True,exist_ok=True)
sources=[
 {"name":"OpenStreetMap Syria Geofabrik GeoPackage extract","url":"https://download.geofabrik.de/asia/syria-latest-free.gpkg.zip","path":OUT/"syria-latest-free.gpkg.zip","license":"ODbL 1.0","attribution":"© OpenStreetMap contributors; processed by Geofabrik","role":"road/accessibility network and selected mapped features","source_page":"https://download.geofabrik.de/asia/syria/index.html"},
 {"name":"WorldPop Syria 2020 population density 1km","url":"https://data.worldpop.org/GIS/Population_Density/Global_2000_2020_1km/2020/SYR/syr_pd_2020_1km.tif","path":OUT/"syr_pd_2020_1km.tif","license":"CC BY 4.0","attribution":"WorldPop; DOI 10.5258/SOTON/WP00674","role":"population/accessibility proxy, not direct sampling effort","source_page":"https://hub.worldpop.org/geodata/summary?id=44078"}
]
session=requests.Session()
session.headers.update({"User-Agent":"Biodiversity-Gaps-Syria-Jordan/1.0 (research data acquisition)"})
results=[]
for s in sources:
 p=s["path"]; rec={k:v for k,v in s.items() if k!="path"}; rec["local_path"]=str(p)
 try:
  if p.exists() and p.stat().st_size>0:
   rec["status"]="ALREADY_PRESENT"; rec["bytes"]=p.stat().st_size
  else:
   with session.get(s["url"],stream=True,timeout=(30,180)) as r:
    r.raise_for_status()
    rec["http_status"]=r.status_code
    rec["content_type"]=r.headers.get("Content-Type")
    rec["content_length_header"]=r.headers.get("Content-Length")
    tmp=p.with_suffix(p.suffix+".part")
    h=hashlib.sha256(); n=0; start=time.time()
    with tmp.open("wb") as f:
     for chunk in r.iter_content(chunk_size=1024*1024):
      if chunk:
       f.write(chunk); h.update(chunk); n+=len(chunk)
    tmp.replace(p)
    rec["status"]="DOWNLOADED"; rec["bytes"]=n; rec["sha256"]=h.hexdigest(); rec["download_seconds"]=round(time.time()-start,2)
  if "sha256" not in rec:
   h=hashlib.sha256()
   with p.open("rb") as f:
    for c in iter(lambda:f.read(4*1024*1024),b""): h.update(c)
   rec["sha256"]=h.hexdigest()
  rec["verification"]="SIZE_GT_ZERO_AND_SHA256_COMPUTED"
 except Exception as e:
  rec["status"]="FAILED"; rec["error"]=repr(e)
 results.append(rec)
 log={"created_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"results":results}
 (OUT/"PHASE06_ACQUISITION_LOG.json").write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding="utf-8")
 print(json.dumps(rec,indent=2,ensure_ascii=False),flush=True)
