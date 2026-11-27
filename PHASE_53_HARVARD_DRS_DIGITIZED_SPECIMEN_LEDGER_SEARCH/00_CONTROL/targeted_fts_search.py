import requests, json, hashlib, re
from pathlib import Path
from urllib.parse import quote
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_53_HARVARD_DRS_DIGITIZED_SPECIMEN_LEDGER_SEARCH")
OUT=ROOT/"02_TARGETED_FTS_SEARCH"; OUT.mkdir(parents=True,exist_ok=True)
terms=[
"Christiansen Syria", '"Christiansen" "Syria"', "Christiansen Entomology",
'"Bahrat-el-Atebe"', "Bahrat Ataibe", "Ataibe Syria", '"Bahr Ataibe"',
'"135 c" Christiansen', '"135-c" Syria', '"235 c" Christiansen',
'"235-c" Christiansen', "Monomorium Syria", "Christiansen Lebanon",
'"K. Christiansen" Syria', '"Bahrat-el-Atēbe"', "Bahr Ataibe Christiansen"
]
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,*/*"})
allrows=[]
for i,q in enumerate(terms,1):
    url="https://fts.lib.harvard.edu/fts/search?query="+quote(q)
    rec={"query":q,"url":url}
    try:
        r=s.get(url,timeout=(10,30)); txt=r.text
        soup=BeautifulSoup(txt,"html.parser")
        summ=soup.select_one("#summary")
        rec["status"]=r.status_code
        rec["summary"]=summ.get_text(" ",strip=True) if summ else ""
        hits=[]
        for item in soup.select(".recordrow"):
            a=item.select_one("a.record-title")
            ctx=item.select_one(".result_context")
            hits.append({"title":a.get_text(" ",strip=True) if a else "",
                         "url":a.get("href") if a else "",
                         "context":ctx.get_text(" ",strip=True) if ctx else ""})
        rec["hits"]=hits
        (OUT/f"Q{i:02d}.html").write_bytes(r.content)
        print(i,repr(q),r.status_code,rec["summary"],"hits",len(hits))
    except Exception as e:
        rec["error"]=repr(e); print(i,repr(q),"ERROR",repr(e))
    allrows.append(rec)
(OUT/"PHASE53_TARGETED_FTS_RESULTS.json").write_text(json.dumps(allrows,ensure_ascii=False,indent=2),encoding="utf-8")
with (OUT/"PHASE53_TARGETED_FTS_HITS.csv").open("w",encoding="utf-8",newline="") as f:
    import csv
    w=csv.writer(f); w.writerow(["query","summary","title","url","context"])
    for rec in allrows:
        for h in rec.get("hits",[]): w.writerow([rec["query"],rec.get("summary",""),h["title"],h["url"],h["context"]])
print("DONE",len(allrows),"queries; hits",sum(len(x.get("hits",[])) for x in allrows))
