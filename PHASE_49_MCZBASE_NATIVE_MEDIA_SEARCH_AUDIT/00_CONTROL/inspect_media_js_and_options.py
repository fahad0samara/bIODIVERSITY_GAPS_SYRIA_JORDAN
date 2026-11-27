import requests,json,re
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
html=(B/"03_TARGETED_SEARCH_TESTS"/"native_find_media.html").read_text(encoding="utf-8",errors="replace")
class P(HTMLParser):
 def __init__(self): super().__init__(); self.select=None; self.selects={}; self.options=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=="select": self.select=d.get("name"); self.selects[self.select]=[]
  elif t=="option" and self.select: self.options.append({"select":self.select,"value":d.get("value")})
 def handle_data(self,d):
  if self.select and self.options: self.options[-1]["text"]=d.strip()
 def handle_endtag(self,t):
  if t=="select": self.select=None
p=P(); p.feed(html)
S=requests.Session()
jsurl="https://mczbase.mcz.harvard.edu/media/js/media.js?v=20261022180839"
r=S.get(jsurl,timeout=(10,25))
(B/"02_FORM_SCHEMA"/"media.js").write_bytes(r.content)
raw=r.text
hits=[]
for line_no,line in enumerate(raw.splitlines(),1):
 if any(x in line.lower() for x in ["getmedia","execute=true","related_cataloged_item","searchform","ajax","mediaresults","fetch"]):
  hits.append({"line":line_no,"text":line[:1000]})
out={"select_options":p.options,"media_js_status":r.status_code,"media_js_bytes":len(r.content),"relevant_js_lines":hits}
(B/"02_FORM_SCHEMA"/"MEDIA_JS_AND_SELECT_OPTIONS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2)[:16000])
