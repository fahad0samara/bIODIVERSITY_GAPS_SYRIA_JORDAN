import requests,json,hashlib,csv
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";AUD=ROOT/"02_READ_ONLY_ENDPOINT_TESTS"
S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0","Accept":"text/html,*/*"})
base="https://mczbase.mcz.harvard.edu"
targets=[
("KEITH_CHRISTIANSON_FORMICIDAE",{"execute":"true","action":"fixedSearch","collector_agent_id":"24172","family":"Formicidae"}),
("KENNETH_CHRISTIANSEN_FORMICIDAE",{"execute":"true","action":"fixedSearch","collector_agent_id":"53750","family":"Formicidae"}),
("KEITH_CHRISTIANSON_ALL",{"execute":"true","action":"fixedSearch","collector_agent_id":"24172"}),
("KENNETH_CHRISTIANSEN_ALL",{"execute":"true","action":"fixedSearch","collector_agent_id":"53750"})
]
rows=[]
for name,params in targets:
 try:
  r=S.get(base+"/Specimens.cfm",params=params,timeout=(15,60));b=r.content
  rec={"name":name,"params":params,"status":r.status_code,"bytes":len(b),"content_type":r.headers.get("content-type"),"final_url":r.url,"sha256":hashlib.sha256(b).hexdigest()}
  fn=name+".html";(OUT/fn).write_bytes(b);rec["saved_file"]=str((OUT/fn).relative_to(ROOT))
  soup=BeautifulSoup(r.text,"html.parser")
  rec["title"]=soup.title.get_text(" ",strip=True) if soup.title else ""
  rec["text"]=" ".join(soup.get_text(" ",strip=True).split())[:5000]
  links=[]
  for a in soup.find_all("a",href=True):
   href=a["href"]
   if "MCZ:" in href or "guid" in href.lower() or "Specimen.cfm" in href:
    links.append({"text":a.get_text(" ",strip=True),"href":href})
  rec["guid_links"]=links
  rec["table_rows"]=[]
  for tr in soup.find_all("tr"):
   cells=[c.get_text(" ",strip=True) for c in tr.find_all(["th","td"])]
   if any(cells):rec["table_rows"].append(cells)
  print(name,r.status_code,len(b),rec["title"],"tables",len(rec["table_rows"]),"guid",len(links))
 except Exception as e:rec={"name":name,"error":repr(e)};print(name,"ERROR",repr(e))
 rows.append(rec)
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_AGENT_COLLECTION_SEARCH_RESULTS.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
with (ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_AGENT_COLLECTION_TABLES.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.writer(f);w.writerow(["search","row_index","cells"])
 for rec in rows:
  for i,row in enumerate(rec.get("table_rows",[])):w.writerow([rec["name"],i," | ".join(row)])
print("DONE",len(rows),"searches","200",sum(1 for x in rows if x.get("status")==200))
