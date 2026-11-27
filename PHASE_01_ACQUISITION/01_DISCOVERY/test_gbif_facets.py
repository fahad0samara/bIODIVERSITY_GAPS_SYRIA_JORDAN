import requests,json
s=requests.Session(); s.headers["User-Agent"]="Biodiversity-Gaps-Syria-Jordan/0.2"
base="https://api.gbif.org/v1/occurrence/search"
out={}
for facet in ["kingdom","kingdomKey","taxonRank","class","classKey","phylum","phylumKey"]:
 try:
  r=s.get(base,params={"country":"SY","hasCoordinate":"true","limit":0,"facet":facet,"facetLimit":50},timeout=45)
  j=r.json()
  out[facet]={"status":r.status_code,"facet_names":[x.get("field") for x in j.get("facets",[])],"values":j.get("facets",[{}])[0].get("counts",[])[:20]}
 except Exception as e: out[facet]={"error":repr(e)}
print(json.dumps(out,indent=2))
