from urllib.request import Request,urlopen
urls=["https://digir.mcz.harvard.edu/ipt/archive.do?r=mczbase","https://digir.mcz.harvard.edu/ipt/resource?r=mczbase","https://digir.mcz.harvard.edu/ipt/eml.do?r=mczbase"]
for u in urls:
 try:
  q=Request(u,method="HEAD",headers={"User-Agent":"Mozilla/5.0"})
  with urlopen(q,timeout=30) as r:print(r.status,r.geturl(),r.headers.get("Content-Length"),r.headers.get("Content-Type"),r.headers.get("Last-Modified"))
 except Exception as e:print(type(e).__name__,str(e))
