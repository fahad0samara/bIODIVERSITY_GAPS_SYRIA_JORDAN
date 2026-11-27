import json
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
class X(HTMLParser):
 def __init__(self): super().__init__(); self.t=[]; self.links=[]
 def handle_data(self,d): self.t.append(d)
 def handle_starttag(self,t,a):
  if t=="a":
   z=dict(a)
   if z.get("href"): self.links.append(z["href"])
out=[]
for fn in ["keyword_get.html","keyword_guid_get.html"]:
 p=X(); raw=(B/"03_TARGETED_SEARCH_TESTS"/fn).read_text(encoding="utf-8",errors="replace"); p.feed(raw)
 tx=" ".join(" ".join(p.t).split())
 item={"file":fn,"text_tail":tx[-5000:],"media_links":[x for x in p.links if "/media/" in x.lower()],"result_links":[x for x in p.links if "result" in x.lower()]}
 out.append(item)
(B/"04_REPORTS"/"PHASE49_SEARCH_RESPONSE_INSPECTION.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{"file":x["file"],"text_tail":x["text_tail"][-1000:],"media_links":x["media_links"][:20]} for x in out],ensure_ascii=True,indent=2))
