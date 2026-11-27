import requests,time,gzip,json
from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION\01_API_RAW\GBIF_JORDAN_API_PAGES.jsonl.gz")
pages=rows=0
with gzip.open(p,"rt",encoding="utf-8") as f:
 for line in f:
  j=json.loads(line);pages+=1;rows+=len(j["results"])
print("partial_pages",pages,"partial_rows",rows)
s=requests.Session();s.headers.update({"User-Agent":"BiodiversityObservationCoverageResearch/1.0"})
for off in [31200,31500,31800]:
 t=time.time();r=s.get("https://api.gbif.org/v1/occurrence/search",params={"country":"JO","hasCoordinate":"true","limit":300,"offset":off},timeout=60);print("session",off,r.status_code,len(r.content),round(time.time()-t,3),flush=True)
