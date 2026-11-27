import requests,json,hashlib
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_51_HARVARD_ARCHIVAL_CATALOGUE_SEARCH")
for d in ["01_HOLLIS_SEARCH","02_LIBRARY_COLLECTIONS","03_REPORTS"]:(B/d).mkdir(parents=True,exist_ok=True)
class P(HTMLParser):
 def __init__(self):super().__init__();self.t=[];self.links=[]
 def handle_data(self,d):
  x=" ".join(d.split())
  if x:self.t.append(x)
 def handle_starttag(self,t,a):
  if t=="a":
   z=dict(a)
   if z.get("href"):self.links.append(z["href"])
queries=[
("repository","https://hollisarchives.lib.harvard.edu/repositories/mcz"),
("christiansen","https://hollisarchives.lib.harvard.edu/repositories/mcz/resources?q%5B%5D=Christiansen"),
("entomology","https://hollisarchives.lib.harvard.edu/repositories/mcz/resources?q%5B%5D=Entomology"),
("field_notes","https://hollisarchives.lib.harvard.edu/repositories/mcz/resources?q%5B%5D=field+notes"),
("specimen_ledger","https://hollisarchives.lib.harvard.edu/repositories/mcz/resources?q%5B%5D=specimen+ledger"),
]
S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0 (compatible; archival catalogue research)"})
out=[]
for name,url in queries:
 try:
  r=S.get(url,timeout=(10,25)); p=P();p.feed(r.text)
  links=[urljoin(r.url,x) for x in p.links]
  relevant=[x for x in links if "/resources/" in x or "/repositories/" in x]
  f=B/"01_HOLLIS_SEARCH"/(name+".html");f.write_bytes(r.content)
  txt="\n".join(p.t);(B/"01_HOLLIS_SEARCH"/(name+".txt")).write_text(txt,encoding="utf-8")
  out.append({"name":name,"url":url,"status":r.status_code,"final_url":r.url,"bytes":len(r.content),"sha256":hashlib.sha256(r.content).hexdigest(),"text_chars":len(txt),"relevant_links":sorted(set(relevant))[:100],"title_preview":txt[:1000]})
 except Exception as e:out.append({"name":name,"url":url,"error":repr(e)})
(B/"03_REPORTS"/"PHASE51_HOLLIS_SEARCH_RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{"name":x["name"],"status":x.get("status"),"bytes":x.get("bytes"),"links":x.get("relevant_links",[])[:15],"error":x.get("error")} for x in out],ensure_ascii=True,indent=2))
