import requests,json,hashlib
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_50_MCZ_ARCHIVAL_RECORDS_AND_DIGITIZATION_PATHWAY")
for d in ["01_INSTITUTIONAL_POLICY","02_ENTOMOLOGY_COLLECTION","03_CONTACT_AND_ARCHIVAL_ROUTE","04_REPORTS"]:(B/d).mkdir(parents=True,exist_ok=True)
sources=[
("mcz_collection_policy","https://www.mcz.harvard.edu/collection-management-policy","01_INSTITUTIONAL_POLICY"),
("mcz_database","https://www.mcz.harvard.edu/database","01_INSTITUTIONAL_POLICY"),
("mcz_entomology_collection","https://www.mcz.harvard.edu/entomology-research-collection","02_ENTOMOLOGY_COLLECTION"),
("mcz_entomology_policies","https://www.mcz.harvard.edu/entomology-collection-policies","02_ENTOMOLOGY_COLLECTION"),
("mcz_contact","https://www.mcz.harvard.edu/contact","03_CONTACT_AND_ARCHIVAL_ROUTE"),
]
class T(HTMLParser):
 def __init__(self):super().__init__();self.a=[]
 def handle_data(self,d):
  z=" ".join(d.split())
  if z:self.a.append(z)
out=[]
S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0 (compatible; collection metadata research)"})
for name,url,folder in sources:
 try:
  r=S.get(url,timeout=(10,30))
  (B/folder/(name+".html")).write_bytes(r.content)
  t=T();t.feed(r.text);txt="\n".join(t.a)
  (B/folder/(name+".txt")).write_text(txt,encoding="utf-8")
  out.append({"name":name,"url":url,"status":r.status_code,"bytes":len(r.content),"sha256":hashlib.sha256(r.content).hexdigest(),"text_chars":len(txt),"saved_html":folder+"/"+name+".html","saved_text":folder+"/"+name+".txt","contains_analog_record_terms":any(k in txt.lower() for k in ["ledger","field notes","archival","digitiz","media requests","entomology"])})
 except Exception as e:out.append({"name":name,"url":url,"error":repr(e)})
(B/"04_REPORTS"/"PHASE50_SOURCE_ACQUISITION.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2))
