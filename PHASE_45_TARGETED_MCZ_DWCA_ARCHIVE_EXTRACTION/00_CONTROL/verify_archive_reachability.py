import requests
for method,u in [("HEAD","https://digir.mcz.harvard.edu/ipt/archive.do?r=mczbase"),("GET","https://digir.mcz.harvard.edu/ipt/eml.do?r=mczbase")]:
 try:
  r=requests.request(method,u,headers={"User-Agent":"Mozilla/5.0"},timeout=(5,8),stream=True)
  print(method,r.status_code,r.url,r.headers.get("Content-Length"),r.headers.get("Content-Type"),flush=True);r.close()
 except Exception as e:print(method,"FAILED",repr(e),flush=True)
