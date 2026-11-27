import requests,json
from urllib.parse import urlencode
base="https://search.idigbio.org/v2/search/mediarecords/"
tests=[
 {"ac:associatedSpecimenReference":"http://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843621"},
 {"data.ac:associatedSpecimenReference":"http://mczbase.mcz.harvard.edu/guid/MCZ:Ent:843621"},
 {"coreid":"MCZ:Ent:843621"},
 {"dcterms:identifier":"http://mczbase.mcz.harvard.edu/media"}
]
out=[]
for q in tests:
 try:
  u=base+"?"+urlencode({"rq":json.dumps(q),"limit":10})
  r=requests.get(u,timeout=30,headers={"User-Agent":"Biodiversity research evidence audit"})
  out.append({"query":q,"status":r.status_code,"url":u,"body":r.text[:3000]})
 except Exception as e:out.append({"query":q,"error":str(e)})
print(json.dumps(out,ensure_ascii=False,indent=2))
