import json,csv,requests,time
from pathlib import Path
from datetime import datetime,timezone
D=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\01_DISCOVERY")
src=json.loads((D/"GBIF_PHASE01_DISCOVERY.json").read_text(encoding="utf-8"))
s=requests.Session(); s.headers["User-Agent"]="Biodiversity-Gaps-Syria-Jordan/0.2 (metadata enrichment)"
out={"retrieved_utc":datetime.now(timezone.utc).isoformat(),"taxa":{},"datasets":{},"errors":[]}
# Resolve kingdom/class/phylum keys to GBIF taxon names.
keys=set()
for c in ["SY","JO"]:
 for facet in ["kingdomKey","classKey","phylumKey"]:
  for v in src["countries"][c]["coordinate_facets"].get(facet,{}).get("values",[]):
   keys.add(v["name"])
for key in sorted(keys,key=lambda x:int(x) if x.isdigit() else 999999999):
 try:
  r=s.get(f"https://api.gbif.org/v1/species/{key}",timeout=30)
  if r.status_code==200:
   j=r.json(); out["taxa"][key]={k:j.get(k) for k in ["key","scientificName","canonicalName","rank","kingdom","phylum","class","status"]}
  else: out["errors"].append({"taxonKey":key,"status":r.status_code})
 except Exception as e: out["errors"].append({"taxonKey":key,"error":repr(e)})
 time.sleep(.08)
# Fetch top 15 dataset records per country; de-duplicate keys.
dataset_counts={}
for c in ["SY","JO"]:
 vals=src["countries"][c]["coordinate_facets"]["datasetKey"]["values"]
 for v in vals[:15]:
  dataset_counts[v["name"]]=dataset_counts.get(v["name"],0)+v["count"]
for key in dataset_counts:
 try:
  r=s.get(f"https://api.gbif.org/v1/dataset/{key}",timeout=30)
  if r.status_code==200:
   j=r.json()
   out["datasets"][key]={k:j.get(k) for k in ["key","title","type","publishingOrganizationKey","publishingCountry","license","doi","homepage","description"]}
   out["datasets"][key]["country_coordinate_record_counts"]={}
   for c in ["SY","JO"]:
    out["datasets"][key]["country_coordinate_record_counts"][c]=next((v["count"] for v in src["countries"][c]["coordinate_facets"]["datasetKey"]["values"] if v["name"]==key),0)
  else: out["errors"].append({"datasetKey":key,"status":r.status_code})
 except Exception as e: out["errors"].append({"datasetKey":key,"error":repr(e)})
 time.sleep(.08)
(D/"GBIF_METADATA_ENRICHMENT.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
with (D/"TOP_DATASET_REGISTER.csv").open("w",newline="",encoding="utf-8-sig") as f:
 w=csv.writer(f); w.writerow(["datasetKey","title","publishingCountry","license","doi","Syria_coordinate_records","Jordan_coordinate_records"])
 for key,j in sorted(out["datasets"].items(),key=lambda kv:sum(kv[1]["country_coordinate_record_counts"].values()),reverse=True):
  w.writerow([key,j.get("title"),j.get("publishingCountry"),j.get("license"),j.get("doi"),j["country_coordinate_record_counts"]["SY"],j["country_coordinate_record_counts"]["JO"]])
print(json.dumps({"taxon_keys_resolved":len(out["taxa"]),"dataset_metadata_resolved":len(out["datasets"]),"errors":out["errors"],"top_datasets":[{"key":k,"title":v.get("title"),"license":v.get("license"),"SY":v["country_coordinate_record_counts"]["SY"],"JO":v["country_coordinate_record_counts"]["JO"]} for k,v in sorted(out["datasets"].items(),key=lambda kv:sum(kv[1]["country_coordinate_record_counts"].values()),reverse=True)[:10]]},indent=2,ensure_ascii=False))
