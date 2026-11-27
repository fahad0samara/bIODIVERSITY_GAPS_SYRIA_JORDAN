import requests,json
from pathlib import Path
OUT=Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_45_TARGETED_MCZ_DWCA_ARCHIVE_EXTRACTION")
ids=["843621","843622","843623","843624","843625","843626"];s=requests.Session();s.headers["User-Agent"]="Mozilla/5.0"
all=[]
for cat in ids:
 q={"catalogNumber":cat,"institutionCode":"MCZ","collectionCode":"Ent"}
 try:
  r=s.get("https://search.idigbio.org/v2/search/records/",params={"rq":json.dumps(q),"limit":10},timeout=20)
  print(cat,r.status_code,len(r.content),r.url,flush=True)
  d=r.json() if r.status_code==200 else {"error":r.text[:500]}
  (OUT/"04_IDENTIFICATION_EXTENSION"/f"IDIGBIO_{cat}.json").write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding="utf-8")
  hits=d.get("items",[])
  for h in hits:
   v=h.get("indexTerms",{});all.append({"target":cat,"uuid":h.get("uuid"),"catalogNumber":v.get("catalognumber"),"scientificName":v.get("scientificname"),"recordset":v.get("recordset"),"mediarecords":v.get("hasmedia"),"image":v.get("image"),"indexTerms":v})
  print(" hits",len(hits),flush=True)
 except Exception as e:print(cat,"ERROR",repr(e),flush=True)
(OUT/"04_IDENTIFICATION_EXTENSION/PHASE45_IDIGBIO_TARGET_SEARCH.json").write_text(json.dumps(all,indent=2,ensure_ascii=False),encoding="utf-8")
