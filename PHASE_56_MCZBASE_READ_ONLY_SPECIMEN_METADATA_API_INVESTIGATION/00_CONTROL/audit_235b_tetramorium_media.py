import requests,json,hashlib
from pathlib import Path
ROOT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_56_MCZBASE_READ_ONLY_SPECIMEN_METADATA_API_INVESTIGATION")
OUT=ROOT/"03_RECORD_RESPONSES";S=requests.Session();S.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,*/*"})
base="https://mczbase.mcz.harvard.edu"
rows=[]
for n in range(543977,543988):
 cat=str(n)
 try:
  a=S.get(base+"/specimens/component/search.cfc",params={"method":"getCatalogedItemAutocompleteMeta","term":cat,"returnformat":"json"},timeout=(10,30));j=a.json();iid=j[0]["id"]
  r=S.get(base+"/specimens/component/public.cfc",params={"method":"getMediaCounts","collection_object_id":iid,"returnformat":"json"},timeout=(10,30))
  media=r.json()
  rec={"catalog_number":cat,"collection_object_id":iid,"autocomplete_status":a.status_code,"media_status":r.status_code,"media_counts":media,"sha256":hashlib.sha256(r.content).hexdigest()}
  (OUT/f"MCZ_ENT_{cat}_getMediaCounts.json").write_bytes(r.content)
  rows.append(rec);print(cat,iid,media)
 except Exception as e:rows.append({"catalog_number":cat,"error":repr(e)});print(cat,"ERROR",repr(e))
(ROOT/"02_READ_ONLY_ENDPOINT_TESTS"/"PHASE56_235B_TETRAMORIUM_MEDIA_AUDIT.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
