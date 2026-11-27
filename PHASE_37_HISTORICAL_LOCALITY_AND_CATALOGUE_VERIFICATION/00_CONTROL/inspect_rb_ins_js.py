import requests,re
from pathlib import Path
base="https://darwin.naturalsciences.be/dw_public/form/js/code/"
files=["services/app_content.js?v=20231213","controllers/darwinControllerDetail.js?v=20231213","services/app_no_frame.js?v=20231213"]
out=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_37_HISTORICAL_LOCALITY_AND_CATALOGUE_VERIFICATION\01_PUBLISHER_RECORD_CHECKS")
for f in files:
 r=requests.get(base+f,timeout=20); p=out/(f.split("/")[-1].split("?")[0]); p.write_text(r.text,encoding="utf-8")
 print("\nFILE",f,r.status_code,len(r.text))
 for i,line in enumerate(r.text.splitlines(),1):
  if any(k in line.lower() for k in ["backend","specimen","uuid","latitude","longitude","http.post","http.get","getspecimen"]):print(i,line[:500])
