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
S=requests.Session(); S.headers.update({"User-Agent":"Mozilla/5.0"})
base="https://mczbase.mcz.harvard.edu/media/findMedia.cfm"
targets=["843621","843622","843623","843624","843625","843626"]
out=[]
for cat in targets:
 params={"execute":"true","method":"getMedia","related_cataloged_item":f"MCZ:Ent:{cat}","media_relationship_type":"ANY cataloged_item","media_type":"image"}
 try:
  r=S.get(base,params=params,timeout=(10,20))
  p=P(); p.feed(r.text); tx=" ".join(" ".join(p.t).split())
  media=[x for x in p.links if re.search(r"/media/(?:[0-9]+|MediaViewer)",x,re.I)]
  entry={"catalog_number":cat,"status":r.status_code,"url":r.url,"bytes":len(r.content),"media_links":media,"media_ids":sorted(set(re.findall(r"media_id[=:/](\d+)",r.text))),"no_results_phrase":bool(re.search(r"No results|Your query returned no results|0 records",tx,re.I)),"text_tail":tx[-1600:]}
  (B/"03_TARGETED_SEARCH_TESTS"/f"relation_{cat}.html").write_bytes(r.content)
  out.append(entry)
 except Exception as e: out.append({"catalog_number":cat,"error":repr(e)})
(B/"04_REPORTS"/"PHASE49_RELATION_SEARCH_RESULTS.json").write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps([{"catalog_number":x["catalog_number"],"status":x.get("status"),"bytes":x.get("bytes"),"media_links":x.get("media_links"),"media_ids":x.get("media_ids"),"no_results_phrase":x.get("no_results_phrase"),"error":x.get("error")} for x in out],ensure_ascii=True,indent=2))
