import requests,json,csv
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
OUT=ROOT/"03_FOCUSED_FTS_FOLLOWUP"; OUT.mkdir(parents=True,exist_ok=True)
queries=["Bahrat Ataibe","Bahrat-el-Atebe","Bahrat Syria","Ataibe Christiansen","Christiansen Bahrat","Christiansen Syria Entomology","K Christiansen Syria","Bahrat 1952","Bahrat 1953","Bahr Ataibe 135 c","Monomorium Christiansen"]
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0"})
rows=[]
for i,q in enumerate(queries,1):
    for page in range(1,4):
        url="https://fts.lib.harvard.edu/fts/search?query="+quote(q)+(f"&page={page}" if page>1 else "")
        try:
            r=s.get(url,timeout=(10,25)); soup=BeautifulSoup(r.text,"html.parser")
            summary=soup.select_one("#summary")
            hits=[]
            for el in soup.select(".recordrow"):
                a=el.select_one("a.record-title"); c=el.select_one(".result_context")
                hits.append({"title":a.get_text(" ",strip=True) if a else "",
                             "url":a.get("href","") if a else "",
                             "context":c.get_text(" ",strip=True) if c else ""})
            rec={"query":q,"page":page,"status":r.status_code,"summary":summary.get_text(" ",strip=True) if summary else "","hits":hits}
            rows.append(rec)
            (OUT/f"Q{i:02d}_P{page}.html").write_bytes(r.content)
            print(i,page,r.status_code,rec["summary"],"hits",len(hits))
            if not hits or page==1 and "1 - 1 of 1" in rec["summary"]: break
        except Exception as e:
            rows.append({"query":q,"page":page,"error":str(e)}); print(i,page,"ERROR")
            break
    (OUT/"PHASE53_FOCUSED_FTS_RESULTS.json").write_text(json.dumps(rows,ensure_ascii=True,indent=2),encoding="utf-8")
with (OUT/"PHASE53_FOCUSED_FTS_HITS.csv").open("w",newline="",encoding="utf-8") as f:
    w=csv.writer(f); w.writerow(["query","page","summary","title","url","context"])
    for rec in rows:
        for h in rec.get("hits",[]): w.writerow([rec["query"],rec["page"],rec.get("summary",""),h["title"],h["url"],h["context"]])
print("DONE",len(rows),"pages",sum(len(x.get("hits",[])) for x in rows),"hits")
