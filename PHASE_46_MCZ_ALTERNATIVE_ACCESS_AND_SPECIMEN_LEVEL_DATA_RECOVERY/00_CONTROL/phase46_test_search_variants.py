import requests,json,uuid,pathlib,time
out=pathlib.Path(r"C:\Users\fahad\Documents\BIODIVERSITY_GAPS_SYRIA_JORDAN\PHASE_46_MCZ_ALTERNATIVE_ACCESS_AND_SPECIMEN_LEVEL_DATA_RECOVERY")/"02_ALTERNATIVE_DATA_ENDPOINTS"; out.mkdir(exist_ok=True)
s=requests.Session(); s.headers.update({"User-Agent":"Mozilla/5.0","Accept":"application/json,text/html,*/*","Referer":"https://mczbase.mcz.harvard.edu/SpecimenSearchHTML.cfm"})
pre={}
for u in ["https://mczbase.mcz.harvard.edu/SpecimenSearchHTML.cfm","https://mczbase.mcz.harvard.edu/"]:
 try:
  r=s.get(u,timeout=(10,20)); pre[u]={"status":r.status_code,"cookies":s.cookies.get_dict(),"url":r.url,"bytes":len(r.content)}
 except Exception as e: pre[u]={"error":repr(e)}
(out/"MCZBASE_SESSION_PREFLIGHT.json").write_text(json.dumps(pre,indent=2),encoding="utf-8")
variants=[
 {"collection":"MCZ:Ent","cat_num":"843621"},
 {"cat_num":"843621"},
 {"collection":"Ent","cat_num":"843621"},
 {"collection":"MCZ:Ent","cat_num":"=843621"},
 {"collection":"MCZ:Ent","cat_num":"843621","any_geography":"Bahr Ataibe"},
]
rows=[]
for i,p in enumerate(variants):
 q={"method":"executeFixedSearch","returnformat":"json","result_id":str(uuid.uuid4()),"pagesize":"20","recordstartindex":"0","recordendindex":"19",**p}
 try:
  r=s.get("https://mczbase.mcz.harvard.edu/specimens/component/search.cfc",params=q,timeout=(10,25))
  item={"variant":i,"params":p,"status":r.status_code,"url":r.url,"content_type":r.headers.get("Content-Type"),"text":r.text[:5000]}
  try:item["json"]=r.json()
  except:pass
 except Exception as e:item={"variant":i,"params":p,"error":repr(e)}
 rows.append(item); time.sleep(.5)
(out/"MCZBASE_SEARCH_VARIANTS_843621.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
print(json.dumps({"preflight":pre,"variants":[{k:v for k,v in x.items() if k!="text"} for x in rows]},ensure_ascii=False,indent=2)[:10000])
