from pathlib import Path
p=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_72_JORDAN_GBIF_PUBLIC_API_ACQUISITION\00_CONTROL\acquire_jordan_pagewise_resume.py")
s=p.read_text(encoding="utf-8").replace("PAGE=300;WORKERS=12;local=threading.local()","PAGE=300;WORKERS=4;local=threading.local()")
p.write_text(s,encoding="utf-8")
print("workers set to 4; existing page files will be resumed")
