import requests,json
ids=["1065317768","1065317791","6181874806","6181874812","863118734","863123654","863123735"]
out=[]
for k in ids:
 for url in [f"https://api.gbif.org/v1/occurrence/{k}",f"https://mczbase.mcz.harvard.edu/guid/MCZ:Ent:{'843621' if k=='6181874806' else '543984'}"]:
  try:
   r=requests.get(url,timeout=25,headers={"User-Agent":"Mozilla/5.0"})
   try:j=r.json()
   except:j={"text":r.text[:500]}
   out.append({"key":k,"url":url,"status":r.status_code,"data":j if "api.gbif" in url else str(j)[:500]})
  except Exception as e:out.append({"key":k,"url":url,"error":str(e)})
print(json.dumps(out,ensure_ascii=False,indent=2))
