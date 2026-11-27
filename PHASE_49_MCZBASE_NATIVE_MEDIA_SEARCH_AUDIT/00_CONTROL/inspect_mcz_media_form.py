import requests,json
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
for d in ["01_NATIVE_MEDIA_INTERFACE","02_FORM_SCHEMA","03_TARGETED_SEARCH_TESTS","04_REPORTS"]:
    (B/d).mkdir(parents=True,exist_ok=True)
class P(HTMLParser):
    def __init__(self): super().__init__(); self.forms=[]; self.cur=None; self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="form":
            self.cur={"action":a.get("action"),"method":a.get("method","get"),"id":a.get("id"),"inputs":[]}
            self.forms.append(self.cur)
        elif tag in ("input","select","textarea","button") and self.cur is not None:
            self.cur["inputs"].append({"tag":tag,"name":a.get("name"),"type":a.get("type"),"value":a.get("value"),"id":a.get("id")})
        elif tag=="a" and a.get("href"): self.links.append({"href":a.get("href"),"text":""})
    def handle_endtag(self,tag):
        if tag=="form": self.cur=None
    def handle_data(self,data):
        if self.links and self.links[-1].get("text") is not None and len(self.links[-1]["text"])<300:
            self.links[-1]["text"]+=data.strip()
url="https://mczbase.mcz.harvard.edu/MediaSearch.cfm"
r=requests.get(url,headers={"User-Agent":"Mozilla/5.0 (compatible; biodiversity research)"},timeout=(15,40))
(B/"01_NATIVE_MEDIA_INTERFACE"/"MediaSearch.html").write_bytes(r.content)
parser=P(); parser.feed(r.text)
result={"url":url,"status":r.status_code,"final_url":r.url,"content_type":r.headers.get("content-type"),"bytes":len(r.content),"forms":parser.forms,"links":[x for x in parser.links if "media" in x["href"].lower() or "search" in x["href"].lower()]}
(B/"02_FORM_SCHEMA"/"MCZBASE_MEDIA_FORM_SCHEMA.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"status":r.status_code,"bytes":len(r.content),"form_count":len(parser.forms),"forms":parser.forms,"relevant_links":result["links"][:20]},ensure_ascii=False,indent=2))
