import requests
urls=["https://api.gbif.org/v1/occurrence/6181874806","https://api.gbif.org/v1/occurrence/search?datasetKey=4bfac3ea-8763-4f4b-a71a-76a6f5f243d3&catalogNumber=843621&limit=2","https://digir.mcz.harvard.edu/ipt/archive.do?r=mczbase"]
for u in urls:
 try:
  r=requests.get(u,timeout=(5,10),headers={"User-Agent":"Mozilla/5.0"});print(r.status_code,len(r.content),r.url,r.text[:300],flush=True)
 except Exception as e:print("ERR",u,repr(e),flush=True)
