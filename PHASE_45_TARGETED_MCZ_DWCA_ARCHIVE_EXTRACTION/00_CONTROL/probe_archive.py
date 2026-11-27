import requests
from pathlib import Path
OUT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_45_TARGETED_MCZ_DWCA_ARCHIVE_EXTRACTION")
base="https://digir.mcz.harvard.edu/ipt/"
for name,u in [("EML",base+"eml.do?r=mczbase"),("ARCHIVE",base+"archive.do?r=mczbase")]:
 try:
  r=requests.get(u,headers={"User-Agent":"Mozilla/5.0"},stream=True,timeout=(15,45))
  print(name,"status",r.status_code,"final",r.url,"length",r.headers.get("Content-Length"),"type",r.headers.get("Content-Type"),"disposition",r.headers.get("Content-Disposition"),flush=True)
  if name=="EML" and r.status_code==200:
   data=r.content;(OUT/"01_ARCHIVE_METADATA/MCZBASE_EML.xml").write_bytes(data);print("EML_BYTES",len(data),flush=True)
  r.close()
 except Exception as e:print(name,"ERROR",repr(e),flush=True)
