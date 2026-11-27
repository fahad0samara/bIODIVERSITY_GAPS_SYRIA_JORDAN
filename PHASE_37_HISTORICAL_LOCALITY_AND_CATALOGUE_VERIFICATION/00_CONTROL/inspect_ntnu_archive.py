import requests,re,json
from pathlib import Path
u="https://ipt.gbif.no/archive.do?r=trh_terrestrial_limnic_invertebrates"
r=requests.get(u,stream=True,timeout=25)
print("status",r.status_code,"headers",dict(r.headers))
chunk=next(r.iter_content(2048),b"")
print("first_bytes",len(chunk),"signature",chunk[:16])
r.close()
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\02_DATASET_SOURCE_CHECKS\NTNU_RESOURCE.txt")
t=p.read_text(encoding="utf-8",errors="replace")
for pattern in ["263,132","263132","records","occurrences","download","archive.do","trh_terrestrial"]:
 print(pattern, [m.start() for m in re.finditer(pattern,t,re.I)][:12])
