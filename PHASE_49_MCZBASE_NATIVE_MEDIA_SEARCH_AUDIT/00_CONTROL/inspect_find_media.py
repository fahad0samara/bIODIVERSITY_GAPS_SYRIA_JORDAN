import json,re
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
raw=(B/"03_TARGETED_SEARCH_TESTS"/"native_find_media.html").read_text(encoding="utf-8",errors="replace")
class P(HTMLParser):
 def __init__(self): super().__init__(); self.forms=[]; self.cur=None; self.scripts=[]; self.links=[]
 def handle_starttag(self,t,a):
  d=dict(a)
  if t=="form": self.cur={"action":d.get("action"),"method":d.get("method"),"id":d.get("id"),"inputs":[]}; self.forms.append(self.cur)
  elif t in ("input","select","button") and self.cur is not None: self.cur["inputs"].append({"tag":t,"name":d.get("name"),"id":d.get("id"),"type":d.get("type"),"value":d.get("value")})
  elif t=="script" and d.get("src"): self.scripts.append(d["src"])
  elif t=="a" and d.get("href"): self.links.append(d["href"])
 def handle_endtag(self,t):
  if t=="form": self.cur=None
p=P(); p.feed(raw)
# extract URL-like strings that may be AJAX endpoints
urls=sorted(set(re.findall(r"""['"]([^'"]*(?:\.cfm|\.json|/api/)[^'"]*)['"]""",raw,re.I)))
out={"forms":p.forms,"scripts":p.scripts,"links":p.links[:100],"endpoint_like_strings":urls[:100],"mentions_catalog":("catalog" in raw.lower()),"mentions_search":("search" in raw.lower())}
(B/"02_FORM_SCHEMA"/"MCZBASE_FIND_MEDIA_SCHEMA.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2)[:18000])
