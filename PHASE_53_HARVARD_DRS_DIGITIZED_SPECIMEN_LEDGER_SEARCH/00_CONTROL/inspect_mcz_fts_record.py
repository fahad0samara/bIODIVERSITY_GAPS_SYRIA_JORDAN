import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
OUT=ROOT/"05_MCZ_DIGITIZED_PUBLICATION"; OUT.mkdir(parents=True,exist_ok=True)
urls=[
"https://nrs.harvard.edu/urn-3:FMUS.MCZ:16948886?n=189",
"https://nrs.harvard.edu/urn-3:FMUS.MCZ:16948886",
"https://pds.lib.harvard.edu/pds/view/16948886",
"https://ids.lib.harvard.edu/ids/view/16948886",
"https://fds.lib.harvard.edu/fds/deliver/16948886",
]
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0"})
rows=[]
for i,u in enumerate(urls,1):
    try:
        r=s.get(u,timeout=(10,30),allow_redirects=True)
        b=r.content; fn=f"ENDPOINT_{i}.bin"
        (OUT/fn).write_bytes(b)
        rows.append({"url":u,"status":r.status_code,"final_url":r.url,"bytes":len(b),"content_type":r.headers.get("content-type"),"sha256":hashlib.sha256(b).hexdigest(),"file":fn,"snippet":r.text[:1200] if "text" in r.headers.get("content-type","") or "html" in r.headers.get("content-type","") else ""})
        print(i,r.status_code,len(b),r.url,r.headers.get("content-type"))
    except Exception as e:
        rows.append({"url":u,"error":repr(e)}); print(i,"ERROR",repr(e))
(OUT/"PHASE53_MCZ_PUBLICATION_ENDPOINTS.json").write_text(json.dumps(rows,ensure_ascii=True,indent=2),encoding="utf-8")
