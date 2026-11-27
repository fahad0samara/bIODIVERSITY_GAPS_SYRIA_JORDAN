import requests,json,time
from pathlib import Path
from datetime import datetime,timezone
D=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_01_ACQUISITION\01_DISCOVERY")
src=json.loads((D/"GBIF_TAXONOMIC_FACETS.json").read_text(encoding="utf-8"))
s=requests.Session();s.headers["User-Agent"]="Biodiversity-Gaps-Syria-Jordan/0.2"
keys=set()
for c in src["countries"].values():
 for facet in c.values():
  for x in facet: keys.add(str(x["name"]))
out={"retrieved_utc":datetime.now(timezone.utc).isoformat(),"taxa":{},"errors":[]}
for key in sorted(keys,key=lambda x:int(x)):
 try:
  r=s.get(f"https://api.gbif.org/v1/species/{key}",timeout=30)
  r.raise_for_status();j=r.json()
  out["taxa"][key]={k:j.get(k) for k in ["key","scientificName","canonicalName","rank","kingdom","phylum","class"]}
 except Exception as e: out["errors"].append({"key":key,"error":repr(e)})
 time.sleep(.05)
(D/"GBIF_TAXON_NAME_LOOKUP.json").write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding="utf-8")
print(json.dumps({"taxon_keys":len(keys),"resolved":len(out["taxa"]),"errors":out["errors"][:5],"examples":list(out["taxa"].values())[:12]},indent=2,ensure_ascii=False))
