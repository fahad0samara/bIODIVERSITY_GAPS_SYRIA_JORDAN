import requests,json,csv
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
OUT=ROOT/"04_CATALOGUE_AND_LOCALITY_SEARCH"; OUT.mkdir(parents=True,exist_ok=True)
terms=["843621","843622","843623","843624","843625","843626","543980","Ataibe","Ataibe Djeroud","Ataibe Damaskus","Ataibe Palmyra","Ataibe Karyatein","Ataibe Syria Christiansen"]
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0"})
rows=[]
for i,q in enumerate(terms,1):
    url="https://fts.lib.harvard.edu/fts/search?query="+quote(q)
    try:
        r=s.get(url,timeout=(10,25)); soup=BeautifulSoup(r.text,"html.parser")
        summary=soup.select_one("#summary")
        hits=[]
        for el in soup.select(".recordrow"):
            a=el.select_one("a.record-title"); c=el.select_one(".result_context")
            hits.append({"title":a.get_text(" ",strip=True) if a else "","url":a.get("href","") if a else "","context":c.get_text(" ",strip=True) if c else ""})
        rec={"query":q,"status":r.status_code,"summary":summary.get_text(" ",strip=True) if summary else "","hits":hits}
        (OUT/f"Q{i:02d}.html").write_bytes(r.content)
        print(i,r.status_code,rec["summary"],"hits",len(hits))
    except Exception as e:
        rec={"query":q,"error":str(e)}; print(i,"ERROR")
    rows.append(rec)
(OUT/"PHASE53_CATALOGUE_LOCALITY_FTS.json").write_text(json.dumps(rows,ensure_ascii=True,indent=2),encoding="utf-8")
with (OUT/"PHASE53_CATALOGUE_LOCALITY_FTS.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["query","summary","title","url","context"])
    for rec in rows:
        for h in rec.get("hits",[]): w.writerow([rec["query"],rec.get("summary",""),h["title"],h["url"],h["context"]])
print("DONE",len(rows),"queries",sum(len(x.get("hits",[])) for x in rows),"hits")
