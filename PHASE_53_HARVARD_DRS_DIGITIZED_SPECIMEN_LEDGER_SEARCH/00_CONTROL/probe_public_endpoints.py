import requests, json, hashlib, time
from pathlib import Path
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
OUT=ROOT/"01_PUBLIC_ENDPOINT_PROBES"
OUT.mkdir(parents=True,exist_ok=True)
S=requests.Session()
S.headers.update({"User-Agent":"Mozilla/5.0 (compatible; archival-research/1.0)","Accept":"text/html,application/json,application/xml,*/*"})
targets=[
("DRS2_search_Christiansen", "https://nrs.harvard.edu/drs/apiV10/searchMetadata/"+quote('Christiansen')),
("DRS2_search_Bahr_Ataibe", "https://nrs.harvard.edu/drs/apiV10/searchMetadata/"+quote('"Bahr Ataibe"')),
("DRS2_search_843621", "https://nrs.harvard.edu/drs/apiV10/searchMetadata/"+quote('843621')),
("FTS_search_Christiansen", "https://fts.lib.harvard.edu/fts/search?query="+quote('Christiansen')),
("FTS_search_Bahr_Ataibe", "https://fts.lib.harvard.edu/fts/search?query="+quote('"Bahr Ataibe"')),
("FTS_search_135c", "https://fts.lib.harvard.edu/fts/search?query="+quote('"135-c"')),
("HOLLIS_archives_Christiansen", "https://hollisarchives.lib.harvard.edu/search?utf8=%E2%9C%93&op%5B%5D=&q=Christiansen&commit=Search"),
("HOLLIS_archives_Bahr_Ataibe", "https://hollisarchives.lib.harvard.edu/search?utf8=%E2%9C%93&op%5B%5D=&q=Bahr+Ataibe&commit=Search"),
("HOLLIS_archives_Entomology", "https://hollisarchives.lib.harvard.edu/search?utf8=%E2%9C%93&op%5B%5D=&q=Entomology&commit=Search"),
("BHL_search_Christiansen", "https://www.biodiversitylibrary.org/search?searchTerm=Christiansen&searchCat=All"),
("BHL_search_Bahr_Ataibe", "https://www.biodiversitylibrary.org/search?searchTerm=Bahr%20Ataibe&searchCat=All"),
]
rows=[]
for name,url in targets:
    rec={"name":name,"url":url}
    try:
        resp=S.get(url,timeout=(10,25),allow_redirects=True)
        body=resp.content
        rec.update(status=resp.status_code,final_url=resp.url,bytes=len(body),content_type=resp.headers.get("content-type"),sha256=hashlib.sha256(body).hexdigest())
        (OUT/(name+".html")).write_bytes(body)
        txt=resp.text[:2500]
        rec["snippet"]=txt
        print(name,resp.status_code,len(body),resp.url)
    except Exception as e:
        rec["error"]=repr(e); print(name,"ERROR",repr(e))
    rows.append(rec)
(OUT/"PHASE53_ENDPOINT_PROBE_RESULTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print("PROBES",len(rows),"SAVED",OUT)
