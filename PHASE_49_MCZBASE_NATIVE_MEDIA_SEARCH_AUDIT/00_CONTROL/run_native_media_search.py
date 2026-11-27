import requests,json,re
from pathlib import Path
from html.parser import HTMLParser
B=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_49_MCZBASE_NATIVE_MEDIA_SEARCH_AUDIT")
class T(HTMLParser):
 def __init__(self): super().__init__(); self.text=[]
 def handle_data(self,d): self.text.append(d)
S=requests.Session(); S.headers.update({"User-Agent":"Mozilla/5.0 (compatible; collection research)"})
url="https://mczbase.mcz.harvard.edu/MediaSearch.cfm"
targets=["843621","843622","843623","843624","843625","843626"]
queries=[]
for cat in targets:
 for label,term in [("catalog_number",cat),("full_guid",f"MCZ:Ent:{cat}"),("historical_locality","Bahr Ataibe 135-c")]:
  payload={"action":"search","srchType":"key","keyword":term,"kwType":"phrase"}
  try:
   r=S.post(url,data=payload,timeout=(15,40))
   parser=T(); parser.feed(r.text); text=" ".join(" ".join(parser.text).split())
   # Preserve raw HTML for manual inspection.
   out=B/"03_TARGETED_SEARCH_TESTS"/f"{cat}_{label}.html"
   out.write_bytes(r.content)
   # Extract result indicators without inferring zero from a generic empty table.
   counts=re.findall(r"(\d+)\s+(?:media\s+)?records?\s+(?:matched|found|returned)",text,re.I)
   noresult=bool(re.search(r"Your query returned no results|No media records found|no results",text,re.I))
   item={"catalog_number":cat,"query_type":label,"term":term,"status":r.status_code,"final_url":r.url,"bytes":len(r.content),"result_count_text":counts,"no_results_phrase":noresult,"contains_media_record_link":bool(re.search(r"/media/\d+",r.text)),"contains_target_guid":f"MCZ:Ent:{cat}" in r.text,"title_or_text_excerpt":text[:1800],"saved_html":str(out.relative_to(B))}
   queries.append(item)
  except Exception as e: queries.append({"catalog_number":cat,"query_type":label,"term":term,"error":repr(e)})
result={"phase":49,"endpoint":url,"queries":queries,"http_200":sum(x.get("status")==200 for x in queries),"media_record_links":sum(x.get("contains_media_record_link",False) for x in queries),"target_guid_mentions":sum(x.get("contains_target_guid",False) for x in queries),"errors":sum("error" in x for x in queries)}
(B/"04_REPORTS").mkdir(exist_ok=True)
(B/"04_REPORTS"/"PHASE49_NATIVE_MEDIA_SEARCH_RESULTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"queries":len(queries),"http_200":result["http_200"],"media_record_links":result["media_record_links"],"target_guid_mentions":result["target_guid_mentions"],"errors":result["errors"],"samples":queries[:3]},ensure_ascii=False,indent=2))
