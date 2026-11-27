import requests,json,re
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
class P(HTMLParser):
 def __init__(self): super().__init__(); self.t=[]; self.links=[]
 def handle_data(self,d): self.t.append(d)
 def handle_starttag(self,t,a):
  if t=="a":
   z=dict(a)
   if z.get("href"): self.links.append(z["href"])
url="https://mczbase.mcz.harvard.edu/media/findMedia.cfm"
params={"execute":"true","method":"getMedia","related_cataloged_item":"MCZ:Ent:843621","collection_object_id":"5930562","media_relationship_type":"ANY cataloged_item","media_type":"image"}
try:
 r=requests.get(url,params=params,headers={"User-Agent":"Mozilla/5.0"},timeout=(8,20))
 p=P(); p.feed(r.text); tx=" ".join(" ".join(p.t).split())
 out={"status":r.status_code,"url":r.url,"bytes":len(r.content),"media_links":[x for x in p.links if "/media/" in x.lower()],"media_ids":sorted(set(re.findall(r"media_id[=:/](\d+)",r.text))),"text_tail":tx[-3500:]}
 (B/"03_TARGETED_SEARCH_TESTS"/"relation_843621_with_id.html").write_bytes(r.content)
except Exception as e: out={"error":repr(e)}
(B/"04_REPORTS"/"PHASE49_RELATION_WITH_ID_RESULT.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps(out,ensure_ascii=True,indent=2))
