import json,re,csv
from pathlib import Path
from bs4 import BeautifulSoup
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";rows=[];anchors=[]
for cat in ["843621","843622","843623","843624","843625","843626"]:
 p=OUT/f"MCZ_ENT_{cat}_getLocalityHTML.html";raw=p.read_text(encoding="utf-8",errors="replace");s=BeautifulSoup(raw,"html.parser")
 txt=[x.strip() for x in s.get_text("\n").splitlines() if x.strip()]
 labels=["Continent","Country","Sovereign Nation","Specific Locality","Verbatim Locality","Locality Remarks","Georeference","Datum","Coordinates Entered As","Collecting Source","Began Date / Ended Date","Verbatim Date","Verbatim Collectors","Collector"]
 for i,line in enumerate(txt):
  if line in labels:
   rows.append({"catalog_number":cat,"field":line,"value":txt[i+1] if i+1<len(txt) else ""})
 for a in s.find_all("a",href=True):
  anchors.append({"catalog_number":cat,"text":a.get_text(" ",strip=True),"href":a["href"],"title":a.get("title","")})
 ids=sorted(set(re.findall(r'(?:collection_event_id|locality_id|agent_id|collecting_event_id)[=:/"\']+(\d+)',raw,re.I)))
 print(cat,"anchors",len(s.find_all("a",href=True)),"ids",ids)
 (OUT/f"MCZ_ENT_{cat}_LOCALITY_LINKS.json").write_text(json.dumps({"anchors":[x for x in anchors if x["catalog_number"]==cat],"regex_ids":ids},ensure_ascii=False,indent=2),encoding="utf-8")
with (ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_LOCALITY_FIELD_VALUES.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["catalog_number","field","value"]);w.writeheader();w.writerows(rows)
with (ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_LOCALITY_ANCHORS.csv").open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=["catalog_number","text","href","title"]);w.writeheader();w.writerows(anchors)
print("field rows",len(rows),"anchor rows",len(anchors))
