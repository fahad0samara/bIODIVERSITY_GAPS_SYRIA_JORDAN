import requests,json,csv
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import quote
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_55_CHRISTIANSEN_PUBLICATION_AND_COLLECTION_SERIES_CROSSWALK")
OUT=ROOT/"03_FTS_SEARCH";s=requests.Session();s.headers.update({"User-Agent":"Mozilla/5.0"})
qs=["Bahr Atibe","Bahr Atibe July 10 1953","Cyphoderus assimilis","Lasius emarginatus Wadi Jahhnam Christiansen","K Christiansen leg MCZ Lebanon"]
rows=[]
for i,q in enumerate(qs,11):
 try:
  r=s.get("https://fts.lib.harvard.edu/fts/search?query="+quote(q),timeout=(10,25));soup=BeautifulSoup(r.text,"html.parser");sm=soup.select_one("#summary");hits=[]
  for el in soup.select(".recordrow"):
   a=el.select_one("a.record-title");c=el.select_one(".result_context")
   hits.append({"title":a.get_text(" ",strip=True) if a else "","url":a.get("href","") if a else "","context":c.get_text(" ",strip=True) if c else ""})
  rows.append({"query":q,"status":r.status_code,"summary":sm.get_text(" ",strip=True) if sm else "","hits":hits})
  (OUT/f"Q{i:02d}.html").write_bytes(r.content);print(i,r.status_code,rows[-1]["summary"],"hits",len(hits))
 except Exception as e:rows.append({"query":q,"error":repr(e)})
(OUT/"PHASE55_FTS_TARGETED_FOLLOWUP.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
with (OUT/"PHASE55_FTS_TARGETED_FOLLOWUP.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["query","summary","title","url","context"])
 for x in rows:
  for h in x.get("hits",[]):w.writerow([x["query"],x.get("summary",""),h["title"],h["url"],h["context"]])
print("DONE",len(rows),"queries",sum(len(x.get("hits",[])) for x in rows),"hits")
