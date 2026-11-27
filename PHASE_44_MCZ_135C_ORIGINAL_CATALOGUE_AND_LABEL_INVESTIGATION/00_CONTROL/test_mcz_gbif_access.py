import requests
for u in ["https://digir.mcz.harvard.edu/ipt/resource?r=mczbase","https://api.gbif.org/v1/occurrence/search?datasetKey=4bfac3ea-8763-4f4b-a71a-76a6f5f243d3&catalogNumber=843621"]:
 try:
  r=requests.get(u,timeout=12,headers={"User-Agent":"Mozilla/5.0"});print("URL",u,"STATUS",r.status_code,"BYTES",len(r.content),"FINAL",r.url,flush=True)
 except Exception as e:print("ERR",u,repr(e),flush=True)
