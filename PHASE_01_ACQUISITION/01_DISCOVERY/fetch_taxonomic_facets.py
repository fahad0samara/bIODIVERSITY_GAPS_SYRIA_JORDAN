import requests,json,time
from pathlib import Path
from datetime import datetime,timezone
D=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\01_DISCOVERY")
s=requests.Session();s.headers["User-Agent"]="Biodiversity-Gaps-Syria-Jordan/0.2"
out={"retrieved_utc":datetime.now(timezone.utc).isoformat(),"countries":{}}
for country in ["SY","JO"]:
 out["countries"][country]={}
 for facet in ["kingdomKey","phylumKey","classKey"]:
  r=s.get("https://api.gbif.org/v1/occurrence/search",params={"country":country,"hasCoordinate":"true","limit":0,"facet":facet,"facetLimit":100},timeout=60)
  r.raise_for_status();j=r.json()
  out["countries"][country][facet]=j.get("facets",[{}])[0].get("counts",[])
  time.sleep(.2)
(D/"GBIF_TAXONOMIC_FACETS.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({c:{f:len(v) for f,v in out["countries"][c].items()} for c in out["countries"]},indent=2))
